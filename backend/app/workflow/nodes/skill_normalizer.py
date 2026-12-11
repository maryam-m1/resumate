from app.errors import NoSkillsError
from app.services.fact_check import resume_skill_names
from app.services.skills import label_map, normalize_skills
from app.workflow.tracing import traced


@traced("Skill Normalizer")
async def skill_normalizer_node(state):
    job = state["parsedJob"]
    resume_raw = resume_skill_names(state["parsedResume"])
    required = normalize_skills(job["requiredSkills"])
    preferred = [skill for skill in normalize_skills(job["preferredSkills"]) if skill not in required]
    if not required and not preferred:
        raise NoSkillsError("No skills were found in this job description. Paste the full text of the job post.")
    resume = normalize_skills(resume_raw)
    labels = label_map(job["requiredSkills"], job["preferredSkills"], resume_raw)
    return {"normalizedSkills": {"resume": resume, "required": required, "preferred": preferred, "labels": labels}}
