import os

os.environ.update({
    "JWT_SECRET": "test-secret-that-is-long-enough-for-hs256",
    "GROQ_API_KEY": "test",
    "GROQ_STRUCTURED_METHOD": "json_schema",
    "ADZUNA_APP_ID": "",
    "ADZUNA_APP_KEY": "",
    "AI_REQUESTS_PER_MINUTE": "10",
})

import pytest
from httpx import ASGITransport, AsyncClient
from mongomock_motor import AsyncMongoMockClient

from app import database, security
from app.main import app
from app.services import embeddings, llm, scoring
from tests.fakes import FakeLlm, fake_encode


@pytest.fixture
async def db():
    mock = AsyncMongoMockClient(tz_aware=True)["resumate_test"]
    database.set_database(mock)
    await database.create_indexes()
    yield mock
    database.set_database(None)


@pytest.fixture
def fake_llm(monkeypatch):
    fake = FakeLlm()
    monkeypatch.setattr(llm, "get_llm", fake)
    monkeypatch.setattr(embeddings, "encode", fake_encode)
    scoring.load_thresholds.cache_clear()
    embeddings._memory_cache.clear()
    security._request_times.clear()
    return fake


@pytest.fixture
async def client(db, fake_llm):
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as http:
        yield http


async def signup(client, email="ayesha@example.com"):
    response = await client.post("/api/auth/signup", json={"name": "Ayesha Khan", "email": email, "password": "password123"})
    assert response.status_code == 201
    return {"Authorization": f"Bearer {response.json()['token']}"}
