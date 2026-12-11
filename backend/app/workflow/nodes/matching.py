from app.services.embeddings import document_similarity, embed_skills
from app.services.scoring import load_thresholds, score_requirements
from app.workflow.tracing import traced


@traced("Matching")
async def matching_node(state):
    skills = state["normalizedSkills"]
    labels = skills["labels"]
    job_skills = skills["required"] + skills["preferred"]
    unmatched = [skill for skill in job_skills if skill not in skills["resume"]]
    vectors = {}
    if unmatched and skills["resume"]:
        names = list(dict.fromkeys(unmatched + skills["resume"]))
        embedded = await embed_skills([labels.get(name, name) for name in names])
        vectors = {name: embedded[labels.get(name, name)] for name in names}
    thresholds = load_thresholds()
    result = score_requirements(
        skills["required"], skills["preferred"], skills["resume"], vectors, thresholds["upper"], thresholds["lower"]
    )
    for row in result["requirements"]:
        row["label"] = labels.get(row["skill"], row["skill"])
        row["matchedLabel"] = labels.get(row["matchedWith"], row["matchedWith"])
    result["thresholds"] = {"upper": thresholds["upper"], "lower": thresholds["lower"]}
    result["overallSimilarity"] = round(
        max(0.0, await document_similarity(state["resumeText"], state["jobText"])) * 100, 1
    )
    return {"matchResult": result}
