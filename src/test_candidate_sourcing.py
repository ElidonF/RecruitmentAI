
from agent.job_profile import JobProfile
from agent.candidate_sourcing import find_candidates


# --------------------------------------------------
# TEST JOB PROFILE
# --------------------------------------------------

job_profile = JobProfile(
    job_title="Web Engineer",
    company="Canonical",
    location="Home based - Worldwide",
    seniority="entry level",

    must_have_skills=[
        "TypeScript",
        "React",
        "JavaScript",
        "Flutter",
        "Linux"
    ],

    desirable_skills=[
        "Docker",
        "Kubernetes",
        "REST API"
    ],

    responsibilities=[],
    languages=["English"],

    source_url=(
        "https://job-boards.greenhouse.io/"
        "canonical/jobs/5150422"
    )
)


# --------------------------------------------------
# RUN CANDIDATE SEARCH
# --------------------------------------------------

if __name__ == "__main__":

    candidates = find_candidates(
        job_profile=job_profile,
        countries=[
            "Germany",
            "Switzerland"
        ],
        max_results_per_country=10
    )

    print("\n" + "=" * 65)
    print("CANDIDATE SOURCING RESULTS")
    print("=" * 65)

    for index, candidate in enumerate(
        candidates,
        start=1
    ):

        print(f"\nCandidate {index}")
        print("-" * 45)

        print("Name:", candidate.name)
        print("Surname:", candidate.surname)
        print("Job title:", candidate.job_title)
        print("Company:", candidate.company)

        print("Country:", candidate.country)
        print("City:", candidate.city)

        print("Location verified:", candidate.location_verified)

        print("Email:", candidate.work_email)
        print("Skills:", candidate.skills)
        print("Languages:", candidate.languages)

        print("LinkedIn:", candidate.linkedin_url)

        print("Location evidence:", candidate.location_evidence)
        print("Profile evidence:", candidate.profile_evidence)

    print("\n" + "=" * 65)
    print("TOTAL CANDIDATES:", len(candidates))
    print("=" * 65)
