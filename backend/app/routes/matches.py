from fastapi import APIRouter, Depends, HTTPException

from app.database import find_owned, get_database, now, serialize
from app.routes.jobs import save_job
from app.schemas import CoverLetterCreate, MatchCreate
from app.security import ai_rate_limit, get_current_user
from app.workflow.runner import run_workflow

router = APIRouter(prefix="/matches", tags=["Match reports"])


async def pick_resume(resume_id: str | None, user_id) -> dict:
    if resume_id:
        return await find_owned("resumes", resume_id, user_id, "Resume")
    resume = await get_database().resumes.find_one({"userId": user_id, "isActive": True})
    if resume is None:
        raise HTTPException(409, "Upload a resume before matching a job.")
    return resume


async def store_letter(user_id, report_id, result: dict, tone: str, length: str, metrics: dict) -> dict:
    letters = get_database().cover_letters
    key = {"userId": user_id, "reportId": report_id}
    values = {
        "content": result["coverLetter"],
        "warnings": result["coverLetterWarnings"],
        "tone": tone,
        "length": length,
        "metrics": metrics,
        "updatedAt": now(),
    }
    await letters.update_one(key, {"$set": values}, upsert=True)
    return await letters.find_one(key)


async def full_report(report: dict) -> dict:
    db = get_database()
    suggestions = await db.suggestions.find_one({"reportId": report["_id"], "userId": report["userId"]})
    letter = await db.cover_letters.find_one({"reportId": report["_id"], "userId": report["userId"]})
    application = await db.applications.find_one({"reportId": report["_id"], "userId": report["userId"]})
    return {
        **serialize(report),
        "suggestions": serialize(suggestions) if suggestions else None,
        "coverLetter": serialize(letter) if letter else None,
        "applicationId": str(application["_id"]) if application else None,
    }


@router.post("", status_code=201)
async def create_match(body: MatchCreate, user: dict = Depends(ai_rate_limit)):
    resume = await pick_resume(body.resumeId, user["_id"])
    if body.jobId:
        job = await find_owned("jobs", body.jobId, user["_id"], "Job")
    elif body.job:
        job = await save_job(user["_id"], body.job)
    else:
        raise HTTPException(422, "Paste a job description first.")

    db = get_database()
    state = {
        "resumeText": resume["resumeText"],
        "parsedResume": resume["parsed"],
        "jobText": job["description"],
        "coverLetterRequested": body.coverLetter,
        "tone": body.tone,
        "length": body.length,
    }
    if job.get("parsed"):
        state["parsedJob"] = job["parsed"]
    try:
        result, metrics = await run_workflow(state)
    except Exception:
        if body.job and not body.jobId:
            await db.jobs.delete_one({"_id": job["_id"]})
        raise

    parsed_job = result["parsedJob"]
    title = job["title"] or parsed_job["title"] or "Untitled job"
    company = job["company"] or parsed_job["company"]
    await db.jobs.update_one(
        {"_id": job["_id"]}, {"$set": {"title": title, "company": company, "parsed": parsed_job}}
    )
    report = {
        "userId": user["_id"],
        "resumeId": resume["_id"],
        "resumeLabel": resume["label"],
        "jobId": job["_id"],
        "job": {
            "title": title,
            "company": company,
            "link": job["link"],
            "experienceLevel": parsed_job["experienceLevel"],
            "educationRequirement": parsed_job["educationRequirement"],
            "responsibilities": parsed_job["responsibilities"],
        },
        "match": result["matchResult"],
        "gaps": result["gaps"],
        "metrics": metrics,
        "createdAt": now(),
    }
    inserted = await db.match_reports.insert_one(report)
    report["_id"] = inserted.inserted_id
    await db.suggestions.insert_one({
        "userId": user["_id"],
        "reportId": report["_id"],
        **result["suggestions"],
        "removed": result["removedSuggestions"],
    })
    if body.coverLetter:
        await store_letter(user["_id"], report["_id"], result, body.tone, body.length, {})
    return await full_report(report)


@router.get("")
async def list_matches(user: dict = Depends(get_current_user)):
    reports = await get_database().match_reports.find({"userId": user["_id"]}).sort("createdAt", -1).to_list(None)
    summaries = []
    for report in reports:
        rows = report["match"]["requirements"]
        summaries.append({
            "id": str(report["_id"]),
            "title": report["job"]["title"],
            "company": report["job"]["company"],
            "resumeLabel": report["resumeLabel"],
            "score": report["match"]["score"],
            "matched": sum(row["status"] == "Matched" for row in rows),
            "partial": sum(row["status"] == "Partially Matched" for row in rows),
            "missing": sum(row["status"] == "Missing" for row in rows),
            "createdAt": report["createdAt"].isoformat(),
        })
    return summaries


@router.get("/{report_id}")
async def get_match(report_id: str, user: dict = Depends(get_current_user)):
    return await full_report(await find_owned("match_reports", report_id, user["_id"], "Report"))


@router.delete("/{report_id}", status_code=204)
async def delete_match(report_id: str, user: dict = Depends(get_current_user)):
    report = await find_owned("match_reports", report_id, user["_id"], "Report")
    db = get_database()
    await db.suggestions.delete_many({"reportId": report["_id"], "userId": user["_id"]})
    await db.cover_letters.delete_many({"reportId": report["_id"], "userId": user["_id"]})
    await db.applications.update_many({"reportId": report["_id"], "userId": user["_id"]}, {"$set": {"reportId": None}})
    await db.match_reports.delete_one({"_id": report["_id"]})


@router.post("/{report_id}/cover-letter", status_code=201)
async def generate_cover_letter(report_id: str, body: CoverLetterCreate, user: dict = Depends(ai_rate_limit)):
    report = await find_owned("match_reports", report_id, user["_id"], "Report")
    resume = await find_owned("resumes", str(report["resumeId"]), user["_id"], "The resume for this report")
    job = await find_owned("jobs", str(report["jobId"]), user["_id"], "The job for this report")
    result, metrics = await run_workflow({
        "resumeText": resume["resumeText"],
        "parsedResume": resume["parsed"],
        "jobText": job["description"],
        "parsedJob": {**job["parsed"], "title": report["job"]["title"], "company": report["job"]["company"]},
        "matchResult": report["match"],
        "gaps": report["gaps"],
        "coverLetterRequested": True,
        "tone": body.tone,
        "length": body.length,
    })
    return serialize(await store_letter(user["_id"], report["_id"], result, body.tone, body.length, metrics))
