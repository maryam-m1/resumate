import pytest

from app.errors import EmptyPdfError, StructuredOutputError
from app.workflow.runner import run_workflow
from tests.fakes import JOB_TEXT, RESUME, RESUME_TEXT, make_pdf


def names(metrics):
    return [entry["node"] for entry in metrics["nodes"]]


async def test_upload_runs_only_the_parser(db, fake_llm):
    result, metrics = await run_workflow({"pdfBytes": make_pdf(RESUME_TEXT)})
    assert result["parsedResume"]["personal"]["name"] == "Ayesha Khan"
    assert names(metrics) == ["Resume Parser"]


async def test_parser_retries_once_with_the_error(db, fake_llm):
    fake_llm.fail_next = 1
    await run_workflow({"pdfBytes": make_pdf(RESUME_TEXT)})
    assert len(fake_llm.calls) == 2
    assert "skills field is missing" in fake_llm.calls[1][1]


async def test_parser_gives_up_after_one_retry(db, fake_llm):
    fake_llm.fail_next = 2
    with pytest.raises(StructuredOutputError):
        await run_workflow({"pdfBytes": make_pdf(RESUME_TEXT)})
    assert len(fake_llm.calls) == 2


async def test_scanned_pdf_is_refused(db, fake_llm):
    with pytest.raises(EmptyPdfError):
        await run_workflow({"pdfBytes": make_pdf()})


@pytest.mark.parametrize("wants_letter, expected", [(False, 6), (True, 7)])
async def test_cover_letter_runs_only_on_request(db, fake_llm, wants_letter, expected):
    state = {"resumeText": RESUME_TEXT, "parsedResume": RESUME, "jobText": JOB_TEXT, "coverLetterRequested": wants_letter}
    result, metrics = await run_workflow(state)
    assert len(metrics["nodes"]) == expected
    assert ("coverLetter" in result) is wants_letter
    assert "ParsedResume" not in [call[0] for call in fake_llm.calls]
    assert result["matchResult"]["score"] == 60.0


async def test_same_input_gives_same_score(db, fake_llm):
    state = {"resumeText": RESUME_TEXT, "parsedResume": RESUME, "jobText": JOB_TEXT}
    scores = [(await run_workflow(state))[0]["matchResult"] for _ in range(2)]
    assert scores[0] == scores[1]


async def test_related_skill_is_partial_and_embeddings_are_cached(db, fake_llm):
    resume = {**RESUME, "skills": [*RESUME["skills"], "Flask"]}
    state = {"resumeText": RESUME_TEXT, "parsedResume": resume, "jobText": JOB_TEXT}
    result, _ = await run_workflow(state)
    django = next(row for row in result["matchResult"]["requirements"] if row["skill"] == "django")
    assert (django["status"], django["matchedLabel"]) == ("Partially Matched", "Flask")
    assert result["matchResult"]["score"] == 70.0
    assert await db.embedding_cache.count_documents({"skill": "Django"}) == 1
