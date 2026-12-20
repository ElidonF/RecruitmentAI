
from ddgs import DDGS
from ddgs.exceptions import DDGSException

from urllib.parse import urlparse, parse_qs, unquote
import re


# --------------------------------------------------
# 1. COUNTRY KEYWORDS
# --------------------------------------------------

COUNTRY_KEYWORDS = {
    "Germany": [
        "Germany", "Deutschland",
        "Berlin", "Munich", "München",
        "Hamburg", "Frankfurt", "Cologne",
        "Köln", "Stuttgart", "Düsseldorf"
    ],

    "Switzerland": [
        "Switzerland", "Schweiz", "Suisse",
        "Zürich", "Zurich", "Geneva",
        "Genève", "Basel", "Bern",
        "Lausanne", "Lucerne"
    ]
}


# --------------------------------------------------
# 2. NORMALIZE LINKEDIN URL
# --------------------------------------------------

def normalize_linkedin_url(url):
    """
    Extract the original LinkedIn profile URL.
    Handles common search-engine redirect URLs.
    """

    if not url:
        return None

    url = unquote(url.strip())

    parsed = urlparse(url)
    params = parse_qs(parsed.query)

    for key in ("uddg", "url", "u"):

        if key in params:
            url = params[key][0]
            break

    url = unquote(url).strip()

    parsed = urlparse(url)

    if parsed.scheme not in ("http", "https"):
        return None

    hostname = (parsed.hostname or "").lower()

    if not (
        hostname == "linkedin.com"
        or hostname.endswith(".linkedin.com")
    ):
        return None

    if not re.match(r"^/in/[^/]+/?$", parsed.path):
        return None

    return url.split("?")[0].rstrip("/")


# --------------------------------------------------
# 3. CHECK INDIVIDUAL LINKEDIN PROFILE
# --------------------------------------------------

def is_individual_linkedin_profile(url):

    return normalize_linkedin_url(url) is not None


# --------------------------------------------------
# 4. FILTER AGGREGATED SEARCH RESULTS
# --------------------------------------------------

def is_aggregate_result(title, description):

    combined = f"{title} {description}"

    if combined.count("linkedin.com/in/") > 1:
        return True

    if combined.count("LinkedIn") > 3:
        return True

    if len(title) > 180:
        return True

    return False


# --------------------------------------------------
# 5. CHECK LOCATION EVIDENCE
# --------------------------------------------------

def check_location_evidence(text, country):

    keywords = COUNTRY_KEYWORDS.get(country, [])

    for keyword in keywords:

        pattern = (
            r"(?<!\w)"
            + re.escape(keyword)
            + r"(?!\w)"
        )

        if re.search(pattern, text, re.IGNORECASE):
            return keyword

    return None


# --------------------------------------------------
# 6. SEARCH LINKEDIN PROFILES
# --------------------------------------------------

def search_linkedin_profiles(
    job_title,
    skills,
    country,
    max_results=10
):

    """
    Search publicly indexed LinkedIn profiles
    and apply preliminary quality filters.
    """

    if len(skills) < 2:
        raise ValueError(
            "At least two skills are required."
        )

    queries = [

        f'site:linkedin.com/in/ "{job_title}" "{country}"',

        f'site:linkedin.com/in/ "{job_title}" '
        f'"{skills[0]}" "{country}"',

        f'site:linkedin.com/in/ '
        f'"{skills[0]}" "{skills[1]}" "{country}"'

    ]

    profiles = []
    seen_urls = set()

    with DDGS() as ddgs:

        for query in queries:

            print(f"\nSearching: {query}")

            try:

                results = ddgs.text(
                    query,
                    max_results=10
                )

                for result in results:

                    title = result.get("title", "")
                    description = result.get("body", "")

                    raw_url = result.get("href", "")
                    url = normalize_linkedin_url(raw_url)

                    # Check profile URL
                    if not is_individual_linkedin_profile(url):

                        print(
                            "REJECTED: Not an individual profile"
                        )

                        continue

                    # Avoid duplicate profiles
                    if url in seen_urls:
                        continue

                    # Reject mixed search snippets
                    if is_aggregate_result(title, description):

                        print(
                            "REJECTED: Aggregated result"
                        )

                        continue

                    seen_urls.add(url)

                    combined_text = (
                        f"{title} {description}"
                    )

                    # Check location evidence
                    location_evidence = check_location_evidence(
                        combined_text,
                        country
                    )

                    # Identify matching skills
                    matched_skills = []

                    for skill in skills:

                        pattern = (
                            r"(?<!\w)"
                            + re.escape(skill)
                            + r"(?!\w)"
                        )

                        if re.search(
                            pattern,
                            combined_text,
                            re.IGNORECASE
                        ):

                            matched_skills.append(skill)

                    profile = {

                        "title": title,

                        "description": description,

                        "linkedin_url": url,

                        "country": (
                            country
                            if location_evidence
                            else None
                        ),

                        "location_evidence": location_evidence,

                        "matched_skills": matched_skills,

                        "location_verified": bool(
                            location_evidence
                        )

                    }

                    profiles.append(profile)

                    print(
                        "ACCEPTED:",
                        title,
                        "| Location evidence:",
                        location_evidence or "Not verified"
                    )

                    if len(profiles) >= max_results:
                        break

            except DDGSException as error:

                print(f"Search error: {error}")

                continue

            if len(profiles) >= max_results:
                break

    return profiles


# --------------------------------------------------
# 7. TEST EXECUTION
# --------------------------------------------------

if __name__ == "__main__":

    countries = [
        "Germany",
        "Switzerland"
    ]

    for country in countries:

        print("\n" + "=" * 60)
        print(f"LINKEDIN RESULTS - {country}")
        print("=" * 60)

        profiles = search_linkedin_profiles(

            job_title="Web Engineer",

            skills=[
                "TypeScript",
                "React",
                "JavaScript"
            ],

            country=country,

            max_results=10
        )

        for index, profile in enumerate(
            profiles,
            start=1
        ):

            print(f"\nCandidate {index}")
            print("-" * 40)

            print("Title:", profile["title"])

            print(
                "Description:",
                profile["description"]
            )

            print(
                "LinkedIn:",
                profile["linkedin_url"]
            )

            print(
                "Matched skills:",
                profile["matched_skills"]
            )

            print(
                "Country:",
                profile["country"]
            )

            print(
                "Location evidence:",
                profile["location_evidence"]
            )

            print(
                "Location verified:",
                profile["location_verified"]
            )

        verified = sum(
            1
            for profile in profiles
            if profile["location_verified"]
        )

        print("\nTotal profiles retrieved:", len(profiles))

        print(
            "Profiles with location evidence:",
            verified
        )
