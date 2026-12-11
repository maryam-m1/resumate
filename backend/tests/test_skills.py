import pytest

from app.services.skills import normalize_skills, skills_in_text


@pytest.mark.parametrize("raw, expected", [
    (["ReactJS", "React.js", "react"], ["react"]),
    (["Restful APIs"], ["rest api"]),
    (["HTML5/CSS3"], ["html", "css"]),
    (["Python 3.11", "python"], ["python"]),
    (["CI/CD"], ["ci/cd"]),
    (["  Custom Tool "], ["custom tool"]),
    (["Python (basic)"], ["python"]),
])
def test_aliases_become_one_name(raw, expected):
    assert normalize_skills(raw) == expected


def test_skills_in_text_ignores_everyday_words():
    assert skills_in_text("I will go and rest, then express my interest in the next step") == set()
    assert {"python", "django", "c++"} <= skills_in_text("Used Python, Django and C++ daily.")


def test_javascript_is_not_java():
    assert "java" not in skills_in_text("Built with JavaScript")
