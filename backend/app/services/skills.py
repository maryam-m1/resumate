import json
import re
from functools import lru_cache
from pathlib import Path

DICTIONARY_PATH = Path(__file__).resolve().parent.parent / "data" / "skill_dictionary.json"

AMBIGUOUS_WORDS = {
    "c", "r", "go", "ai", "js", "ts", "ml", "dl", "es6", "rest", "next", "node", "spring", "express", "render",
    "shell", "spark", "oracle", "excel", "rails", "torch", "testing", "swift", "dart", "rust", "ruby", "scala",
    "algorithms", "statistics", "networking", "collaboration", "communication", "teamwork", "leadership",
    "problem solving", "problem-solving", "time management", "project management", "communication skills",
    "team work", "team player", "leadership skills", "team leadership", "verbal communication",
    "written communication", "problem solving skills", "software engineering", "data analysis", "data analytics",
    "content writing", "illustrator", "agile", "unix", "jest", "keras", "flutter", "svelte", "redis",
}
CASE_SENSITIVE_NAMES = {"Go", "Rust", "Ruby", "Swift", "Dart", "Scala", "Excel", "Spark", "Jest", "Keras",
                        "Flutter", "Svelte", "Redis", "Agile", "Express", "Spring", "Render", "AI", "ML", "JS", "TS"}


@lru_cache
def load_dictionary() -> tuple[dict[str, str], dict[str, str]]:
    entries = json.loads(DICTIONARY_PATH.read_text(encoding="utf-8"))
    alias_to_canonical = {}
    labels = {}
    for label, aliases in entries.items():
        canonical = label.lower()
        labels[canonical] = label
        for alias in [canonical, *aliases]:
            alias_to_canonical[alias.lower()] = canonical
    return alias_to_canonical, labels


def clean_skill(skill: str) -> str:
    text = re.sub(r"\s+", " ", skill).strip().lower()
    text = re.sub(r"\s*\((basic|basics|beginner|intermediate|advanced|expert|familiar)\)$", "", text)
    text = re.sub(r"^(knowledge of|experience with|experience in|proficiency in|understanding of|familiarity with)\s+", "", text)
    return text.strip(" .,;:•-")


def canonical_names(skill: str) -> list[str]:
    aliases, _ = load_dictionary()
    text = clean_skill(skill)
    if not text:
        return []
    if text in aliases:
        return [aliases[text]]
    without_version = re.sub(r"\s+v?\d+(\.\d+)*(\+)?$", "", text)
    if without_version in aliases:
        return [aliases[without_version]]
    parenthesis = re.match(r"^(.+?)\s*\((.+)\)$", text)
    if parenthesis and parenthesis.group(1) in aliases:
        return [aliases[parenthesis.group(1)]]
    parts = [part.strip() for part in re.split(r"\s*/\s*|\s+and\s+|\s*&\s*|,\s*", text) if part.strip()]
    if len(parts) > 1 and all(part in aliases for part in parts):
        return [aliases[part] for part in parts]
    return [text]


def normalize_skills(skills: list[str]) -> list[str]:
    result = []
    for skill in skills:
        for name in canonical_names(skill):
            if name not in result:
                result.append(name)
    return result


def skill_label(name: str) -> str:
    _, labels = load_dictionary()
    return labels.get(name, name)


def label_map(*skill_lists: list[str]) -> dict[str, str]:
    result = {}
    _, dictionary_labels = load_dictionary()
    for skills in skill_lists:
        for skill in skills:
            for name in canonical_names(skill):
                fallback = re.sub(r"\s+", " ", skill).strip()
                result.setdefault(name, dictionary_labels.get(name, fallback))
    return result


@lru_cache
def _text_patterns() -> list[tuple[re.Pattern, str]]:
    aliases, labels = load_dictionary()
    patterns = []
    for alias, canonical in aliases.items():
        if alias in AMBIGUOUS_WORDS:
            continue
        patterns.append((re.compile(rf"(?<![\w+#.]){re.escape(alias)}(?![\w+#])", re.IGNORECASE), canonical))
    for name in CASE_SENSITIVE_NAMES:
        canonical = aliases.get(name.lower())
        if canonical:
            patterns.append((re.compile(rf"(?<![\w+#.]){re.escape(name)}(?![\w+#])"), canonical))
    return patterns


def skills_in_text(text: str) -> set[str]:
    return {canonical for pattern, canonical in _text_patterns() if pattern.search(text)}
