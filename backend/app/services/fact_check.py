import difflib
import re

from app.services.skills import normalize_skills, skill_label, skills_in_text

DEGREE_PATTERN = re.compile(
    r"\b(bachelor'?s?|master'?s?|ph\.?d|doctorate|mba|mphil|bsc|msc|bscs|mscs|bsse|diploma|certified|certification)\b",
    re.IGNORECASE,
)
LEARNING_PATTERN = re.compile(
    r"\b(learn\w*|eager|keen|interest\w*|grow\w*|explor\w*|study\w*|develop my|build my|deepen\w*|excited to|"
    r"look(ing)? forward|while i have not|have not yet|not yet|new to me|pick up|picking up|curious)\b",
    re.IGNORECASE,
)
COMMON_WORDS = {
    "i", "i'm", "i've", "i'd", "i'll", "dear", "hiring", "manager", "team", "sir", "madam", "sincerely", "regards",
    "kind", "best", "warm", "yours", "faithfully", "thank", "thanks", "hello", "hi", "english", "january",
    "february", "march", "april", "may", "june", "july", "august", "september", "october", "november", "december",
}
NUMBER_PATTERN = re.compile(r"(?<![\w.])\d[\d,]*(?:\.\d+)?")


def resume_facts(resume: dict, resume_text: str = "") -> str:
    values = []

    def collect(value):
        if isinstance(value, dict):
            for item in value.values():
                collect(item)
        elif isinstance(value, list):
            for item in value:
                collect(item)
        elif value:
            values.append(str(value))

    collect(resume)
    return "\n".join([*values, resume_text])


def resume_skill_names(resume: dict) -> list[str]:
    skills = list(resume.get("skills", []))
    for project in resume.get("projects", []):
        skills.extend(project.get("technologies", []))
    return skills


def sentences_of(text: str) -> list[str]:
    return [part.strip() for part in re.split(r"(?<=[.!?])\s+|\n+", text) if part.strip()]


def unknown_names(text: str, allowed_text: str) -> list[str]:
    allowed = {word.lower() for word in re.findall(r"[A-Za-z][\w+#'-]*", allowed_text)} | COMMON_WORDS
    unknown = []
    for sentence in sentences_of(text):
        for match in re.finditer(r"[A-Za-z][\w+#'-]*", sentence):
            word = match.group(0)
            before = sentence[:match.start()].strip(" \"'(•-")
            if not before or before.endswith(":"):
                continue
            base = re.sub(r"'s$", "", word)
            pieces = [piece for piece in base.lower().split("-") if piece]
            if base[0].isupper() and base.lower() not in allowed and not all(piece in allowed for piece in pieces):
                if base not in unknown:
                    unknown.append(base)
    return unknown


def unknown_numbers(text: str, allowed_text: str) -> list[str]:
    allowed = {number.replace(",", "") for number in NUMBER_PATTERN.findall(allowed_text)}
    return [number for number in NUMBER_PATTERN.findall(text) if number.replace(",", "") not in allowed]


def unknown_degrees(text: str, allowed_text: str) -> list[str]:
    allowed = {item.lower() for item in DEGREE_PATTERN.findall(allowed_text)}
    return [item for item in DEGREE_PATTERN.findall(text) if item.lower() not in allowed]


def unknown_skills(text: str, resume: dict, facts: str, gap_skills: list[str]) -> list[str]:
    known = set(normalize_skills(resume_skill_names(resume))) | skills_in_text(facts)
    found = skills_in_text(text)
    for gap in gap_skills:
        if re.search(rf"(?<!\w){re.escape(gap)}(?!\w)", text, re.IGNORECASE):
            if not re.search(rf"(?<!\w){re.escape(gap)}(?!\w)", facts, re.IGNORECASE):
                found.add(gap)
    return sorted(found - known)


def problems_in_rewrite(text: str, resume: dict, facts: str, gap_skills: list[str]) -> list[str]:
    problems = []
    skills = unknown_skills(text, resume, facts, gap_skills)
    if skills:
        problems.append("adds a skill not on your resume: " + ", ".join(skill_label(skill) for skill in skills))
    degrees = unknown_degrees(text, facts)
    if degrees:
        problems.append("adds a qualification not on your resume: " + ", ".join(degrees))
    numbers = unknown_numbers(text, facts)
    if numbers:
        problems.append("adds a number not on your resume: " + ", ".join(numbers))
    skill_words = {word.lower() for skill in skills for word in skill.split()}
    names = [name for name in unknown_names(text, facts) if name.lower() not in skill_words]
    if names:
        problems.append("adds a name not on your resume: " + ", ".join(names))
    return problems


def find_resume_bullet(original: str, resume: dict) -> str | None:
    bullets = [bullet for section in ("experience", "projects") for item in resume.get(section, [])
               for bullet in item.get("bullets", [])]
    cleaned = {re.sub(r"\W+", " ", bullet).strip().lower(): bullet for bullet in bullets}
    key = re.sub(r"\W+", " ", original).strip().lower()
    if key in cleaned:
        return cleaned[key]
    close = difflib.get_close_matches(key, cleaned.keys(), n=1, cutoff=0.85)
    return cleaned[close[0]] if close else None


def is_resume_item(item: str, resume: dict) -> bool:
    facts = resume_facts(resume).lower()
    words = [word for word in re.findall(r"[a-z0-9+#]+", item.lower()) if len(word) > 2]
    if not words:
        return item.lower().strip() in facts
    return sum(word in facts for word in words) / len(words) >= 0.7


def check_suggestions(suggestions: dict, resume: dict, resume_text: str, gaps: list[dict]) -> tuple[dict, list[str]]:
    facts = resume_facts(resume, resume_text)
    gap_skills = [gap["skill"] for gap in gaps if gap["status"] == "Missing"]
    all_gaps = {gap["skill"] for gap in gaps}
    removed = []

    rewrites = []
    for rewrite in suggestions["rewrites"]:
        bullet = find_resume_bullet(rewrite["original"], resume)
        if bullet is None:
            removed.append("A rewrite was removed because its original line is not on your resume.")
            continue
        problems = problems_in_rewrite(rewrite["rewritten"], resume, facts, gap_skills)
        if problems:
            removed.append(f"A rewrite of \"{bullet[:70]}\" was removed because it {'; it '.join(problems)}.")
            continue
        if bullet.strip() != rewrite["rewritten"].strip():
            rewrites.append({**rewrite, "original": bullet})

    highlights = []
    for highlight in suggestions["highlights"]:
        if is_resume_item(highlight["item"], resume):
            highlights.append(highlight)
        else:
            removed.append(f"\"{highlight['item'][:70]}\" was removed from highlights because it is not on your resume.")

    learn_first = []
    for item in suggestions["learnFirst"]:
        names = normalize_skills([item["skill"]])
        if names and names[0] in all_gaps:
            learn_first.append({**item, "skill": skill_label(names[0]) if names[0] != item["skill"].lower() else item["skill"]})

    return {"learnFirst": learn_first, "highlights": highlights, "rewrites": rewrites}, removed


def check_cover_letter(letter: str, resume: dict, resume_text: str, job: dict, job_text: str, gaps: list[dict]) -> list[str]:
    facts = resume_facts(resume, resume_text)
    allowed = facts + "\n" + resume_facts(job) + "\n" + job_text
    gap_skills = [gap["skill"] for gap in gaps if gap["status"] == "Missing"]
    warnings = []
    for sentence in sentences_of(letter):
        if LEARNING_PATTERN.search(sentence):
            continue
        for skill in unknown_skills(sentence, resume, facts, gap_skills):
            note = f"{skill_label(skill)} is mentioned but is not on your resume."
            if note not in warnings:
                warnings.append(note)
    for label, values in (
        ("The name", unknown_names(letter, allowed)),
        ("The number", unknown_numbers(letter, allowed)),
        ("The qualification", unknown_degrees(letter, allowed)),
    ):
        for value in dict.fromkeys(values):
            warnings.append(f"{label} \"{value}\" does not appear in your resume or the job description.")
    if re.search(r"\[[^\]]+\]", letter):
        warnings.append("The letter still has a placeholder in square brackets.")
    return warnings
