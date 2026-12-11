import operator
from typing import Annotated, TypedDict


class ResumateState(TypedDict, total=False):
    pdfBytes: bytes
    resumeText: str
    parsedResume: dict
    jobText: str
    parsedJob: dict
    normalizedSkills: dict
    matchResult: dict
    gaps: list[dict]
    suggestions: dict
    removedSuggestions: list[str]
    coverLetterRequested: bool
    tone: str
    length: str
    coverLetter: str
    coverLetterWarnings: list[str]
    trace: Annotated[list[dict], operator.add]
