from datetime import date

from fastapi import APIRouter, Depends

from app.database import find_owned, get_database, now, serialize
from app.schemas import ApplicationCreate, ApplicationUpdate, Status
from app.security import get_current_user

router = APIRouter(tags=["Application tracker"])

STATUSES = ["Applied", "Pending", "Interview", "Rejected", "Selected"]


def date_text(value: date | None) -> str | None:
    return value.isoformat() if value else None


@router.post("/applications", status_code=201)
async def create_application(body: ApplicationCreate, user: dict = Depends(get_current_user)):
    db = get_database()
    application = body.model_dump(exclude={"reportId"})
    application["deadline"] = date_text(body.deadline)
    application["appliedDate"] = date_text(body.appliedDate)
    if body.status == "Applied" and not application["appliedDate"]:
        application["appliedDate"] = now().date().isoformat()
    application.update({"reportId": None, "matchScore": None})
    if body.reportId:
        report = await find_owned("match_reports", body.reportId, user["_id"], "Report")
        existing = await db.applications.find_one({"userId": user["_id"], "reportId": report["_id"]})
        if existing:
            return serialize(existing)
        application.update({"reportId": report["_id"], "matchScore": report["match"]["score"]})
    application.update({"userId": user["_id"], "createdAt": now(), "updatedAt": now()})
    result = await db.applications.insert_one(application)
    application["_id"] = result.inserted_id
    return serialize(application)


@router.get("/applications")
async def list_applications(status: Status | None = None, user: dict = Depends(get_current_user)):
    query = {"userId": user["_id"]}
    if status:
        query["status"] = status
    applications = await get_database().applications.find(query).sort("updatedAt", -1).to_list(None)
    return [serialize(application) for application in applications]


@router.patch("/applications/{application_id}")
async def update_application(application_id: str, body: ApplicationUpdate, user: dict = Depends(get_current_user)):
    application = await find_owned("applications", application_id, user["_id"], "Application")
    changes = body.model_dump(exclude_unset=True)
    for field in ("title", "status"):
        if field in changes and changes[field] is None:
            del changes[field]
    for field in ("deadline", "appliedDate"):
        if field in changes:
            changes[field] = date_text(changes[field])
    applied_date = changes.get("appliedDate", application.get("appliedDate"))
    if changes.get("status") == "Applied" and not applied_date:
        changes["appliedDate"] = now().date().isoformat()
    changes["updatedAt"] = now()
    await get_database().applications.update_one({"_id": application["_id"]}, {"$set": changes})
    return serialize({**application, **changes})


@router.delete("/applications/{application_id}", status_code=204)
async def delete_application(application_id: str, user: dict = Depends(get_current_user)):
    application = await find_owned("applications", application_id, user["_id"], "Application")
    await get_database().applications.delete_one({"_id": application["_id"]})


@router.get("/dashboard", tags=["Dashboard"])
async def dashboard(user: dict = Depends(get_current_user)):
    db = get_database()
    applications = await db.applications.find({"userId": user["_id"]}).sort("updatedAt", -1).to_list(None)
    breakdown = {status: 0 for status in STATUSES}
    for application in applications:
        breakdown[application["status"]] += 1
    scores = [application["matchScore"] for application in applications if application.get("matchScore") is not None]
    today = now().date().isoformat()
    upcoming = sorted(
        (item for item in applications if item.get("deadline") and item["deadline"] >= today and item["status"] == "Pending"),
        key=lambda item: item["deadline"],
    )
    return {
        "totalApplications": len(applications),
        "statusBreakdown": breakdown,
        "averageMatchScore": round(sum(scores) / len(scores), 1) if scores else None,
        "recent": [serialize(item) for item in applications[:5]],
        "upcomingDeadlines": [serialize(item) for item in upcoming[:5]],
        "resumeCount": await db.resumes.count_documents({"userId": user["_id"]}),
        "reportCount": await db.match_reports.count_documents({"userId": user["_id"]}),
    }
