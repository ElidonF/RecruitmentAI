
import os
import json
import requests

from pathlib import Path
from typing import Optional

from dotenv import load_dotenv
from pydantic import BaseModel, Field

from agent.gemini_client import generate_ai_response


# ============================================================
# CONFIGURATION
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parents[2]

load_dotenv(PROJECT_ROOT / ".env")

TAVILY_API_KEY = os.getenv("TAVILY_API_KEY")

TAVILY_URL = "https://api.tavily.com/search"


# ============================================================
# DATA MODELS
# ============================================================

class EmployeeProfile(BaseModel):

    name: Optional[str] = None

    linkedin_url: str

    current_company: str

    current_job_title: Optional[str] = None

    previous_companies: list[str] = Field(
        default_factory=list
    )

    previous_job_titles: list[str] = Field(
        default_factory=list
    )

    evidence: Optional[str] = None


class PreviousCompany(BaseModel):

    company_name: str

    employee_count: int = 0

    employee_profiles: list[str] = Field(
        default_factory=list
    )


class CompanyTalentMapping(BaseModel):

    hiring_company: str

    employees_analyzed: int = 0

    previous_companies: list[PreviousCompany] = Field(
        default_factory=list
    )

    source_profiles: list[EmployeeProfile] = Field(
        default_factory=list
    )


# ============================================================
# LINKEDIN PROFILE VALIDATION
# ============================================================

def is_linkedin_profile(url: str) -> bool:

    from urllib.parse import urlparse

    try:

        parsed = urlparse(url)

        domain = parsed.netloc.lower().replace(
            "www.", ""
        )

        return (
            domain == "linkedin.com"
            and parsed.path.startswith("/in/")
        )

    except Exception:

        return False


def normalize_linkedin_url(url: str) -> str:

    from urllib.parse import urlparse

    parsed = urlparse(url)

    return (
        "https://www.linkedin.com"
        + parsed.path.rstrip("/")
    )


# ============================================================
# SEARCH LINKEDIN EMPLOYEES
# ============================================================

def search_company_employees(
    company_name: str,
    max_results: int = 10
) -> list[dict]:

    """
    Search publicly indexed LinkedIn profiles
    associated with the hiring company.
    """

    if not TAVILY_API_KEY:

        raise ValueError(
            "TAVILY_API_KEY was not found. "
            "Check your .env file."
        )

    queries = [

        f'site:linkedin.com/in/ "{company_name}" '
        f'"Experience"',

        f'site:linkedin.com/in/ "{company_name}" '
        f'"worked at"',

        f'site:linkedin.com/in/ "{company_name}" '
        f'"current"'
    ]

    all_results = []

    for index, query in enumerate(queries, start=1):

        print(
            f"\nEmployee search {index}/{len(queries)}"
        )

        print("Query:", query)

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

            data = response.json()

            results = data.get("results", [])

            print("Raw results:", len(results))

            all_results.extend(results)

        except requests.exceptions.RequestException as error:

            print(
                f"Search {index} failed: {error}"
            )

    return all_results


# ============================================================
# FILTER AND DEDUPLICATE PROFILES
# ============================================================

def filter_employee_profiles(
    search_results: list[dict]
) -> list[dict]:

    """
    Keep individual LinkedIn profiles and remove duplicates.
    """

    profiles = {}

    for result in search_results:

        url = result.get("url", "")

        if not is_linkedin_profile(url):
            continue

        normalized_url = normalize_linkedin_url(
            url
        )

        title = result.get("title", "")

        content = result.get("content", "")

        if normalized_url not in profiles:

            profiles[normalized_url] = {
                "url": normalized_url,
                "title": title,
                "content": content
            }

        else:

            existing_content = profiles[
                normalized_url
            ]["content"]

            if content and content not in existing_content:

                profiles[normalized_url]["content"] += (
                    "\n" + content
                )

    return list(profiles.values())


# ============================================================
# EXTRACT EMPLOYEE HISTORY USING GEMINI
# ============================================================

def extract_employee_history(
    profiles: list[dict],
    company_name: str
) -> list[EmployeeProfile]:

    """
    Extract current employee information and
    previous employers from public search snippets.
    """

    if not profiles:
        return []

    prompt = f"""
You are an expert recruitment research assistant.

Analyze the supplied public LinkedIn search results.

Hiring company: {company_name}

Identify profiles that provide evidence that the person
currently works at {company_name}.

For each qualifying person, extract:

- name
- linkedin_url
- current_company
- current_job_title
- previous_companies
- previous_job_titles
- evidence

IMPORTANT RULES:

1. Only include people whose current employment at
   {company_name} is explicitly supported by the
   supplied search information.

2. Do not include people who only worked at
   {company_name} in the past.

3. Do not assume a person currently works there
   based only on a search query.

4. Previous companies must be explicitly identified
   as former employers in the supplied information.

5. Never include the hiring company itself
   in previous_companies.

6. Do not invent names, companies or job titles.

7. Do not infer employment history from unrelated
   search results.

8. Preserve the LinkedIn URL supplied in the results.

9. Include a short evidence excerpt supporting
   current employment and previous employment.

10. If previous employment cannot be identified,
    return an empty list for previous_companies.

11. Return valid JSON only.

Expected JSON:

{{
    "employees": [
        {{
            "name": null,
            "linkedin_url": "",
            "current_company": "{company_name}",
            "current_job_title": null,
            "previous_companies": [],
            "previous_job_titles": [],
            "evidence": null
        }}
    ]
}}

PUBLIC SEARCH RESULTS:

{json.dumps(profiles, ensure_ascii=False, indent=2)}
"""

    response = generate_ai_response(prompt)

    cleaned_response = response.strip()

    if cleaned_response.startswith("```"):

        cleaned_response = cleaned_response.split(
            "\n", 1
        )[1]

        cleaned_response = cleaned_response.rsplit(
            "```", 1
        )[0].strip()

    try:

        data = json.loads(cleaned_response)

        employees_data = data.get(
            "employees", []
        )

        valid_urls = {
            normalize_linkedin_url(profile["url"])
            for profile in profiles
        }

        employees = []

        for employee_data in employees_data:

            linkedin_url = employee_data.get(
                "linkedin_url", ""
            )

            if not linkedin_url:
                continue

            if not is_linkedin_profile(linkedin_url):
                continue

            normalized_url = normalize_linkedin_url(
                linkedin_url
            )

            if normalized_url not in valid_urls:
                continue

            employee_data["linkedin_url"] = (
                normalized_url
            )

            employee_data["current_company"] = (
                employee_data.get("current_company")
                or company_name
            )

            employee = EmployeeProfile.model_validate(
                employee_data
            )

            employees.append(employee)

        return employees

    except (json.JSONDecodeError, ValueError) as error:

        raise RuntimeError(
            "Could not extract employee history: "
            f"{error}\nGemini response: {response}"
        ) from error


# ============================================================
# BUILD COMPANY TALENT MAP
# ============================================================

def build_company_talent_map(
    company_name: str,
    employees: list[EmployeeProfile]
) -> CompanyTalentMapping:

    """
    Aggregate previous employers across employee profiles.
    """

    company_data = {}

    for employee in employees:

        for previous_company in employee.previous_companies:

            name = previous_company.strip()

            if not name:
                continue

            if name.lower() == company_name.lower():
                continue

            key = name.lower()

            if key not in company_data:

                company_data[key] = {
                    "company_name": name,
                    "employee_count": 0,
                    "employee_profiles": []
                }

            company_data[key]["employee_count"] += 1

            company_data[key]["employee_profiles"].append(
                employee.linkedin_url
            )

    previous_companies = [
        PreviousCompany(**data)
        for data in company_data.values()
    ]

    previous_companies.sort(
        key=lambda item: item.employee_count,
        reverse=True
    )

    return CompanyTalentMapping(
        hiring_company=company_name,
        employees_analyzed=len(employees),
        previous_companies=previous_companies,
        source_profiles=employees
    )


# ============================================================
# MAIN COMPANY TALENT MAPPING FUNCTION
# ============================================================

def research_company_talent(
    company_name: str,
    max_results: int = 10
) -> CompanyTalentMapping:

    """
    Complete company talent mapping workflow.
    """

    print("\n" + "=" * 60)
    print("COMPANY TALENT MAPPING")
    print("=" * 60)

    print("Hiring company:", company_name)

    # Step 1: Search public employee profiles
    search_results = search_company_employees(
        company_name,
        max_results
    )

    # Step 2: Filter individual profiles
    unique_profiles = filter_employee_profiles(
        search_results
    )

    print(
        "\nUnique LinkedIn profiles:",
        len(unique_profiles)
    )

    # Step 3: Extract employment history
    employees = extract_employee_history(
        unique_profiles,
        company_name
    )

    print(
        "Current employees identified:",
        len(employees)
    )

    # Step 4: Identify previous employers
    talent_map = build_company_talent_map(
        company_name,
        employees
    )

    print("\nPrevious employers identified:")

    for company in talent_map.previous_companies:

        print(
            f"- {company.company_name}: "
            f"{company.employee_count} employee(s)"
        )

    print("\nTalent mapping completed.")

    return talent_map
