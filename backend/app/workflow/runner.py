import time

from langchain_core.callbacks import UsageMetadataCallbackHandler

from app.services.llm import usage_totals
from app.workflow.graph import get_graph


async def run_workflow(state: dict) -> tuple[dict, dict]:
    usage = UsageMetadataCallbackHandler()
    started = time.perf_counter()
    result = await get_graph().ainvoke(state, config={"callbacks": [usage]})
    metrics = {
        "seconds": round(time.perf_counter() - started, 2),
        "nodes": result.get("trace", []),
        **usage_totals(usage),
    }
    return result, metrics
