from app.schemas import ParsedJob
from app.services.llm import generate_structured
from app.workflow.prompts import JOB_HUMAN, JOB_SYSTEM
from app.workflow.tracing import traced


@traced("Job Description Analyzer")
async def jd_analyzer_node(state):
    if state.get("parsedJob"):
        return {"traceDetails": {"note": "Already analysed, read from shared state"}}
    parsed, attempts = await generate_structured(
        ParsedJob, JOB_SYSTEM, JOB_HUMAN, {"jobText": state["jobText"][:10000]}, max_tokens=2500
    )
    return {
        "parsedJob": parsed.model_dump(),
        "traceDetails": {"note": "Analysed on the second attempt"} if attempts > 1 else {},
    }
