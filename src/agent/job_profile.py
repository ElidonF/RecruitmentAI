
from pydantic import BaseModel, Field
from typing import Optional


class JobProfile(BaseModel):
    job_title: str
    company: Optional[str] = None
    location: Optional[str] = None
    seniority: Optional[str] = None

    must_have_skills: list[str] = Field(default_factory=list)
    desirable_skills: list[str] = Field(default_factory=list)

    responsibilities: list[str] = Field(default_factory=list)
    languages: list[str] = Field(default_factory=list)

    source_url: str

