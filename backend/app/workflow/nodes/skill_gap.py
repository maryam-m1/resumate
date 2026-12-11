from app.workflow.tracing import traced


def rank_gaps(requirements: list[dict]) -> list[dict]:
    gaps = [
        {
            "skill": row["skill"],
            "label": row["label"],
            "importance": row["importance"],
            "status": row["status"],
            "closest": row["matchedLabel"] if row["status"] == "Partially Matched" else "",
            "pointsLost": row["weight"] - row["points"],
        }
        for row in requirements
        if row["status"] != "Matched"
    ]
    gaps.sort(key=lambda gap: (gap["importance"] != "Required", gap["status"] != "Missing"))
    return [{**gap, "rank": position} for position, gap in enumerate(gaps, start=1)]


@traced("Skill Gap")
async def skill_gap_node(state):
    return {"gaps": rank_gaps(state["matchResult"]["requirements"])}
