
import os
import requests

from pathlib import Path
from dotenv import load_dotenv


# ---------------------------------------
# 1. LOAD API KEY
# ---------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[1]

load_dotenv(PROJECT_ROOT / ".env")

API_KEY = os.getenv("TAVILY_API_KEY")

if not API_KEY:
    raise ValueError(
        "TAVILY_API_KEY not found. Check your .env file."
    )


# ---------------------------------------
# 2. SEARCH FUNCTION
# ---------------------------------------

def search_linkedin_profiles(
    job_title,
    skills,
    country,
    max_results=10
):

    query = (
        f'site:linkedin.com/in/ '
        f'"{job_title}" '
        f'{" ".join(skills)} '
        f'"{country}"'
    )

    response = requests.post(
        "https://api.tavily.com/search",

        json={
            "api_key": API_KEY,
            "query": query,
            "search_depth": "basic",
            "max_results": max_results,
            "include_domains": ["linkedin.com"]
        },

        timeout=30
    )

    response.raise_for_status()

    data = response.json()

    return data.get("results", [])


# ---------------------------------------
# 3. TEST EXECUTION
# ---------------------------------------

if __name__ == "__main__":

    countries = ["Germany", "Switzerland"]

    for country in countries:

        print("\n" + "=" * 60)
        print(f"TAVILY SEARCH - {country}")
        print("=" * 60)

        try:

            results = search_linkedin_profiles(
                job_title="Web Engineer",
                skills=[
                    "TypeScript",
                    "React",
                    "JavaScript"
                ],
                country=country,
                max_results=10
            )

            if not results:
                print("No results found.")
                continue

            for index, result in enumerate(
                results,
                start=1
            ):

                print(f"\nResult {index}")
                print("-" * 40)

                print("Title:", result.get("title"))
                print("URL:", result.get("url"))
                print("Content:", result.get("content"))

            print(
                f"\nTotal results: {len(results)}"
            )

        except requests.exceptions.RequestException as error:

            print("Search request failed:", error)

        except Exception as error:

            print("Unexpected error:", error)
