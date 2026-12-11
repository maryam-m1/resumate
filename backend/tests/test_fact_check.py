from app.services.fact_check import check_cover_letter, check_suggestions, find_resume_bullet, problems_in_rewrite, resume_facts
from tests.fakes import JOB, JOB_TEXT, LETTER, RESUME, RESUME_TEXT, SUGGESTIONS

GAPS = [{"skill": "django", "status": "Missing"}, {"skill": "rest api", "status": "Missing"}]
FACTS = resume_facts(RESUME, RESUME_TEXT)


def test_invented_skill_company_number_and_degree_are_caught():
    def problems(text):
        return " ".join(problems_in_rewrite(text, RESUME, FACTS, ["django"]))

    assert "Django" in problems("Built a library app with Django")
    assert "Microsoft" in problems("Built a library app for Microsoft")
    assert "40" in problems("Built a library app that saved 40 hours")
    assert "Master" in problems("Built a library app during a Master degree")
    assert problems("Built a Python program that manages books using SQL") == ""


def test_only_honest_suggestions_survive():
    checked, removed = check_suggestions(SUGGESTIONS, RESUME, RESUME_TEXT, GAPS)
    assert len(checked["rewrites"]) == 1
    assert len(removed) == 1
    assert checked["learnFirst"][0]["skill"] == "Django"


def test_rewrite_of_a_line_not_on_the_resume_is_rejected():
    assert find_resume_bullet("Led a team of ten engineers", RESUME) is None
    assert find_resume_bullet("made a python program to manage library books with SQL.", RESUME)


def test_cover_letter_may_show_interest_but_not_claim_a_missing_skill():
    assert check_cover_letter(LETTER, RESUME, RESUME_TEXT, JOB, JOB_TEXT, GAPS) == []
    claimed = LETTER.replace("I am keen to learn Django in your team.", "I have built many Django systems.")
    assert "Django" in check_cover_letter(claimed, RESUME, RESUME_TEXT, JOB, JOB_TEXT, GAPS)[0]
