import asyncio
import logging
from contextlib import asynccontextmanager

import groq
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pymongo.errors import PyMongoError

from app.config import get_settings
from app.database import close_database, create_indexes
from app.errors import AppError
from app.routes import applications, auth, cover_letters, jobs, matches, resumes
from app.services.embeddings import load_model

logging.basicConfig(level=logging.INFO, format="%(levelname)s  %(message)s")
logger = logging.getLogger("resumate")


async def warm_up_model():
    try:
        await asyncio.to_thread(load_model)
        logger.info("Sentence Transformer model is ready")
    except AppError as error:
        logger.warning(error.message)


@asynccontextmanager
async def lifespan(app: FastAPI):
    if len(get_settings().jwt_secret) < 32:
        raise RuntimeError("JWT_SECRET in backend/.env must be at least 32 characters. Run the setup script to create one.")
    try:
        await create_indexes()
    except PyMongoError as error:
        raise RuntimeError(
            "MongoDB could not be reached. Check MONGODB_URI in backend/.env, and in Atlas check that "
            "Network Access allows your IP address."
        ) from error
    warm_up = asyncio.create_task(warm_up_model())
    yield
    warm_up.cancel()
    await close_database()


app = FastAPI(
    title="RESUMATE API",
    description="AI-powered job search and application assistant",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=get_settings().origin_list,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["Content-Disposition", "Retry-After"],
)

for module in (auth, resumes, jobs, matches, cover_letters, applications):
    app.include_router(module.router, prefix="/api")


@app.get("/api/health", tags=["Health"])
async def health():
    return {"status": "ok"}


def error_response(status_code: int, message: str) -> JSONResponse:
    return JSONResponse(status_code=status_code, content={"detail": message})


@app.exception_handler(AppError)
async def handle_app_error(request: Request, error: AppError):
    return error_response(error.status_code, error.message)


@app.exception_handler(RequestValidationError)
async def handle_validation_error(request: Request, error: RequestValidationError):
    first = error.errors()[0]
    field = str(first["loc"][-1]) if first["loc"] else "Input"
    message = first["msg"].replace("Value error, ", "")
    return error_response(422, f"{field}: {message}")


@app.exception_handler(groq.GroqError)
async def handle_groq_error(request: Request, error: groq.GroqError):
    logger.error("Groq error: %s", error)
    if isinstance(error, groq.RateLimitError):
        return error_response(429, "The Groq rate limit was reached. Wait a minute and try again.")
    if isinstance(error, (groq.AuthenticationError, groq.PermissionDeniedError)):
        return error_response(503, "Groq rejected the API key. Check GROQ_API_KEY in backend/.env.")
    if isinstance(error, groq.NotFoundError):
        return error_response(503, "The Groq model was not found. Set GROQ_MODEL in backend/.env to a current production model.")
    if isinstance(error, groq.APIStatusError) and error.status_code == 413:
        return error_response(413, "This resume and job description are too long for the current Groq plan. Shorten the job description.")
    return error_response(502, "The AI service did not respond. Please try again.")


@app.exception_handler(PyMongoError)
async def handle_database_error(request: Request, error: PyMongoError):
    logger.error("Database error: %s", error)
    return error_response(503, "The database is not reachable. Please try again.")
