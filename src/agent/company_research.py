
from typing import Optional

from pydantic import BaseModel
from agent.gemini_client import generate_ai_response
from agent.job_profile import JobProfile
import json


class CompanyResearch(BaseModel):
    company_name: str
    office_address: Optional[str] = None
    city: Optional[str] = None
    country: Optional[str] = None

    status: str
    evidence: Optional[str] = None
    source_url: Optional[str] = None


def research_company_location(
    job_text: str,
    job_profile: JobProfile
) -> CompanyResearch:
    """
    Identify an office location explicitly mentioned
    in the supplied job advertisement.

    Do not invent or assume an office address.
    """

    prompt = f"""
You are a company research assistant.

Your task is to identify the hiring company's office
location from the supplied job advertisement.

Company: {job_profile.company}

Important rules:
1. Use ONLY information explicitly stated in the text.
2. Do not use your general knowledge to guess an address.
3. A remote or worldwide job location is NOT an office address.
4. Do not treat the candidate's work location as the
   company's office location.
5. If no office address is explicitly provided,
   return null for office_address, city and country.
6. Set status to "found_in_job_advert" if an office
   address is explicitly stated.
7. Otherwise, set status to "not_found".
8. Include a short evidence excerpt when information
   is found.
9. Return valid JSON only.

Expected JSON:
{{
    "office_address": null,
    "city": null,
    "country": null,
    "status": "not_found",
    "evidence": null
}}

JOB ADVERTISEMENT:
{job_text[:20000]}
"""

    response = generate_ai_response(prompt)

    cleaned_response = response.strip()

    if cleaned_response.startswith("```"):
        cleaned_response = cleaned_response.split("\n", 1)[1]
        cleaned_response = cleaned_response.rsplit("```", 1)[0].strip()

    try:
        data = json.loads(cleaned_response)

        return CompanyResearch(
            company_name=job_profile.company or "Unknown",
            office_address=data.get("office_address"),
            city=data.get("city"),
            country=data.get("country"),
            status=data.get("status", "not_found"),
            evidence=data.get("evidence"),
            source_url=job_profile.source_url
        )

    except (json.JSONDecodeError, ValueError) as error:
        raise RuntimeError(
            f"Could not validate company research result: {error}"
        ) from error
