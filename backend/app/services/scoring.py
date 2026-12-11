import json
from functools import lru_cache
from pathlib import Path

import numpy as np

THRESHOLDS_PATH = Path(__file__).resolve().parent.parent / "data" / "thresholds.json"
REQUIRED_WEIGHT = 2
PREFERRED_WEIGHT = 1
CREDITS = {"Matched": 1.0, "Partially Matched": 0.5, "Missing": 0.0}


@lru_cache
def load_thresholds() -> dict:
    return json.loads(THRESHOLDS_PATH.read_text(encoding="utf-8"))


def status_for(similarity: float, upper: float, lower: float) -> str:
    if similarity >= upper:
        return "Matched"
    if similarity >= lower:
        return "Partially Matched"
    return "Missing"


def best_similarity(job_skill: str, resume_skills: list[str], vectors: dict[str, np.ndarray]) -> tuple[str, float]:
    best_skill, best_value = "", 0.0
    for resume_skill in resume_skills:
        value = float(np.dot(vectors[job_skill], vectors[resume_skill]))
        if value > best_value:
            best_skill, best_value = resume_skill, value
    return best_skill, best_value


def score_requirements(
    required: list[str],
    preferred: list[str],
    resume_skills: list[str],
    vectors: dict[str, np.ndarray],
    upper: float,
    lower: float,
) -> dict:
    rows = []
    weighted = [(skill, "Required", REQUIRED_WEIGHT) for skill in required]
    weighted += [(skill, "Preferred", PREFERRED_WEIGHT) for skill in preferred]
    for skill, importance, weight in weighted:
        if skill in resume_skills:
            status, method, matched_with, similarity = "Matched", "Exact", skill, 1.0
        else:
            matched_with, similarity = best_similarity(skill, resume_skills, vectors)
            status = status_for(similarity, upper, lower)
            method = "None" if status == "Missing" else "Semantic"
        credit = CREDITS[status]
        rows.append({
            "skill": skill,
            "importance": importance,
            "weight": weight,
            "status": status,
            "method": method,
            "matchedWith": matched_with,
            "similarity": round(similarity, 3),
            "credit": credit,
            "points": weight * credit,
        })
    total_weight = sum(row["weight"] for row in rows)
    points = sum(row["points"] for row in rows)
    score = round(points / total_weight * 100, 1) if total_weight else 0.0
    return {"score": score, "points": points, "totalWeight": total_weight, "requirements": rows}
