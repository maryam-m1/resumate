import html
import re

import httpx

from app.config import get_settings
from app.errors import ServiceUnavailableError

COUNTRIES = {
    "gb": "United Kingdom", "us": "United States", "at": "Austria", "au": "Australia", "be": "Belgium",
    "br": "Brazil", "ca": "Canada", "ch": "Switzerland", "de": "Germany", "es": "Spain", "fr": "France",
    "in": "India", "it": "Italy", "mx": "Mexico", "nl": "Netherlands", "nz": "New Zealand", "pl": "Poland",
    "sg": "Singapore", "za": "South Africa",
}
JOB_TYPES = ("full_time", "part_time", "contract", "permanent")


def is_configured() -> bool:
    settings = get_settings()
    return bool(settings.adzuna_app_id and settings.adzuna_app_key)


def plain_text(value: str) -> str:
    return html.unescape(re.sub(r"<[^>]+>", "", value or "")).strip()


async def search_jobs(keyword: str, location: str, country: str, job_type: str, page: int) -> dict:
    if not is_configured():
        raise ServiceUnavailableError("Job search is not set up. Add the Adzuna keys to backend/.env, or paste a job description instead.")
    settings = get_settings()
    params = {
        "app_id": settings.adzuna_app_id,
        "app_key": settings.adzuna_app_key,
        "results_per_page": 10,
        "what": keyword,
        "content-type": "application/json",
    }
    if location:
        params["where"] = location
    if job_type in JOB_TYPES:
        params[job_type] = 1
    elif job_type == "internship":
        params["what"] = f"{keyword} internship"
    try:
        async with httpx.AsyncClient(timeout=15) as client:
            response = await client.get(f"https://api.adzuna.com/v1/api/jobs/{country}/search/{page}", params=params)
    except httpx.HTTPError as error:
        raise ServiceUnavailableError("Adzuna could not be reached. Paste a job description instead.") from error
    if response.status_code in (401, 403):
        raise ServiceUnavailableError("Adzuna rejected the API keys. Check ADZUNA_APP_ID and ADZUNA_APP_KEY in backend/.env.")
    if response.status_code != 200:
        raise ServiceUnavailableError("Adzuna could not complete the search. Try again, or paste a job description instead.")
    data = response.json()
    return {
        "total": data.get("count", 0),
        "jobs": [
            {
                "id": str(item.get("id", "")),
                "title": plain_text(item.get("title", "")),
                "company": item.get("company", {}).get("display_name", ""),
                "location": item.get("location", {}).get("display_name", ""),
                "jobType": (item.get("contract_time") or item.get("contract_type") or "").replace("_", " "),
                "posted": item.get("created", "")[:10],
                "link": item.get("redirect_url", ""),
                "description": plain_text(item.get("description", "")),
            }
            for item in data.get("results", [])
        ],
    }
