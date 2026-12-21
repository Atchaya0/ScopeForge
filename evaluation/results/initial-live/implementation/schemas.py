from typing import Literal
from pydantic import BaseModel, ConfigDict, Field, field_validator

Category = Literal["scope", "functionality", "design", "quality", "deadline", "budget",
                   "ownership", "acceptance", "audience", "technology", "payment",
                   "hosting", "platform", "data", "integration"]
ProjectType = Literal["E-commerce website", "Business website", "Web application",
                      "Mobile application", "Internal tool", "AI application", "API/backend",
                      "Software project"]
Polarity = Literal["positive", "negative"]


class Strict(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)


class AnalyseRequest(Strict):
    text: str = Field(min_length=1, max_length=6000)
    consent: Literal[True]

    @field_validator("text")
    @classmethod
    def valid_text(cls, text: str) -> str:
        if not text.strip() or any(0xD800 <= ord(c) <= 0xDFFF for c in text):
            raise ValueError("Enter a non-empty request with valid Unicode.")
        return text

    @field_validator("consent", mode="before")
    @classmethod
    def explicit_consent(cls, value: object) -> object:
        if value is not True:
            raise ValueError("Privacy consent is required.")
        return value


class Candidate(Strict):
    id: str = Field(min_length=1, max_length=40)
    category: Category
    claim: str = Field(min_length=1, max_length=280)
    quote: str = Field(min_length=1, max_length=900)
    start: int
    end: int
    polarity: Polarity
    condition: str = Field(max_length=280)
    proposed_status: Literal["confirmed", "unclear"]
    reason: str = Field(max_length=280)


class Extraction(Strict):
    project_type: ProjectType
    candidates: list[Candidate] = Field(max_length=35)


class Verdict(Strict):
    id: str
    support: Literal["explicit", "ambiguous", "unsupported"]
    polarity: Polarity
    conditional: bool
    category: Category
    conflict_ids: list[str]
    deliverable: bool


class Verification(Strict):
    verdicts: list[Verdict] = Field(max_length=35)


class Requirement(Strict):
    id: str
    title: str
    claim: str
    quote: str
    start: int
    end: int
    category: Category
    polarity: Polarity
    reason: str
    deliverable: bool
    decision_id: str
    impact: str
    question: str


class Decision(Strict):
    id: str
    label: str
    state: Literal["resolved", "unclear", "missing"]
    reason: str
    weight: int
    points: int
    critical: bool
    requirement_ids: list[str]


class Question(Strict):
    decision_id: str
    text: str
    priority: int
    level: str
    impacts: list[int]
    reason: str
    critical: bool


class Section(Strict):
    title: str
    text: str


class Analysis(Strict):
    project_type: ProjectType
    confirmed: list[Requirement]
    unclear: list[Requirement]
    missing: list[Decision]
    exclusions: list[Requirement]
    deliverables: list[Requirement]
    readiness: int
    breakdown: list[Decision]
    status: str
    critical_blockers: list[Decision]
    questions: list[Question]
    brief: list[Section]
    mode: Literal["ai", "manual"]
    warnings: list[str]
