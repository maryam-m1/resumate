import asyncio

from fastapi import APIRouter, Depends, HTTPException
from pymongo.errors import DuplicateKeyError

from app.database import get_database, now
from app.schemas import LoginRequest, SignupRequest
from app.security import create_token, get_current_user, hash_password, verify_password

router = APIRouter(prefix="/auth", tags=["Authentication"])


def user_view(user: dict) -> dict:
    return {"id": str(user["_id"]), "name": user["name"], "email": user["email"]}


@router.post("/signup", status_code=201)
async def signup(body: SignupRequest):
    user = {
        "name": body.name.strip(),
        "email": body.email.lower(),
        "passwordHash": await asyncio.to_thread(hash_password, body.password),
        "createdAt": now(),
    }
    try:
        result = await get_database().users.insert_one(user)
    except DuplicateKeyError:
        raise HTTPException(409, "An account with this email already exists. Log in instead.")
    user["_id"] = result.inserted_id
    return {"token": create_token(user["_id"]), "user": user_view(user)}


DUMMY_HASH = hash_password("timing-safe-dummy-password")


@router.post("/login")
async def login(body: LoginRequest):
    user = await get_database().users.find_one({"email": body.email.lower()})
    stored_hash = user["passwordHash"] if user else DUMMY_HASH
    valid = await asyncio.to_thread(verify_password, body.password, stored_hash)
    if not valid or user is None:
        raise HTTPException(401, "Email or password is incorrect.")
    return {"token": create_token(user["_id"]), "user": user_view(user)}


@router.get("/me")
async def me(user: dict = Depends(get_current_user)):
    return user_view(user)