def resume_for_prompt(resume: dict) -> dict:
    return {key: value for key, value in resume.items() if key != "personal"}


def matched_labels(match_result: dict) -> str:
    labels = [row["label"] for row in match_result["requirements"] if row["status"] == "Matched"]
    return ", ".join(labels) or "none"


def gap_lines(gaps: list[dict]) -> str:
    lines = [f"{gap['rank']}. {gap['label']} ({gap['importance'].lower()}, {gap['status'].lower()})" for gap in gaps]
    return "; ".join(lines) or "none"
