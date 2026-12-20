
from agent.job_analyzer import read_job_advert
from agent.gemini_client import analyze_job_advert
from agent.company_research import research_company_location


url = input("Enter a job advert URL: ")

try:
    print("\nReading job advertisement...")

    job_text = read_job_advert(url)

    print("Analyzing job advertisement...")

    job_profile = analyze_job_advert(
        job_text=job_text,
        source_url=url
    )

    print("Researching company office location...\n")

    company_info = research_company_location(
        job_text=job_text,
        job_profile=job_profile
    )

    print("=" * 60)
    print("COMPANY RESEARCH RESULT")
    print("=" * 60)

    print(company_info.model_dump_json(indent=4))

    if company_info.status == "not_found":
        print(
            "\nNo verified office address was found "
            "in the job advertisement."
        )

except Exception as error:
    print(f"\nERROR: {error}")
