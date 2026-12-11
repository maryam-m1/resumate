import json

from app.services.fact_check import check_cover_letter
from app.services.llm import generate_text
from app.workflow.context import gap_lines, matched_labels, resume_for_prompt
from app.workflow.prompts import LENGTH_WORDS, LETTER_HUMAN, LETTER_SYSTEM, TONE_GUIDES
from app.workflow.tracing import traced


@traced("Cover Letter")
async def cover_letter_node(state):
    job = state["parsedJob"]
    resume = state["parsedResume"]
    letter = await generate_text(
        LETTER_SYSTEM,
        LETTER_HUMAN,
        {
            "toneGuide": TONE_GUIDES[state.get("tone", "formal")],
            "words": LENGTH_WORDS[state.get("length", "medium")],
            "resume": json.dumps({"name": resume["personal"]["name"], **resume_for_prompt(resume)}, ensure_ascii=False),
            "title": job["title"],
            "company": job["company"] or "not stated",
            "responsibilities": "; ".join(job["responsibilities"]) or "none listed",
            "matched": matched_labels(state["matchResult"]),
            "gaps": gap_lines(state["gaps"]),
        },
    )
    warnings = check_cover_letter(letter, resume, state["resumeText"], job, state["jobText"], state["gaps"])
    return {"coverLetter": letter, "coverLetterWarnings": warnings}
