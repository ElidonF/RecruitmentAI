
from agent.job_analyzer import read_job_advert
from agent.gemini_client import analyze_job_advert


url = input("Enter a job advert URL: ")

try:
    print("\nReading job advertisement...")

    job_text = read_job_advert(url)

    print("Analyzing job advertisement with Gemini...\n")

    job_profile = analyze_job_advert(
        job_text=job_text,
        source_url=url
    )

    print("=" * 60)
    print("JOB PROFILE SUCCESSFULLY CREATED")
    print("=" * 60)

    print(job_profile.model_dump_json(indent=4))

except Exception as error:
    print(f"\nERROR: {error}")

