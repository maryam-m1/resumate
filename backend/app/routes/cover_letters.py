import re
from typing import Literal

from fastapi import APIRouter, Depends, Response

from app.database import find_owned, get_database, now, serialize
from app.schemas import CoverLetterUpdate
from app.security import get_current_user
from app.services.letter_export import to_docx, to_pdf

router = APIRouter(prefix="/cover-letters", tags=["Cover letters"])

DOCX_TYPE = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"


@router.put("/{letter_id}")
async def update_letter(letter_id: str, body: CoverLetterUpdate, user: dict = Depends(get_current_user)):
    letter = await find_owned("cover_letters", letter_id, user["_id"], "Cover letter")
    changes = {"content": body.content, "warnings": [], "updatedAt": now()}
    await get_database().cover_letters.update_one({"_id": letter["_id"]}, {"$set": changes})
    return serialize({**letter, **changes})


@router.get("/{letter_id}/export")
async def export_letter(letter_id: str, format: Literal["pdf", "docx"], user: dict = Depends(get_current_user)):
    letter = await find_owned("cover_letters", letter_id, user["_id"], "Cover letter")
    report = await find_owned("match_reports", str(letter["reportId"]), user["_id"], "Report")
    content = to_pdf(letter["content"]) if format == "pdf" else to_docx(letter["content"])
    slug = re.sub(r"[^A-Za-z0-9]+", "-", report["job"]["title"]).strip("-")[:60] or "job"
    return Response(
        content,
        media_type="application/pdf" if format == "pdf" else DOCX_TYPE,
        headers={"Content-Disposition": f'attachment; filename="cover-letter-{slug}.{format}"'},
    )
