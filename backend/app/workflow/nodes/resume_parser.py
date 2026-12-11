import asyncio

from app.schemas import ParsedResume
from app.services.llm import generate_structured
from app.services.pdf_text import extract_text
from app.workflow.prompts import RESUME_HUMAN, RESUME_SYSTEM
from app.workflow.tracing import traced


@traced("Resume Parser")
async def resume_parser_node(state):
    if state.get("parsedResume"):
        return {"traceDetails": {"note": "Already parsed, read from shared state"}}
    text = await asyncio.to_thread(extract_text, state["pdfBytes"])
    parsed, attempts = await generate_structured(
        ParsedResume, RESUME_SYSTEM, RESUME_HUMAN, {"resumeText": text[:12000]}
    )
    return {
        "resumeText": text,
        "parsedResume": parsed.model_dump(),
        "traceDetails": {"note": "Parsed on the second attempt"} if attempts > 1 else {},
    }
