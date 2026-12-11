import argparse
import asyncio
import json
import re
from datetime import date
from statistics import mean

from common import DATASET, RESULTS, numbers, read_csv, write_csv
from metrics import mean_absolute_error, precision_recall_f1, spearman

import groq

from app.config import get_settings
from app.database import close_database
from app.services.scoring import load_thresholds
from app.services.skills import normalize_skills
from app.workflow.runner import run_workflow

CACHE_PATH = RESULTS / "cache.json"
RATINGS_PATH = DATASET / "ratings.csv"
RATING_FIELDS = ("relevance", "factualAccuracy", "readability")
REVIEWERS = ("reviewer1", "reviewer2")
REQUESTS_PER_PAIR = 4


class Cache:
    def __init__(self, is_fresh):
        self.data = {}
        if CACHE_PATH.exists() and not is_fresh:
            self.data = json.loads(CACHE_PATH.read_text(encoding="utf-8"))

    async def get(self, key, state):
        if key not in self.data:
            print(f"  {key}")
            result, usage = await run_with_waiting(state)
            kept = {name: value for name, value in result.items() if name not in ("pdfBytes", "trace")}
            self.data[key] = {"result": kept, "metrics": usage}
            RESULTS.mkdir(exist_ok=True)
            CACHE_PATH.write_text(json.dumps(self.data), encoding="utf-8")
        return self.data[key]


async def run_with_waiting(state):
    for attempt in range(1, 7):
        try:
            return await run_workflow(state)
        except groq.RateLimitError:
            if attempt == 6:
                raise
            print("    Groq rate limit reached, waiting 60 seconds")
            await asyncio.sleep(60)


def plain(values):
    return [re.sub(r"\W+", " ", value).strip().lower() for value in values if value and value.strip()]


def parsed_fields(parsed):
    return {
        "degree": plain([item["degree"] for item in parsed["education"]]),
        "institution": plain([item["institution"] for item in parsed["education"]]),
        "jobTitle": plain([item["title"] for item in parsed["experience"]]),
        "company": plain([item["company"] for item in parsed["experience"]]),
        "project": plain([item["name"] for item in parsed["projects"]]),
        "certification": plain([item["name"] for item in parsed["certifications"]]),
        "skills": normalize_skills(parsed["skills"]),
    }


def load_ratings(pairs):
    if RATINGS_PATH.exists():
        rows = read_csv(RATINGS_PATH)
        done = [row for row in rows if all((row.get(field) or "").strip() for field in RATING_FIELDS)]
        if done:
            return {field: round(mean(float(row[field]) for row in done), 2) for field in RATING_FIELDS} | {"rated": len(done)}
    else:
        write_csv(RATINGS_PATH, [
            {"resume": row["resume"], "job": row["job"], "output": output, "relevance": "", "factualAccuracy": "", "readability": ""}
            for row in pairs for output in ("Cover letter", "Suggestions")
        ])
    return None


def markdown(report):
    def f1_rows(scores):
        return [f"| {name} | {item['precision']} | {item['recall']} | {item['f1']} |" for name, item in scores.items()]

    head = ["| Item | Precision | Recall | F1 |", "|---|---|---|---|"]
    matching, ratings, speed = report["matching"], report["ratings"], report["performance"]
    lines = [
        "# RESUMATE evaluation report", "",
        f"Run on {report['date']} with {report['model']}. {report['resumes']} resumes, {report['jobs']} job descriptions, {report['pairs']} pairs. "
        f"Thresholds: upper {report['thresholds']['upper']}, lower {report['thresholds']['lower']}.", "",
        "## Resume parsing", "", *head, *f1_rows(report["parsing"]), "",
        "## Job description analysis", "", *head, *f1_rows(report["jobAnalysis"]), "",
        "## Matching score", "",
    ]
    if matching:
        lines.append(f"Spearman correlation {matching['spearman']}, mean absolute error {matching['meanAbsoluteError']} points, over {matching['pairs']} reviewed pairs.")
    else:
        lines.append("Not measured yet. At least 3 pairs need human scores in the reviewer columns of dataset/pairs.csv.")
    lines += ["", "## Skill gap detection", "", *head, *f1_rows({"Skill gaps": report["gaps"]}), "", "## Cover letters and suggestions", ""]
    if ratings:
        lines.append(f"Average human rating out of 5 over {ratings['rated']} outputs: relevance {ratings['relevance']}, factual accuracy {ratings['factualAccuracy']}, readability {ratings['readability']}.")
    else:
        lines.append("Not measured yet. Read results/generatedOutputs.md and fill dataset/ratings.csv with ratings from 1 to 5.")
    lines += [
        "", "## System performance", "", "| Measure | Average |", "|---|---|",
        f"| Seconds for one resume and job pair | {speed['secondsPerPair']} |",
        f"| LLM tokens for one resume and job pair | {speed['tokensPerPair']} |",
        f"| Cost for one resume and job pair (USD) | {speed['costPerPair']} |",
        f"| LLM tokens per request | {speed['tokensPerRequest']} |", "",
    ]
    return "\n".join(lines)


def outputs_markdown(pairs, outcomes):
    lines = ["# Outputs for human rating", ""]
    for row in pairs:
        result = outcomes[(row["resume"], row["job"])]["result"]
        lines += [f"## {row['resume']} and {row['job']}", "", "### Cover letter", "", result["coverLetter"], "", "### Suggestions", ""]
        suggestions = result["suggestions"]
        lines += [f"- Learn {item['skill']}: {item['reason']} {item['firstStep']}" for item in suggestions["learnFirst"]]
        lines += [f"- Highlight {item['item']}: {item['reason']}" for item in suggestions["highlights"]]
        lines += [f"- Rewrite \"{item['original']}\" as \"{item['rewritten']}\"" for item in suggestions["rewrites"]]
        lines.append("")
    return "\n".join(lines)


async def evaluate(options):
    cache = Cache(options.fresh)
    resume_labels = json.loads((DATASET / "resumeLabels.json").read_text(encoding="utf-8"))
    job_labels = json.loads((DATASET / "jobLabels.json").read_text(encoding="utf-8"))
    pairs = read_csv(DATASET / "pairs.csv")[: options.pairs]
    resume_ids = [name for name in resume_labels if any(row["resume"] == name for row in pairs)]
    job_ids = [name for name in job_labels if any(row["job"] == name for row in pairs)]

    print("Reading resumes")
    resumes = {}
    for name in resume_ids:
        resumes[name] = await cache.get(f"resume {name}", {"pdfBytes": (DATASET / "resumes" / f"{name}.pdf").read_bytes()})

    print("Matching pairs")
    jobs, outcomes = {}, {}
    for row in pairs:
        resume = resumes[row["resume"]]["result"]
        job_text = (DATASET / "jobs" / f"{row['job']}.txt").read_text(encoding="utf-8")
        outcome = await cache.get(f"pair {row['resume']} {row['job']}", {
            "resumeText": resume["resumeText"],
            "parsedResume": resume["parsedResume"],
            "jobText": job_text,
            "coverLetterRequested": True,
            "tone": "formal",
            "length": "medium",
        })
        outcomes[(row["resume"], row["job"])] = outcome
        jobs.setdefault(row["job"], outcome["result"]["parsedJob"])

    parsing = {}
    for field in ("degree", "institution", "jobTitle", "company", "project", "certification", "skills"):
        compare = []
        for name in resume_ids:
            expected = resume_labels[name][field]
            expected = normalize_skills(expected) if field == "skills" else plain(expected)
            compare.append((expected, parsed_fields(resumes[name]["result"]["parsedResume"])[field]))
        parsing[field] = precision_recall_f1(compare)

    analysis = {
        label: precision_recall_f1([
            (normalize_skills(job_labels[name][key]), normalize_skills(jobs[name][f"{key}Skills"])) for name in job_ids
        ])
        for label, key in (("Required skills", "required"), ("Preferred skills", "preferred"))
    }

    gap_compare, human, system = [], [], []
    for row in pairs:
        result = outcomes[(row["resume"], row["job"])]["result"]
        expected = normalize_skills([item.strip() for item in row["missingSkills"].split(";") if item.strip()])
        gap_compare.append((expected, [gap["skill"] for gap in result["gaps"]]))
        scores = numbers(row, REVIEWERS)
        if scores:
            human.append(mean(scores))
            system.append(result["matchResult"]["score"])

    pair_metrics = [(resumes[row["resume"]]["metrics"], outcomes[(row["resume"], row["job"])]["metrics"]) for row in pairs]
    report = {
        "date": date.today().isoformat(),
        "model": get_settings().groq_model,
        "resumes": len(resume_ids),
        "jobs": len(job_ids),
        "pairs": len(pairs),
        "thresholds": load_thresholds(),
        "parsing": parsing,
        "jobAnalysis": analysis,
        "matching": {
            "pairs": len(human),
            "spearman": spearman(human, system),
            "meanAbsoluteError": mean_absolute_error(human, system),
        } if len(human) >= 3 else None,
        "gaps": precision_recall_f1(gap_compare),
        "ratings": load_ratings(pairs),
        "performance": {
            "secondsPerPair": round(mean(a["seconds"] + b["seconds"] for a, b in pair_metrics), 2),
            "tokensPerPair": round(mean(a["totalTokens"] + b["totalTokens"] for a, b in pair_metrics)),
            "costPerPair": round(mean(a["costUsd"] + b["costUsd"] for a, b in pair_metrics), 6),
            "tokensPerRequest": round(mean(a["totalTokens"] + b["totalTokens"] for a, b in pair_metrics) / REQUESTS_PER_PAIR),
        },
    }
    RESULTS.mkdir(exist_ok=True)
    (RESULTS / "report.json").write_text(json.dumps(report, indent=1), encoding="utf-8")
    (RESULTS / "report.md").write_text(markdown(report), encoding="utf-8")
    (RESULTS / "generatedOutputs.md").write_text(outputs_markdown(pairs, outcomes), encoding="utf-8")
    write_csv(RESULTS / "systemScores.csv", [
        {"resume": row["resume"], "job": row["job"], "systemScore": outcomes[(row["resume"], row["job"])]["result"]["matchResult"]["score"],
         "foundGaps": "; ".join(gap["label"] for gap in outcomes[(row["resume"], row["job"])]["result"]["gaps"])}
        for row in pairs
    ])
    print((RESULTS / "report.md").read_text(encoding="utf-8"))
    await close_database()


def main():
    parser = argparse.ArgumentParser(description="Evaluate RESUMATE on the dataset folder")
    parser.add_argument("--pairs", type=int, default=None, help="only use the first N pairs")
    parser.add_argument("--fresh", action="store_true", help="ignore saved AI replies and run everything again")
    asyncio.run(evaluate(parser.parse_args()))


if __name__ == "__main__":
    main()
