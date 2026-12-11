import pytest

from tests.conftest import signup
from tests.fakes import JOB_TEXT, RESUME, RESUME_TEXT, make_pdf


async def upload(client, headers, pdf=None, name="My CV.pdf"):
    return await client.post("/api/resumes", headers=headers, files={"file": (name, pdf or make_pdf(RESUME_TEXT), "application/pdf")})


async def match(client, headers, **extra):
    return await client.post("/api/matches", headers=headers, json={"job": {"description": JOB_TEXT}, **extra})


async def test_signup_login_and_protection(client, db):
    headers = await signup(client)
    assert (await client.get("/api/auth/me", headers=headers)).json()["email"] == "ayesha@example.com"
    assert (await client.get("/api/resumes")).status_code == 401
    assert (await client.get("/api/auth/me", headers={"Authorization": "Bearer nope"})).status_code == 401
    bad = await client.post("/api/auth/login", json={"email": "ayesha@example.com", "password": "wrong-one"})
    assert bad.status_code == 401
    duplicate = await client.post("/api/auth/signup", json={"name": "Copy", "email": "AYESHA@example.com", "password": "password123"})
    assert duplicate.status_code == 409
    stored = await db.users.find_one({})
    assert stored["passwordHash"].startswith("$2") and "password" not in stored


async def test_resume_upload_correction_and_versions(client, db):
    headers = await signup(client)
    first = (await upload(client, headers)).json()
    assert first["isActive"] and "resumeText" not in first
    assert "pdfBytes" not in await db.resumes.find_one({})
    corrected = {**RESUME, "skills": ["Python", "Django"]}
    saved = await client.put(f"/api/resumes/{first['id']}", headers=headers, json={"parsed": corrected})
    assert saved.json()["parsed"]["skills"] == ["Python", "Django"]
    second = (await upload(client, headers, name="Second.pdf")).json()
    active = [item["id"] for item in (await client.get("/api/resumes", headers=headers)).json() if item["isActive"]]
    assert active == [second["id"]]
    await client.delete(f"/api/resumes/{second['id']}", headers=headers)
    remaining = (await client.get("/api/resumes", headers=headers)).json()
    assert [item["isActive"] for item in remaining] == [True]


async def test_bad_uploads(client):
    headers = await signup(client)
    assert (await upload(client, headers, b"hello there")).status_code == 415
    scanned = await upload(client, headers, make_pdf())
    assert scanned.status_code == 422 and "scanned" in scanned.json()["detail"]


async def test_match_needs_resume_and_real_text(client):
    headers = await signup(client)
    assert (await match(client, headers)).status_code == 409
    short = await client.post("/api/matches", headers=headers, json={"job": {"description": "too short"}})
    assert short.status_code == 422


async def test_full_flow(client):
    headers = await signup(client)
    await upload(client, headers)
    response = await match(client, headers)
    assert response.status_code == 201
    report = response.json()
    assert report["match"]["score"] == 60.0
    assert report["job"]["title"] == "Python Developer Intern"
    assert [gap["label"] for gap in report["gaps"]] == ["Django", "REST API"]
    assert len(report["suggestions"]["rewrites"]) == 1 and len(report["suggestions"]["removed"]) == 1
    assert report["coverLetter"] is None

    letter = (await client.post(f"/api/matches/{report['id']}/cover-letter", headers=headers, json={"tone": "friendly", "length": "short"})).json()
    again = (await client.post(f"/api/matches/{report['id']}/cover-letter", headers=headers, json={})).json()
    assert again["id"] == letter["id"]
    edited = await client.put(f"/api/cover-letters/{letter['id']}", headers=headers, json={"content": "Dear team,\n\nMy “edited” letter."})
    assert edited.json()["content"].startswith("Dear team")
    pdf = await client.get(f"/api/cover-letters/{letter['id']}/export?format=pdf", headers=headers)
    assert pdf.content.startswith(b"%PDF")
    docx = await client.get(f"/api/cover-letters/{letter['id']}/export?format=docx", headers=headers)
    assert docx.content.startswith(b"PK")

    saved = (await client.post("/api/applications", headers=headers, json={"reportId": report["id"], "title": report["job"]["title"]})).json()
    assert (saved["matchScore"], saved["status"], saved["appliedDate"]) == (60.0, "Pending", None)
    moved = (await client.patch(f"/api/applications/{saved['id']}", headers=headers, json={"status": "Applied"})).json()
    assert moved["appliedDate"]
    board = (await client.get("/api/dashboard", headers=headers)).json()
    assert board["totalApplications"] == 1
    assert board["statusBreakdown"] == {"Applied": 1, "Pending": 0, "Interview": 0, "Rejected": 0, "Selected": 0}
    assert board["averageMatchScore"] == 60.0

    rerun = (await client.post("/api/matches", headers=headers, json={"jobId": report["jobId"]})).json()
    assert rerun["match"]["score"] == 60.0
    assert len((await client.get("/api/matches", headers=headers)).json()) == 2
    assert (await client.delete(f"/api/matches/{report['id']}", headers=headers)).status_code == 204
    tracked = (await client.get("/api/applications", headers=headers)).json()[0]
    assert tracked["reportId"] is None and tracked["matchScore"] == 60.0


async def test_users_cannot_reach_each_others_data(client):
    owner = await signup(client)
    resume = (await upload(client, owner)).json()
    report = (await match(client, owner, coverLetter=True)).json()
    item = (await client.post("/api/applications", headers=owner, json={"title": "Job"})).json()
    other = await signup(client, "other@example.com")
    for path in (f"/api/resumes/{resume['id']}", f"/api/matches/{report['id']}", f"/api/jobs/{report['jobId']}",
                 f"/api/cover-letters/{report['coverLetter']['id']}/export?format=pdf"):
        assert (await client.get(path, headers=other)).status_code == 404
    assert (await client.patch(f"/api/applications/{item['id']}", headers=other, json={"status": "Applied"})).status_code == 404
    assert (await client.get("/api/applications", headers=other)).json() == []


async def test_tracker_validation(client):
    headers = await signup(client)
    for body in ({"title": ""}, {"title": "Job", "status": "Unknown"}, {"title": "Job", "link": "javascript:alert(1)"}):
        assert (await client.post("/api/applications", headers=headers, json=body)).status_code == 422
    item = (await client.post("/api/applications", headers=headers, json={"title": "Job", "deadline": "2030-01-02"})).json()
    cleared = (await client.patch(f"/api/applications/{item['id']}", headers=headers, json={"deadline": None, "title": None})).json()
    assert cleared["deadline"] is None and cleared["title"] == "Job"


async def test_ai_endpoints_are_rate_limited(client):
    headers = await signup(client)
    codes = [(await upload(client, headers, b"not a pdf")).status_code for _ in range(11)]
    assert codes[-1] == 429 and 429 not in codes[:-1]


async def test_job_search_without_keys_points_to_paste(client):
    headers = await signup(client)
    response = await client.get("/api/jobs/search?keyword=python", headers=headers)
    assert response.status_code == 503 and "paste" in response.json()["detail"]


@pytest.mark.parametrize("item_id", ["nope", "64b000000000000000000000"])
async def test_unknown_ids_are_404(client, item_id):
    headers = await signup(client)
    assert (await client.get(f"/api/matches/{item_id}", headers=headers)).status_code == 404
