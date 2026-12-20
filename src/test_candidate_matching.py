
from agent.job_analyzer import read_job_advert
from agent.gemini_client import analyze_job_advert
from agent.candidate_sourcing import find_candidates
from agent.search_strategy import generate_alternative_titles
from agent.candidate_matching import review_candidates


JOB_URL = (
    "https://job-boards.greenhouse.io/"
    "canonical/jobs/5150422"
)


print("\n" + "=" * 60)
print("CANDIDATE REVIEW TEST")
print("=" * 60)


print("\nAnalyzing job advertisement...")

job_text = read_job_advert(JOB_URL)

job_profile = analyze_job_advert(
    job_text,
    JOB_URL
)


print("Job title:", job_profile.job_title)
print("Company:", job_profile.company)

print("\nRequired skills:")

for skill in job_profile.must_have_skills:
    print("-", skill)


print("\nGenerating alternative job titles...")

alternative_titles = generate_alternative_titles(
    job_profile
)

for title in alternative_titles:
    print("-", title)


print("\nSearching for candidates...")

candidates = find_candidates(
    job_profile,
    alternative_titles
)


print("\nReviewing candidates...")

reviewed_candidates = review_candidates(
    candidates,
    job_profile
)


print("\n" + "=" * 60)
print("CANDIDATE RESULTS")
print("=" * 60)


for index, review in enumerate(
    reviewed_candidates,
    start=1
):

    candidate = review.candidate

    print(f"\n{index}. {candidate.name or 'Unknown'} "
          f"{candidate.surname or ''}")

    print("Job title:", candidate.job_title or "Unknown")
    print("Company:", candidate.company or "Unknown")
    print("Country:", candidate.country or "Unknown")
    print("City:", candidate.city or "Unknown")
    print("LinkedIn:", candidate.linkedin_url)

    print(
        "Identified required skills:",
        ", ".join(review.matched_required_skills) or "Not available"
    )

    print(
        "Identified desirable skills:",
        ", ".join(review.matched_desirable_skills) or "None identified"
    )

    print(
        "Required skills not verified:",
        ", ".join(review.unverified_required_skills) or "None"
    )

    print("Explanation:", review.explanation)

    print(
        "Location verified:",
        candidate.location_verified
    )

    print("-" * 60)


print("\n" + "=" * 60)
print("REVIEW SUMMARY")
print("=" * 60)

print("Total candidates found:", len(reviewed_candidates))

print("\nCandidate review completed.")

