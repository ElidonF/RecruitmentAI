
from pydantic import BaseModel, Field

from agent.job_profile import JobProfile
from agent.candidate_sourcing import Candidate


class CandidateReview(BaseModel):
    candidate: Candidate

    matched_required_skills: list[str] = Field(
        default_factory=list
    )

    matched_desirable_skills: list[str] = Field(
        default_factory=list
    )

    unverified_required_skills: list[str] = Field(
        default_factory=list
    )

    explanation: str


def normalize_text(value: str) -> str:
    return (
        value.lower()
        .replace("-", " ")
        .replace("_", " ")
        .replace(".", "")
        .replace(",", "")
        .strip()
    )


SKILL_ALIASES = {
    "react": ["react", "reactjs", "react js", "react.js"],
    "typescript": ["typescript", "type script"],
    "javascript": ["javascript", "java script", "js"],
    "svelte": ["svelte"],
    "flutter": ["flutter"],
    "linux": ["linux", "ubuntu", "debian"],
    "web technologies": [
        "web technologies",
        "web development",
        "web application development",
        "web applications",
        "frontend development",
        "front end development"
    ],
    "docker": ["docker", "containerization"],
    "kubernetes": ["kubernetes", "k8s"],
    "rest api design, development and governance": [
        "rest api",
        "rest apis",
        "restful api",
        "restful apis"
    ]
}


def skill_is_present(
    required_skill: str,
    candidate_skills: list[str]
) -> bool:

    required = normalize_text(required_skill)

    aliases = SKILL_ALIASES.get(
        required,
        [required]
    )

    normalized_candidate_skills = [
        normalize_text(skill)
        for skill in candidate_skills
    ]

    for candidate_skill in normalized_candidate_skills:

        for alias in aliases:

            if normalize_text(alias) == candidate_skill:
                return True

    return False


def review_candidate(
    candidate: Candidate,
    job_profile: JobProfile
) -> CandidateReview:

    """
    Identify relevant skills without assigning
    numerical scores or rejecting candidates.
    """

    matched_required = []

    unverified_required = []

    for skill in job_profile.must_have_skills:

        if skill_is_present(skill, candidate.skills):
            matched_required.append(skill)
        else:
            unverified_required.append(skill)

    matched_desirable = []

    for skill in job_profile.desirable_skills:

        if skill_is_present(skill, candidate.skills):
            matched_desirable.append(skill)

    explanation_parts = []

    if matched_required:

        explanation_parts.append(
            "Required skills identified: "
            + ", ".join(matched_required)
        )

    if matched_desirable:

        explanation_parts.append(
            "Additional desirable skills identified: "
            + ", ".join(matched_desirable)
        )

    if unverified_required:

        explanation_parts.append(
            "The following required skills could not "
            "be verified from the available profile data: "
            + ", ".join(unverified_required)
        )

    if not candidate.skills:

        explanation_parts.append(
            "The available profile information does not "
            "contain enough skill details for evaluation."
        )

    explanation = ". ".join(explanation_parts)

    return CandidateReview(
        candidate=candidate,
        matched_required_skills=matched_required,
        matched_desirable_skills=matched_desirable,
        unverified_required_skills=unverified_required,
        explanation=explanation
    )


def review_candidates(
    candidates: list[Candidate],
    job_profile: JobProfile
) -> list[CandidateReview]:

    """
    Review all sourced candidates.

    Candidates are not scored, ranked or eliminated.
    Their original search order is preserved.
    """

    results = []

    for candidate in candidates:

        review = review_candidate(
            candidate,
            job_profile
        )

        results.append(review)

    return results
