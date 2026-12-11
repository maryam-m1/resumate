from datetime import datetime, timezone

from bson import ObjectId
from pymongo import ASCENDING, DESCENDING, AsyncMongoClient

from app.config import get_settings
from app.errors import NotFoundError

_client = None
_database = None


def get_database():
    global _client, _database
    if _database is None:
        settings = get_settings()
        _client = AsyncMongoClient(settings.mongodb_uri, serverSelectionTimeoutMS=8000, tz_aware=True)
        _database = _client[settings.mongodb_db]
    return _database


def set_database(database):
    global _database
    _database = database


async def close_database():
    global _client, _database
    if _client is not None:
        await _client.close()
    _client = None
    _database = None


async def create_indexes():
    db = get_database()
    await db.users.create_index([("email", ASCENDING)], unique=True)
    await db.resumes.create_index([("userId", ASCENDING), ("createdAt", DESCENDING)])
    await db.jobs.create_index([("userId", ASCENDING), ("createdAt", DESCENDING)])
    await db.match_reports.create_index([("userId", ASCENDING), ("createdAt", DESCENDING)])
    await db.suggestions.create_index([("userId", ASCENDING), ("reportId", ASCENDING)])
    await db.cover_letters.create_index([("userId", ASCENDING), ("reportId", ASCENDING)])
    await db.applications.create_index([("userId", ASCENDING), ("status", ASCENDING)])
    await db.embedding_cache.create_index([("model", ASCENDING), ("skill", ASCENDING)], unique=True)


def now() -> datetime:
    return datetime.now(timezone.utc)


def to_object_id(value: str, label: str = "Item") -> ObjectId:
    if not ObjectId.is_valid(value):
        raise NotFoundError(f"{label} not found.")
    return ObjectId(value)


def serialize(document: dict) -> dict:
    result = {}
    for key, value in document.items():
        if key == "userId":
            continue
        name = "id" if key == "_id" else key
        if isinstance(value, ObjectId):
            value = str(value)
        elif isinstance(value, datetime):
            if value.tzinfo is None:
                value = value.replace(tzinfo=timezone.utc)
            value = value.isoformat()
        result[name] = value
    return result


async def find_owned(collection: str, item_id: str, user_id: ObjectId, label: str) -> dict:
    document = await get_database()[collection].find_one({"_id": to_object_id(item_id, label), "userId": user_id})
    if document is None:
        raise NotFoundError(f"{label} not found.")
    return document
