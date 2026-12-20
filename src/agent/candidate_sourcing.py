
import os
import json
import time
import requests

from pathlib import Path
from typing import Optional
from urllib.parse import urlparse

from dotenv import load_dotenv
from pydantic import BaseModel, Field

from agent.gemini_client import generate_ai_response
from agent.job_profile import JobProfile


PROJECT_ROOT = Path(__file__).resolve().parents[2]
load_dotenv(PROJECT_ROOT / ".env")

TAVILY_API_KEY = os.getenv("TAVILY_API_KEY")
TAVILY_URL = "https://api.tavily.com/search"

NOMINATIM_URL = "https://nominatim.openstreetmap.org/search"
OSRM_URL = "https://router.project-osrm.org/route/v1/driving"

GEOCODE_CACHE = {}


# ============================================================
# CANDIDATE MODEL
# ============================================================

class Candidate(BaseModel):
    name: Optional[str] = None
    surname: Optional[str] = None
    linkedin_url: str
    job_title: Optional[str] = None
    company: Optional[str] = None
    work_email: Optional[str] = None
    country: Optional[str] = None
    city: Optional[str] = None
    skills: list[str] = Field(default_factory=list)
    languages: list[str] = Field(default_factory=list)
    location_evidence: Optional[str] = None
    profile_evidence: Optional[str] = None
    location_verified: bool = False


# ============================================================
# LINKEDIN URL VALIDATION
# ============================================================

def is_linkedin_profile(url: str) -> bool:
    try:
        parsed = urlparse(url)
        domain = parsed.netloc.lower().replace("www.", "")
        return domain == "linkedin.com" and parsed.path.startswith("/in/")
    except Exception:
        return False


def normalize_linkedin_url(url: str) -> str:
    parsed = urlparse(url)
    path = parsed.path.rstrip("/")
    return f"https://www.linkedin.com{path}"


# ============================================================
# TAVILY SEARCH
# ============================================================

def search_linkedin_query(
    query: str,
    max_results: int = 10
) -> list[dict]:

    if not TAVILY_API_KEY:
        raise ValueError(
            "TAVILY_API_KEY was not found. Check your .env file."
        )

    payload = {
        "api_key": TAVILY_API_KEY,
        "query": query,
        "search_depth": "basic",
        "max_results": max_results,
        "include_domains": ["linkedin.com"]
    }

    try:
        response = requests.post(
            TAVILY_URL,
            json=payload,
            timeout=30
        )
        response.raise_for_status()
        return response.json().get("results", [])

    except requests.exceptions.RequestException as error:
        print(f"Tavily search error: {error}")
        return []


def filter_profile_results(search_results: list[dict]) -> list[dict]:
    profiles = {}

    for result in search_results:
        url = result.get("url", "")

        if not is_linkedin_profile(url):
            continue

        normalized_url = normalize_linkedin_url(url)
        content = result.get("content", "")

        if normalized_url not in profiles:
            profiles[normalized_url] = {
                "url": normalized_url,
                "title": result.get("title", ""),
                "content": content
            }
        elif content and content not in profiles[normalized_url]["content"]:
            profiles[normalized_url]["content"] += "\n" + content

    return list(profiles.values())


# ============================================================
# SEARCH QUERY GENERATION
# ============================================================

def build_search_queries(
    job_profile: JobProfile,
    region: str,
    titles: list[str],
    city: Optional[str] = None
) -> list[str]:

    title_list = list(dict.fromkeys(
        title.strip() for title in titles if title and title.strip()
    ))

    title_terms = " OR ".join(
        f'"{title}"' for title in title_list[:8]
    )

    skills = job_profile.must_have_skills[:5]
    skill_terms = " OR ".join(
        f'"{skill}"' for skill in skills
    )

    location = f'"{city}" "{region}"' if city else f'"{region}"'

    queries = [
        (
            f'site:linkedin.com/in/ '
            f'({title_terms}) {location}'
        )
    ]

    if skill_terms:
        queries.append(
            f'site:linkedin.com/in/ '
            f'({skill_terms}) {location}'
        )

    return queries


# ============================================================
# GEMINI CANDIDATE EXTRACTION
# ============================================================

def extract_candidates_with_ai(
    profile_results: list[dict],
    target_region: str
) -> list[Candidate]:

    if not profile_results:
        return []

    prompt = f"""
You are an expert recruitment research assistant.

Extract candidate information from the public LinkedIn
search results provided below.

Target search region: {target_region}

For each individual LinkedIn profile, extract:
- name
- surname
- linkedin_url
- job_title
- company
- work_email
- country
- city
- skills
- languages
- location_evidence
- profile_evidence
- location_verified

Rules:
1. Use only information explicitly supported by the results.
2. Never invent names, companies, job titles, emails or skills.
3. Never guess work email addresses.
4. Do not assume a candidate lives in the target region.
5. If city or country is not available, return null.
6. Set location_verified true only when location is supported.
7. Use empty arrays when skills or languages are unavailable.
8. Only include individual LinkedIn profiles.
9. Return valid JSON only.

Expected format:
{{
  "candidates": [
    {{
      "name": null,
      "surname": null,
      "linkedin_url": "",
      "job_title": null,
      "company": null,
      "work_email": null,
      "country": null,
      "city": null,
      "skills": [],
      "languages": [],
      "location_evidence": null,
      "profile_evidence": null,
      "location_verified": false
    }}
  ]
}}

PUBLIC SEARCH RESULTS:
{json.dumps(profile_results, ensure_ascii=False, indent=2)}
"""

    ai_response = generate_ai_response(prompt)
    cleaned = ai_response.strip()

    if cleaned.startswith("```"):
        cleaned = cleaned.split("\n", 1)[1]
        cleaned = cleaned.rsplit("```", 1)[0].strip()

    try:
        data = json.loads(cleaned)
        extracted = data.get("candidates", [])

        valid_urls = {
            normalize_linkedin_url(profile["url"])
            for profile in profile_results
        }

        candidates = []

        for item in extracted:
            url = item.get("linkedin_url", "")

            if not url or not is_linkedin_profile(url):
                continue

            normalized = normalize_linkedin_url(url)

            if normalized not in valid_urls:
                continue

            item["linkedin_url"] = normalized
            candidates.append(Candidate.model_validate(item))

        return candidates

    except (json.JSONDecodeError, ValueError) as error:
        raise RuntimeError(
            f"Could not extract candidate information: {error}\n"
            f"Gemini response: {ai_response}"
        ) from error


# ============================================================
# GEOCODING AND 40-MINUTE ROUTE ESTIMATION
# ============================================================

def geocode_place(place: str) -> Optional[tuple[float, float]]:
    if not place:
        return None

    key = place.strip().lower()

    if key in GEOCODE_CACHE:
        return GEOCODE_CACHE[key]

    try:
        response = requests.get(
            NOMINATIM_URL,
            params={
                "q": place,
                "format": "json",
                "limit": 1
            },
            headers={
                "User-Agent": "RecruitmentAI-Research/1.0"
            },
            timeout=20
        )
        response.raise_for_status()

        results = response.json()

        if not results:
            GEOCODE_CACHE[key] = None
            return None

        coordinates = (
            float(results[0]["lat"]),
            float(results[0]["lon"])
        )

        GEOCODE_CACHE[key] = coordinates
        time.sleep(1.1)
        return coordinates

    except (requests.exceptions.RequestException, ValueError, KeyError) as error:
        print(f"Geocoding error for {place}: {error}")
        GEOCODE_CACHE[key] = None
        return None


def is_within_40_minutes(
    office_address: str,
    candidate_city: str,
    candidate_country: Optional[str]
) -> bool:

    candidate_place = (
        f"{candidate_city}, {candidate_country}"
        if candidate_country
        else candidate_city
    )

    office_coordinates = geocode_place(office_address)
    candidate_coordinates = geocode_place(candidate_place)

    if not office_coordinates or not candidate_coordinates:
        return False

    office_lat, office_lon = office_coordinates
    candidate_lat, candidate_lon = candidate_coordinates

    try:
        route_url = (
            f"{OSRM_URL}/"
            f"{candidate_lon},{candidate_lat};"
            f"{office_lon},{office_lat}"
        )

        response = requests.get(
            route_url,
            params={"overview": "false"},
            timeout=25
        )
        response.raise_for_status()

        routes = response.json().get("routes", [])

        if not routes:
            return False

        duration_minutes = routes[0]["duration"] / 60

        print(
            f"Route from {candidate_place} to office: "
            f"{duration_minutes:.1f} minutes"
        )

        return duration_minutes <= 40

    except (requests.exceptions.RequestException, KeyError, ValueError) as error:
        print(f"Route calculation error: {error}")
        return False


# ============================================================
# SEARCH IN A REGION
# ============================================================

def find_candidates_in_region(
    job_profile: JobProfile,
    region: str,
    titles: list[str],
    max_results: int = 10,
    city: Optional[str] = None,
    office_address: Optional[str] = None,
    require_40_minutes: bool = False
) -> list[Candidate]:

    queries = build_search_queries(
        job_profile,
        region,
        titles,
        city
    )

    all_results = []

    for index, query in enumerate(queries, start=1):
        print(f"\n[{region}] Search {index}/{len(queries)}")
        print("Query:", query)

        results = search_linkedin_query(
            query,
            max_results=max_results
        )

        print("Raw results:", len(results))
        all_results.extend(results)

    unique_profiles = filter_profile_results(all_results)

    print(
        f"[{region}] Unique LinkedIn profiles:",
        len(unique_profiles)
    )

    candidates = extract_candidates_with_ai(
        unique_profiles,
        target_region=region
    )

    if require_40_minutes and office_address:
        nearby_candidates = []

        for candidate in candidates:
            if not candidate.city:
                continue

            if is_within_40_minutes(
                office_address,
                candidate.city,
                candidate.country or region
            ):
                nearby_candidates.append(candidate)

        candidates = nearby_candidates

    print(f"[{region}] Candidates extracted:", len(candidates))
    return candidates


# ============================================================
# INITIAL SEARCH: ORIGINAL JOB TITLE
# ============================================================

def find_initial_candidates(
    job_profile: JobProfile,
    company_location=None,
    max_results_per_region: int = 10
) -> list[Candidate]:

    all_candidates = []

    original_titles = [job_profile.job_title]

    office_address = None
    office_city = None
    office_country = None

    if company_location:
        if company_location.status == "found_in_job_advert":
            office_address = company_location.office_address
            office_city = company_location.city
            office_country = company_location.country

    # Local search is performed only when an office address exists.
    if office_address:
        print("\n" + "=" * 60)
        print("INITIAL LOCAL SEARCH: WITHIN 40 MINUTES")
        print("=" * 60)

        local_region = office_country or "Office region"

        local_candidates = find_candidates_in_region(
            job_profile=job_profile,
            region=local_region,
            titles=original_titles,
            max_results=max_results_per_region,
            city=office_city,
            office_address=office_address,
            require_40_minutes=True
        )

        all_candidates.extend(local_candidates)

    else:
        print("\nNo office address found in the job advertisement.")
        print("Skipping local search.")

    # Search Germany and Switzerland after the local search,
    # or immediately if no office address exists.
    for country in ["Germany", "Switzerland"]:
        country_candidates = find_candidates_in_region(
            job_profile=job_profile,
            region=country,
            titles=original_titles,
            max_results=max_results_per_region
        )

        all_candidates.extend(country_candidates)

    return merge_candidates(all_candidates)


# ============================================================
# EXPANDED SEARCH: ALTERNATIVE JOB TITLES
# ============================================================

def find_expanded_candidates(
    job_profile: JobProfile,
    alternative_titles: list[str],
    company_location=None,
    max_results_per_region: int = 10
) -> list[Candidate]:

    all_candidates = []

    titles = alternative_titles or []

    if not titles:
        return []

    office_address = None
    office_city = None
    office_country = None

    if company_location:
        if company_location.status == "found_in_job_advert":
            office_address = company_location.office_address
            office_city = company_location.city
            office_country = company_location.country

    # Expanded local search, only when an office address exists.
    if office_address:
        local_candidates = find_candidates_in_region(
            job_profile=job_profile,
            region=office_country or "Office region",
            titles=titles,
            max_results=max_results_per_region,
            city=office_city,
            office_address=office_address,
            require_40_minutes=True
        )

        all_candidates.extend(local_candidates)

    # Expanded search in Germany and Switzerland.
    for country in ["Germany", "Switzerland"]:
        country_candidates = find_candidates_in_region(
            job_profile=job_profile,
            region=country,
            titles=titles,
            max_results=max_results_per_region
        )

        all_candidates.extend(country_candidates)

    return merge_candidates(all_candidates)


# ============================================================
# MERGE AND DEDUPLICATE CANDIDATES
# ============================================================

def merge_candidates(candidates: list[Candidate]) -> list[Candidate]:
    unique = {}

    for candidate in candidates:
        url = normalize_linkedin_url(candidate.linkedin_url)

        if url not in unique:
            unique[url] = candidate
        else:
            existing = unique[url]

            # Preserve useful information from either search.
            for field in [
                "name", "surname", "job_title", "company",
                "work_email", "country", "city",
                "location_evidence", "profile_evidence"
            ]:
                if not getattr(existing, field) and getattr(candidate, field):
                    setattr(existing, field, getattr(candidate, field))

            existing.skills = list(dict.fromkeys(
                existing.skills + candidate.skills
            ))

            existing.languages = list(dict.fromkeys(
                existing.languages + candidate.languages
            ))

            existing.location_verified = (
                existing.location_verified or candidate.location_verified
            )

    result = list(unique.values())

    print("\n" + "=" * 60)
    print("MERGED CANDIDATE RESULTS")
    print("=" * 60)
    print("Total unique candidates:", len(result))
    print(
        "Verified locations:",
        sum(1 for candidate in result if candidate.location_verified)
    )

    return result


# ============================================================
# COMPATIBILITY FUNCTION
# ============================================================

def find_candidates(
    job_profile: JobProfile,
    alternative_titles: Optional[list[str]] = None,
    countries: Optional[list[str]] = None,
    max_results_per_country: int = 10,
    company_location=None
) -> list[Candidate]:

    initial = find_initial_candidates(
        job_profile,
        company_location=company_location,
        max_results_per_region=max_results_per_country
    )

    if alternative_titles is None:
        from agent.search_strategy import generate_alternative_titles
        alternative_titles = generate_alternative_titles(job_profile)

    expanded = find_expanded_candidates(
        job_profile,
        alternative_titles,
        company_location=company_location,
        max_results_per_region=max_results_per_country
    )

    return merge_candidates(initial + expanded)



