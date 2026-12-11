import logging

from groq import BadRequestError
from langchain_core.callbacks import UsageMetadataCallbackHandler
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_groq import ChatGroq
from pydantic import BaseModel

from app.config import get_settings
from app.errors import ServiceUnavailableError, StructuredOutputError

logger = logging.getLogger("resumate")


def get_llm(max_tokens: int, temperature: float = 0.0):
    settings = get_settings()
    if not settings.groq_api_key:
        raise ServiceUnavailableError("The Groq API key is missing. Add GROQ_API_KEY to backend/.env and restart the backend.")
    options = {"reasoning_effort": "low"} if settings.groq_model.startswith("openai/gpt-oss") else {}
    return ChatGroq(
        model=settings.groq_model,
        api_key=settings.groq_api_key,
        temperature=temperature,
        max_tokens=max_tokens,
        max_retries=2,
        timeout=90,
        **options,
    )


async def generate_structured(
    schema: type[BaseModel], system: str, human: str, values: dict, max_tokens: int = 3500
) -> tuple[BaseModel, int]:
    method = get_settings().groq_structured_method
    llm = get_llm(max_tokens).with_structured_output(schema, method=method, include_raw=True)
    messages = [("system", system), ("human", human + "{schemaNote}{errorNote}")]
    chain = ChatPromptTemplate.from_messages(messages) | llm
    schema_note = ""
    if method == "json_mode":
        schema_note = f"\n\nReply with one JSON object that follows this JSON schema:\n{schema.model_json_schema()}"
    error_note = ""
    for attempt in range(1, 3):
        try:
            result = await chain.ainvoke({**values, "schemaNote": schema_note, "errorNote": error_note})
            if result["parsed"] is not None:
                return result["parsed"], attempt
            error = result["parsing_error"] or "The reply was empty."
        except BadRequestError as bad_request:
            if "json" not in str(bad_request).lower():
                raise
            error = bad_request
        logger.warning("Structured output attempt %s failed for %s", attempt, schema.__name__)
        error_note = (
            "\n\nYour previous reply was rejected by validation with this error. Fix it and reply again.\n"
            + str(error)[:800]
        )
    raise StructuredOutputError("The AI reply was not in the expected format after one retry. Please try again.")


async def generate_text(system: str, human: str, values: dict, max_tokens: int = 1800) -> str:
    chain = ChatPromptTemplate.from_messages([("system", system), ("human", human)]) | get_llm(max_tokens, 0.4) | StrOutputParser()
    text = (await chain.ainvoke(values)).strip()
    if not text:
        raise StructuredOutputError("The AI returned an empty reply. Please try again.")
    return text


def usage_totals(handler: UsageMetadataCallbackHandler) -> dict:
    settings = get_settings()
    input_tokens = sum(item.get("input_tokens", 0) for item in handler.usage_metadata.values())
    output_tokens = sum(item.get("output_tokens", 0) for item in handler.usage_metadata.values())
    cost = (
        input_tokens * settings.groq_input_price_per_million + output_tokens * settings.groq_output_price_per_million
    ) / 1_000_000
    return {"inputTokens": input_tokens, "outputTokens": output_tokens, "totalTokens": input_tokens + output_tokens, "costUsd": round(cost, 6)}
