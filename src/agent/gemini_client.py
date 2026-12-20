
import os
import json
import time

from pathlib import Path
from dotenv import load_dotenv
from google import genai

from agent.job_profile import JobProfile


# --------------------------------------------------
# 1. LOAD ENVIRONMENT VARIABLES
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[2]

load_dotenv(PROJECT_ROOT / ".env")

API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    raise ValueError(
        "GEMINI_API_KEY was not found. "
        "Check your .env file."
    )


# --------------------------------------------------
# 2. INITIALIZE GEMINI CLIENT
# --------------------------------------------------

client = genai.Client(api_key=API_KEY)

MODEL_NAME = "gemini-3.8-flash"


# --------------------------------------------------
# 3. GENERATE AI RESPONSE WITH AUTOMATIC RETRIES
# --------------------------------------------------

def generate_ai_response(prompt: str) -> str:
    """
    Send a prompt to Gemini and return its response.

    Automatically retries temporary API errors,
    such as 503 (high demand) and 429 (rate limit).
    """

    max_attempts = 3

    for attempt in range(max_attempts):

        try:
            response = client.models.generate_content(
                model=MODEL_NAME,
                contents=prompt
            )

            if not response.text:
                raise RuntimeError(
                    "Gemini returned an empty response."
                )

            return response.text

        except Exception as error:

            error_message = str(error)

            temporary_error = (
                "503" in error_message
                or "UNAVAILABLE" in error_message
                or "429" in error_message
                or "RESOURCE_EXHAUSTED" in error_message
            )

            if not temporary_error:
                raise

            if attempt == max_attempts - 1:
                raise RuntimeError(
                    "Gemini API is temporarily unavailable "
                    "or its request limit was reached. "
                    "Please try again later."
                ) from error

            wait_seconds = 2 ** (attempt + 1)

            print(
                f"Gemini temporarily unavailable. "
                f"Retrying in {wait_seconds} seconds..."
            )

            time.sleep(wait_seconds)

    raise RuntimeError("Gemini request failed.")


# --------------------------------------------------
# 4. ANALYZE JOB ADVERTISEMENT
# --------------------------------------------------

def analyze_job_advert(
    job_text: str,
    source_url: str
) -> JobProfile:
    """
    Analyze a job advertisement and return
    a structured JobProfile.
    """

    prompt = f"""
You are an expert AI recruitment analyst.

Analyze the following job advertisement.

Extract these fields:

- job_title
- company
- location
- seniority
- must_have_skills
- desirable_skills
- responsibilities
- languages

Rules:

1. Use only information supported by the advertisement.
2. Do not invent missing information.
3. Use null for unknown company, location or seniority.
4. Use empty arrays for missing lists.
5. Separate essential skills from desirable skills.
6. Return valid JSON only, without Markdown formatting.
7. Keep each list concise and relevant.
8. Do not assume seniority if it is not explicitly stated.

Expected JSON structure:

{{
    "job_title": "Job title",
    "company": "Company name or null",
    "location": "Location or null",
    "seniority": "Seniority or null",
    "must_have_skills": [],
    "desirable_skills": [],
    "responsibilities": [],
    "languages": []
}}

JOB ADVERTISEMENT:

{job_text[:25000]}
"""

    ai_response = generate_ai_response(prompt)

    cleaned_response = ai_response.strip()

    # Remove possible Markdown code fences
    if cleaned_response.startswith("```"):

        cleaned_response = cleaned_response.split(
            "\n", 1
        )[1]

        cleaned_response = cleaned_response.rsplit(
            "```", 1
        )[0].strip()

    try:

        extracted_data = json.loads(cleaned_response)

        # Add original source URL
        extracted_data["source_url"] = source_url

        # Validate extracted information
        job_profile = JobProfile.model_validate(
            extracted_data
        )

        return job_profile

    except (json.JSONDecodeError, ValueError) as error:

        raise RuntimeError(
            "Could not convert Gemini response "
            f"into JobProfile: {error}\n"
            f"Gemini response: {ai_response}"
        ) from error
