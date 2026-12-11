import numpy as np

from app.services.scoring import score_requirements, status_for
from app.workflow.nodes.skill_gap import rank_gaps


def unit(*values):
    vector = np.array(values, dtype=float)
    return vector / np.linalg.norm(vector)


def test_worked_example_from_proposal_scores_60():
    resume = ["python", "c++", "html", "css", "sql", "git"]
    vectors = {name: unit(1, 0) for name in resume} | {"django": unit(0, 1), "rest api": unit(0, 1)}
    result = score_requirements(["python", "django", "rest api", "sql", "git"], [], resume, vectors, 0.75, 0.45)
    assert result["score"] == 60.0
    assert [row["status"] for row in result["requirements"]] == ["Matched", "Missing", "Missing", "Matched", "Matched"]


def test_required_weighs_double_and_partial_earns_half():
    vectors = {"flask": unit(0.6, 0.8), "django": unit(1, 0), "docker": unit(-1, 0)}
    result = score_requirements(["django"], ["docker"], ["flask"], vectors, 0.75, 0.45)
    assert result["requirements"][0]["status"] == "Partially Matched"
    assert result["points"] == 1.0
    assert result["totalWeight"] == 3
    assert result["score"] == 33.3


def test_threshold_edges():
    assert status_for(0.75, 0.75, 0.45) == "Matched"
    assert status_for(0.45, 0.75, 0.45) == "Partially Matched"
    assert status_for(0.449, 0.75, 0.45) == "Missing"


def test_gaps_rank_required_missing_first():
    rows = [
        {"skill": s, "label": s, "importance": i, "status": st, "matchedLabel": "", "weight": 2, "points": 0}
        for s, i, st in [("a", "Preferred", "Missing"), ("b", "Required", "Partially Matched"), ("c", "Required", "Missing"), ("d", "Required", "Matched")]
    ]
    assert [gap["skill"] for gap in rank_gaps(rows)] == ["c", "b", "a"]
