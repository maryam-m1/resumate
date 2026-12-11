import json

from app.schemas import ResumeSuggestions
from app.services.fact_check import check_suggestions
from app.services.llm import generate_structured
from app.workflow.context import gap_lines, matched_labels, resume_for_prompt
from app.workflow.prompts import IMPROVEMENT_HUMAN, IMPROVEMENT_SYSTEM
from app.workflow.tracing import traced


@traced("Resume Improvement")
async def resume_improvement_node(state):
    job = state["parsedJob"]
    suggestions, _ = await generate_structured(
        ResumeSuggestions,
        IMPROVEMENT_SYSTEM,
        IMPROVEMENT_HUMAN,
        {
            "resume": json.dumps(resume_for_prompt(state["parsedResume"]), ensure_ascii=False),
            "title": job["title"],
            "required": ", ".join(job["requiredSkills"]) or "none listed",
            "preferred": ", ".join(job["preferredSkills"]) or "none listed",
            "responsibilities": "; ".join(job["responsibilities"]) or "none listed",
            "matched": matched_labels(state["matchResult"]),
            "gaps": gap_lines(state["gaps"]),
        },
        max_tokens=3000,
    )
    checked, removed = check_suggestions(
        suggestions.model_dump(), state["parsedResume"], state["resumeText"], state["gaps"]
    )
    return {"suggestions": checked, "removedSuggestions": removed}
