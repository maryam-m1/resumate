import zlib

import numpy as np
from fpdf import FPDF
from langchain_core.messages import AIMessage
from langchain_core.runnables import RunnableLambda

from app.schemas import ParsedJob, ParsedResume, ResumeSuggestions

RESUME = {
    "personal": {"name": "Ayesha Khan", "email": "ayesha@example.com", "phone": "", "location": "Lahore", "links": []},
    "summary": "Computer science student with Python and SQL projects.",
    "education": [{"degree": "BS Software Engineering", "institution": "University of the Punjab", "startDate": "2023", "endDate": "2027", "grade": ""}],
    "experience": [],
    "projects": [{"name": "Library Manager", "technologies": ["Python", "SQL"], "bullets": ["Made a Python program to manage library books with SQL"]}],
    "certifications": [],
    "skills": ["Python", "C++", "HTML", "CSS", "SQL", "Git"],
}
JOB = {
    "title": "Python Developer Intern",
    "company": "Nexa Labs",
    "requiredSkills": ["Python", "Django", "REST APIs", "SQL", "Git"],
    "preferredSkills": [],
    "experienceLevel": "Internship",
    "educationRequirement": "BS in progress",
    "responsibilities": ["Build web features"],
}
SUGGESTIONS = {
    "learnFirst": [{"skill": "Django", "reason": "It is required.", "firstStep": "Build one small Django REST API project."}],
    "highlights": [{"item": "Library Manager", "reason": "Shows Python and SQL."}],
    "rewrites": [
        {"original": "Made a Python program to manage library books with SQL", "rewritten": "Built a Python program that manages library books using SQL", "reason": "Stronger verb."},
        {"original": "Made a Python program to manage library books with SQL", "rewritten": "Built a Django app at Google that cut costs by 40%", "reason": "Invented."},
    ],
}
LETTER = (
    "Dear Hiring Manager,\n\nI am applying for the Python Developer Intern role at Nexa Labs. My Library Manager project uses "
    "Python and SQL.\n\nI am keen to learn Django in your team.\n\nSincerely,\nAyesha Khan"
)
JOB_TEXT = (
    "Python Developer Intern at Nexa Labs. You will build web features with our team. Required skills: Python, Django, "
    "REST APIs, SQL and Git. Students in their final years are welcome to apply."
)


class FakeLlm:
    def __init__(self):
        self.calls = []
        self.fail_next = 0
        self.replies = {ParsedResume: RESUME, ParsedJob: JOB, ResumeSuggestions: SUGGESTIONS}
        self.letter = LETTER

    def __call__(self, max_tokens, temperature=0.0):
        owner = self

        class Model(RunnableLambda):
            def __init__(self):
                super().__init__(lambda prompt: owner.text_reply(prompt))

            def with_structured_output(self, schema, **options):
                return RunnableLambda(lambda prompt: owner.structured_reply(schema, prompt))

        return Model()

    def text_reply(self, prompt):
        self.calls.append(("letter", prompt.to_string()))
        return AIMessage(content=self.letter)

    def structured_reply(self, schema, prompt):
        self.calls.append((schema.__name__, prompt.to_string()))
        if self.fail_next:
            self.fail_next -= 1
            return {"raw": None, "parsed": None, "parsing_error": ValueError("skills field is missing")}
        return {"raw": None, "parsed": schema.model_validate(self.replies[schema]), "parsing_error": None}


def base_vector(text: str) -> np.ndarray:
    vector = np.random.default_rng(zlib.crc32(text.lower().encode())).normal(size=384)
    return vector / np.linalg.norm(vector)


def fake_encode(texts):
    vectors = []
    for text in texts:
        if text.lower() == "flask":
            vector = 0.6 * base_vector("django") + 0.8 * base_vector("flask")
        else:
            vector = base_vector(text)
        vectors.append(vector / np.linalg.norm(vector))
    return np.array(vectors, dtype=np.float32)


def make_pdf(text: str = "") -> bytes:
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Helvetica", size=11)
    if text:
        pdf.multi_cell(0, 6, text)
    return bytes(pdf.output())


RESUME_TEXT = (
    "Ayesha Khan\nayesha@example.com\nLahore\nBS Software Engineering, University of the Punjab, 2023 to 2027\n"
    "Library Manager: Made a Python program to manage library books with SQL\nSkills: Python, C++, HTML, CSS, SQL, Git"
)
