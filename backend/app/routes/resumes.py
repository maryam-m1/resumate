from fastapi import APIRouter, Depends, HTTPException, UploadFile

from app.database import find_owned, get_database, now, serialize
from app.schemas import ResumeUpdate
from app.security import ai_rate_limit, get_current_user
from app.workflow.runner import run_workflow

router = APIRouter(prefix="/resumes", tags=["Resumes"])

MAX_PDF_BYTES = 5 * 1024 * 1024


def resume_view(resume: dict) -> dict:
    resume = dict(resume)
    resume.pop("resumeText", None)
    return serialize(resume)


async def make_active(user_id, resume_id):
    resumes = get_database().resumes
    await resumes.update_many({"userId": user_id, "_id": {"$ne": resume_id}}, {"$set": {"isActive": False}})
    await resumes.update_one({"_id": resume_id, "userId": user_id}, {"$set": {"isActive": True}})


@router.post("", status_code=201)
async def upload_resume(file: UploadFile, user: dict = Depends(ai_rate_limit)):
    pdf_bytes = await file.read(MAX_PDF_BYTES + 1)
    if len(pdf_bytes) > MAX_PDF_BYTES:
        raise HTTPException(413, "The PDF is larger than 5 MB.")
    if b"%PDF" not in pdf_bytes[:1024]:
        raise HTTPException(415, "Only PDF files are supported.")
    result, metrics = await run_workflow({"pdfBytes": pdf_bytes})
    label = (file.filename or "Resume").rsplit(".", 1)[0][:80] or "Resume"
    resume = {
        "userId": user["_id"],
        "label": label,
        "resumeText": result["resumeText"],
        "parsed": result["parsedResume"],
        "metrics": metrics,
        "isActive": True,
        "createdAt": now(),
        "updatedAt": now(),
    }
    inserted = await get_database().resumes.insert_one(resume)
    resume["_id"] = inserted.inserted_id
    await make_active(user["_id"], inserted.inserted_id)
    return resume_view(resume)


@router.get("")
async def list_resumes(user: dict = Depends(get_current_user)):
    resumes = await get_database().resumes.find({"userId": user["_id"]}).sort("createdAt", -1).to_list(None)
    return [resume_view(resume) for resume in resumes]


@router.get("/{resume_id}")
async def get_resume(resume_id: str, user: dict = Depends(get_current_user)):
    return resume_view(await find_owned("resumes", resume_id, user["_id"], "Resume"))


@router.put("/{resume_id}")
async def update_resume(resume_id: str, body: ResumeUpdate, user: dict = Depends(get_current_user)):
    resume = await find_owned("resumes", resume_id, user["_id"], "Resume")
    changes = {"updatedAt": now()}
    if body.label is not None:
        changes["label"] = body.label.strip()
    if body.parsed is not None:
        changes["parsed"] = body.parsed.model_dump()
    await get_database().resumes.update_one({"_id": resume["_id"]}, {"$set": changes})
    return resume_view({**resume, **changes})


@router.post("/{resume_id}/activate")
async def activate_resume(resume_id: str, user: dict = Depends(get_current_user)):
    resume = await find_owned("resumes", resume_id, user["_id"], "Resume")
    await make_active(user["_id"], resume["_id"])
    return resume_view({**resume, "isActive": True})


@router.delete("/{resume_id}", status_code=204)
async def delete_resume(resume_id: str, user: dict = Depends(get_current_user)):
    resume = await find_owned("resumes", resume_id, user["_id"], "Resume")
    resumes = get_database().resumes
    await resumes.delete_one({"_id": resume["_id"]})
    if resume.get("isActive"):
        newest = await resumes.find_one({"userId": user["_id"]}, sort=[("createdAt", -1)])
        if newest:
            await make_active(user["_id"], newest["_id"])
