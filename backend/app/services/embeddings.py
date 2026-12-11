import asyncio
from functools import lru_cache

import numpy as np

from app.config import get_settings
from app.database import get_database
from app.errors import ServiceUnavailableError

_memory_cache: dict[tuple[str, str], np.ndarray] = {}


@lru_cache(maxsize=1)
def load_model():
    try:
        from sentence_transformers import SentenceTransformer

        return SentenceTransformer(get_settings().embedding_model)
    except Exception as error:
        raise ServiceUnavailableError(
            "The Sentence Transformer model could not be loaded. It is downloaded once on first use, "
            "so check your internet connection and try again."
        ) from error


def encode(texts: list[str]) -> np.ndarray:
    return load_model().encode(texts, normalize_embeddings=True, convert_to_numpy=True, show_progress_bar=False)


async def embed_skills(skills: list[str]) -> dict[str, np.ndarray]:
    model_name = get_settings().embedding_model
    missing = [skill for skill in skills if (model_name, skill) not in _memory_cache]
    if missing:
        cache = get_database().embedding_cache
        stored = await cache.find({"model": model_name, "skill": {"$in": missing}}).to_list(None)
        for item in stored:
            _memory_cache[(model_name, item["skill"])] = np.array(item["vector"], dtype=np.float32)
        missing = [skill for skill in missing if (model_name, skill) not in _memory_cache]
    if missing:
        vectors = await asyncio.to_thread(encode, missing)
        for skill, vector in zip(missing, vectors):
            _memory_cache[(model_name, skill)] = vector
            await cache.update_one(
                {"model": model_name, "skill": skill},
                {"$set": {"vector": [float(value) for value in vector]}},
                upsert=True,
            )
    return {skill: _memory_cache[(model_name, skill)] for skill in skills}


def _document_vector(text: str) -> np.ndarray:
    words = text.split()
    chunks = [" ".join(words[start:start + 160]) for start in range(0, len(words), 160)] or [""]
    vector = encode(chunks).mean(axis=0)
    norm = np.linalg.norm(vector)
    return vector / norm if norm else vector


async def document_similarity(first: str, second: str) -> float:
    first_vector, second_vector = await asyncio.to_thread(
        lambda: (_document_vector(first), _document_vector(second))
    )
    return float(np.dot(first_vector, second_vector))
