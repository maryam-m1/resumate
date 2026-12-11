from fastapi import APIRouter, Depends, HTTPException, Query

from app.database import find_owned, get_database, now, serialize
from app.schemas import JobCreate
from app.security import get_current_user
from app.services import adzuna

router = APIRouter(prefix="/jobs", tags=["Jobs"])


async def save_job(user_id, body: JobCreate) -> dict:
    job = {
        "userId": user_id,
        "title": body.title.strip(),
        "company": body.company.strip(),
        "link": body.link,
        "description": body.description.strip(),
        "parsed": None,
        "createdAt": now(),
    }
    result = await get_database().jobs.insert_one(job)
    job["_id"] = result.inserted_id
    return job


@router.get("/search")
async def search_jobs(
    keyword: str = Query(min_length=2, max_length=100),
    location: str = Query(default="", max_length=100),
    country: str = "gb",
    jobType: str = "",
    page: int = Query(default=1, ge=1, le=20),
    user: dict = Depends(get_current_user),
):
    if country not in adzuna.COUNTRIES:
        raise HTTPException(422, "Adzuna does not cover this country. Paste a job description instead.")
    return await adzuna.search_jobs(keyword, location, country, jobType, page)


@router.get("/search/options")
async def search_options(user: dict = Depends(get_current_user)):
    return {"configured": adzuna.is_configured(), "countries": adzuna.COUNTRIES}


@router.post("", status_code=201)
async def create_job(body: JobCreate, user: dict = Depends(get_current_user)):
    return serialize(await save_job(user["_id"], body))


@router.get("")
async def list_jobs(user: dict = Depends(get_current_user)):
    jobs = await get_database().jobs.find({"userId": user["_id"]}).sort("createdAt", -1).to_list(None)
    return [serialize(job) for job in jobs]


@router.get("/{job_id}")
async def get_job(job_id: str, user: dict = Depends(get_current_user)):
    return serialize(await find_owned("jobs", job_id, user["_id"], "Job"))


@router.delete("/{job_id}", status_code=204)
async def delete_job(job_id: str, user: dict = Depends(get_current_user)):
    job = await find_owned("jobs", job_id, user["_id"], "Job")
    await get_database().jobs.delete_one({"_id": job["_id"]})
