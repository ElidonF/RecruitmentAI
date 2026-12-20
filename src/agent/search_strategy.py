
import json

from agent.gemini_client import generate_ai_response
from agent.job_profile import JobProfile


# --------------------------------------------------
# 1. CITIES FOR CANDIDATE SEARCH
# --------------------------------------------------

COUNTRY_CITIES = {
    "Germany": [
        "Berlin",
        "Munich",
        "Hamburg",
        "Frankfurt",
        "Stuttgart",
        "Cologne",
        "Dusseldorf",
        "Leipzig",
        "Dortmund",
        "Nuremberg",
        "Hanover",
        "Bremen"
    ],

    "Switzerland": [
        "Zurich",
        "Geneva",
        "Basel",
        "Bern",
        "Lausanne",
        "Lucerne",
        "Winterthur",
        "Zug",
        "Lugano",
        "St Gallen"
    ]
}


# --------------------------------------------------
# 2. GENERATE ALTERNATIVE JOB TITLES
# --------------------------------------------------

def generate_alternative_titles(
    job_profile: JobProfile
) -> list[str]:

    prompt = f"""
You are an expert technical recruitment researcher.

Generate alternative job titles that could describe
the same type of candidate as this vacancy.

Original title:
{job_profile.job_title}

Required skills:
{job_profile.must_have_skills}

Responsibilities:
{job_profile.responsibilities[:5]}

Rules:
1. Generate 8 relevant alternative job titles.
2. Include common industry variations.
3. Include equivalent frontend, backend or full-stack
   titles only when relevant.
4. Do not include unrelated seniority levels.
5. Do not simply repeat the original title.
6. Return valid JSON only.

Expected structure:

{{
    "alternative_titles": [
        "Frontend Engineer",
        "Frontend Developer"
    ]
}}
"""

    try:
        response = generate_ai_response(prompt)

        cleaned = response.strip()

        if cleaned.startswith("```"):
            cleaned = cleaned.split("\n", 1)[1]
            cleaned = cleaned.rsplit("```", 1)[0].strip()

        data = json.loads(cleaned)

        titles = data.get("alternative_titles", [])

        # Remove duplicates and empty values
        unique_titles = []
        seen = set()

        for title in titles:
            if not isinstance(title, str):
                continue

            title = title.strip()

            if not title:
                continue

            normalized = title.lower()

            if normalized not in seen:
                seen.add(normalized)
                unique_titles.append(title)

        return unique_titles[:8]

    except Exception as error:
        print(
            "Could not generate alternative titles. "
            f"Using fallback titles: {error}"
        )

        return fallback_titles(job_profile.job_title)


# --------------------------------------------------
# 3. FALLBACK TITLES
# --------------------------------------------------

def fallback_titles(job_title: str) -> list[str]:

    title = job_title.lower()

    if "web engineer" in title:
        return [
            "Web Developer",
            "Frontend Engineer",
            "Frontend Developer",
            "Full Stack Developer",
            "Software Engineer",
            "JavaScript Developer"
        ]

    if "frontend" in title:
        return [
            "Frontend Developer",
            "Frontend Engineer",
            "Web Developer",
            "React Developer",
            "JavaScript Developer"
        ]

    if "full stack" in title or "fullstack" in title:
        return [
            "Full Stack Developer",
            "Full Stack Engineer",
            "Software Engineer",
            "Web Developer"
        ]

    return [
        "Software Engineer",
        "Software Developer",
        "Web Developer"
    ]


# --------------------------------------------------
# 4. GET SEARCH CITIES
# --------------------------------------------------

def get_search_cities(country: str) -> list[str]:

    return COUNTRY_CITIES.get(country, [])


# --------------------------------------------------
# 5. BUILD SEARCH QUERIES
# --------------------------------------------------

def build_search_queries(
    job_profile: JobProfile,
    country: str,
    alternative_titles: list[str]
) -> list[str]:

    original_title = job_profile.job_title

    skills = job_profile.must_have_skills[:4]

    cities = get_search_cities(country)

    queries = []

    # Query 1: Original job title
    queries.append(
        f'site:linkedin.com/in/ "{original_title}" "{country}"'
    )

    # Query 2: Alternative titles
    title_terms = " OR ".join(
        f'"{title}"'
        for title in alternative_titles[:5]
    )

    queries.append(
        f"site:linkedin.com/in/ ({title_terms}) "
        f'"{country}"'
    )

    # Query 3: Required skills
    if skills:
        skills_text = " ".join(skills)

        queries.append(
            f'site:linkedin.com/in/ '
            f'"{skills_text}" "{country}"'
        )

    # Query 4: Cities and skills
    city_terms = " OR ".join(
        f'"{city}"'
        for city in cities[:8]
    )

    if skills and city_terms:
        queries.append(
            f"site:linkedin.com/in/ "
            f"({city_terms}) "
            f'"{skills[0]}"'
        )

    return queries
