import time
from collections import defaultdict, deque
from datetime import timedelta

import bcrypt
import jwt
from bson import ObjectId
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.config import get_settings
from app.database import get_database, now

bearer = HTTPBearer(auto_error=False)
_request_times: dict[str, deque] = defaultdict(deque)


def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()


def verify_password(password: str, hashed: str) -> bool:
    return bcrypt.checkpw(password.encode(), hashed.encode())


def create_token(user_id: ObjectId) -> str:
    settings = get_settings()
    payload = {"sub": str(user_id), "exp": now() + timedelta(minutes=settings.jwt_expire_minutes)}
    return jwt.encode(payload, settings.jwt_secret, algorithm="HS256")


async def get_current_user(credentials: HTTPAuthorizationCredentials | None = Depends(bearer)) -> dict:
    unauthorized = HTTPException(status.HTTP_401_UNAUTHORIZED, "Please log in again.")
    if credentials is None:
        raise unauthorized
    try:
        payload = jwt.decode(
            credentials.credentials,
            get_settings().jwt_secret,
            algorithms=["HS256"],
            options={"require": ["exp", "sub"]},
        )
    except jwt.PyJWTError:
        raise unauthorized
    if not ObjectId.is_valid(payload["sub"]):
        raise unauthorized
    user = await get_database().users.find_one({"_id": ObjectId(payload["sub"])})
    if user is None:
        raise unauthorized
    return user


async def ai_rate_limit(user: dict = Depends(get_current_user)) -> dict:
    limit = get_settings().ai_requests_per_minute
    times = _request_times[str(user["_id"])]
    current = time.monotonic()
    while times and current - times[0] > 60:
        times.popleft()
    if len(times) >= limit:
        wait = int(60 - (current - times[0])) + 1
        raise HTTPException(
            status.HTTP_429_TOO_MANY_REQUESTS,
            f"You have used {limit} AI requests in the last minute. Try again in {wait} seconds.",
            headers={"Retry-After": str(wait)},
        )
    times.append(current)
    return user
