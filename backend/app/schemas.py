from datetime import date
from typing import Literal

from pydantic import BaseModel, EmailStr, Field, field_validator

Status = Literal["Applied", "Pending", "Interview", "Rejected", "Selected"]
Tone = Literal["formal", "friendly"]
Length = Literal["short", "medium", "long"]


class PersonalDetails(BaseModel):
    name: str = ""
    email: str = ""
    phone: str = ""
    location: str = ""
    links: list[str] = Field(default_factory=list)


class Education(BaseModel):
    degree: str = ""
    institution: str = ""
    startDate: str = ""
    endDate: str = ""
    grade: str = ""


class Experience(BaseModel):
    title: str = ""
    company: str = ""
    startDate: str = ""
    endDate: str = ""
    bullets: list[str] = Field(default_factory=list)


class Project(BaseModel):
    name: str = ""
    technologies: list[str] = Field(default_factory=list)
    bullets: list[str] = Field(default_factory=list)


class Certification(BaseModel):
    name: str = ""
    issuer: str = ""
    year: str = ""


class ParsedResume(BaseModel):
    personal: PersonalDetails
    summary: str = Field(default="", description="Two or three sentence summary of the candidate")
    education: list[Education]
    experience: list[Experience]
    projects: list[Project]
    certifications: list[Certification] = Field(default_factory=list)
    skills: list[str]


class ParsedJob(BaseModel):
    title: str = ""
    company: str = ""
    requiredSkills: list[str]
    preferredSkills: list[str]
    experienceLevel: str = ""
    educationRequirement: str = ""
    responsibilities: list[str]


class LearnFirst(BaseModel):
    skill: str
    reason: str
    firstStep: str


class Highlight(BaseModel):
    item: str
    reason: str


class BulletRewrite(BaseModel):
    original: str
    rewritten: str
    reason: str


class ResumeSuggestions(BaseModel):
    learnFirst: list[LearnFirst]
    highlights: list[Highlight]
    rewrites: list[BulletRewrite]


class SignupRequest(BaseModel):
    name: str = Field(min_length=2, max_length=80)
    email: EmailStr
    password: str = Field(min_length=8, max_length=72)

    @field_validator("password")
    @classmethod
    def password_fits_bcrypt(cls, value: str) -> str:
        if len(value.encode()) > 72:
            raise ValueError("Password is too long")
        return value


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=72)


class ResumeUpdate(BaseModel):
    label: str | None = Field(default=None, min_length=1, max_length=80)
    parsed: ParsedResume | None = None


class JobCreate(BaseModel):
    title: str = Field(default="", max_length=160)
    company: str = Field(default="", max_length=160)
    link: str = Field(default="", max_length=800)
    description: str = Field(min_length=80, max_length=20000)

    @field_validator("link")
    @classmethod
    def link_is_web_address(cls, value: str) -> str:
        return check_link(value)


class MatchCreate(BaseModel):
    jobId: str | None = None
    job: JobCreate | None = None
    resumeId: str | None = None
    coverLetter: bool = False
    tone: Tone = "formal"
    length: Length = "medium"


class CoverLetterCreate(BaseModel):
    tone: Tone = "formal"
    length: Length = "medium"


class CoverLetterUpdate(BaseModel):
    content: str = Field(min_length=1, max_length=8000)


class ApplicationBase(BaseModel):
    company: str = Field(default="", max_length=160)
    title: str = Field(min_length=1, max_length=160)
    link: str = Field(default="", max_length=800)
    deadline: date | None = None
    appliedDate: date | None = None
    notes: str = Field(default="", max_length=4000)
    status: Status = "Pending"

    @field_validator("link")
    @classmethod
    def link_is_web_address(cls, value: str) -> str:
        return check_link(value)


class ApplicationCreate(ApplicationBase):
    reportId: str | None = None


class ApplicationUpdate(ApplicationBase):
    title: str | None = Field(default=None, min_length=1, max_length=160)
    status: Status | None = None


def check_link(value: str) -> str:
    value = value.strip()
    if value and not value.lower().startswith(("http://", "https://")):
        raise ValueError("Link must start with http:// or https://")
    return value
