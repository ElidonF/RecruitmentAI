
import json

from pydantic import BaseModel

from agent.gemini_client import generate_ai_response
from agent.job_profile import JobProfile


class LinkedInContent(BaseModel):
    linkedin_post: str
    banner_image_prompt: str


def generate_linkedin_content(
    job_profile: JobProfile
) -> LinkedInContent:
    """
    Generate a LinkedIn recruitment post and
    a banner image prompt based on a job profile.
    """

    prompt = f"""
You are a professional recruitment marketing specialist.

Create two pieces of content based on the job advertisement.

JOB INFORMATION:

Title: {job_profile.job_title}
Company: {job_profile.company or "Not specified"}
Location: {job_profile.location or "Not specified"}
Seniority: {job_profile.seniority or "Not specified"}

Required skills:
{json.dumps(job_profile.must_have_skills, ensure_ascii=False)}

Desirable skills:
{json.dumps(job_profile.desirable_skills, ensure_ascii=False)}

Responsibilities:
{json.dumps(job_profile.responsibilities, ensure_ascii=False)}

TASK 1: LINKEDIN POST

Write an engaging and professional LinkedIn recruitment post.

Rules:
1. Never mention the hiring company's name.
2. Do not reveal the client's identity.
3. Include the job title and location when available.
4. Highlight the most relevant skills.
5. Use a natural, professional and engaging tone.
6. Include a clear call to action.
7. Do not invent salary, benefits or job conditions.
8. Use a few relevant hashtags.

TASK 2: BANNER IMAGE PROMPT

Create a detailed prompt for a professional LinkedIn
recruitment banner.

Rules:
1. The banner must visually relate to the job title.
2. Use a modern and professional design.
3. Include suitable colors and visual elements.
4. Do not include any company logo or company name.
5. Suggest a layout suitable for a LinkedIn recruitment post.

Return valid JSON only, using this structure:

{{
    "linkedin_post": "The complete LinkedIn post",
    "banner_image_prompt": "The complete banner image prompt"
}}
"""

    response = generate_ai_response(prompt)

    cleaned_response = response.strip()

    if cleaned_response.startswith("```"):
        cleaned_response = cleaned_response.split("\n", 1)[1]
        cleaned_response = cleaned_response.rsplit("```", 1)[0].strip()

    try:
        data = json.loads(cleaned_response)

        content = LinkedInContent.model_validate(data)

        return content

    except (json.JSONDecodeError, ValueError) as error:
        raise RuntimeError(
            f"Could not generate LinkedIn content: {error}\n"
            f"Gemini response: {response}"
        ) from error
