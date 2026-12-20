
import json
from pathlib import Path

from agent.job_analyzer import read_job_advert
from agent.gemini_client import analyze_job_advert
from agent.company_research import research_company_location
from agent.search_strategy import generate_alternative_titles

from agent.candidate_sourcing import (
    find_initial_candidates,
    find_expanded_candidates,
    merge_candidates
)

from agent.company_talent_mapping import research_company_talent
from agent.csv_exporter import export_candidates_to_csv
from agent.skills_report import generate_skills_report
from agent.linkedin_content import generate_linkedin_content


PROJECT_ROOT = Path(__file__).resolve().parents[2]
OUTPUT_DIR = PROJECT_ROOT / "outputs"


def run_recruitment_agent(
    job_url: str,
    progress_callback=None
) -> dict:

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    def notify(step, title, status, result=None):
        if progress_callback:
            progress_callback(step, title, status, result)

    current_step = 0
    current_title = ""

    try:
        # ----------------------------------------------------
        # STEP 1: JOB ADVERTISEMENT ANALYSIS
        # ----------------------------------------------------

        current_step = 1
        current_title = "Job Advertisement Analysis"

        notify(current_step, current_title, "running")

        print("\n[STEP 1/7] Analyzing job advertisement...")

        job_text = read_job_advert(job_url)

        job_profile = analyze_job_advert(
            job_text,
            job_url
        )

        print("Job title:", job_profile.job_title)
        print("Company:", job_profile.company or "Unknown")
        print("Location:", job_profile.location or "Unknown")

        step_result = (
            f"Job title: {job_profile.job_title}\n"
            f"Company: {job_profile.company or 'Unknown'}\n"
            f"Location: {job_profile.location or 'Unknown'}\n"
            f"Required skills: {len(job_profile.must_have_skills)}\n"
            f"Desirable skills: {len(job_profile.desirable_skills)}"
        )

        notify(current_step, current_title, "completed", step_result)

        # ----------------------------------------------------
        # STEP 2: OFFICE RESEARCH + INITIAL CANDIDATE SEARCH
        # ----------------------------------------------------

        current_step = 2
        current_title = "Initial Candidate Search"

        notify(current_step, current_title, "running")

        print("\n[STEP 2/7] Checking office address...")

        company_location = research_company_location(
            job_text,
            job_profile
        )

        print("Office research status:", company_location.status)

        if (
            company_location.status == "found_in_job_advert"
            and company_location.office_address
        ):
            print("Office address found:", company_location.office_address)
            print("Starting local search, followed by Germany and Switzerland.")
        else:
            print("No office address found.")
            print("Skipping local search and searching Germany and Switzerland.")

        print("\nStarting initial candidate search...")

        initial_candidates = find_initial_candidates(
            job_profile=job_profile,
            company_location=company_location,
            max_results_per_region=10
        )

        print("Initial candidates:", len(initial_candidates))

        step_result = (
            f"Office address status: {company_location.status}\n"
            f"Initial candidates found: {len(initial_candidates)}"
        )

        notify(current_step, current_title, "completed", step_result)

        # ----------------------------------------------------
        # STEP 3: ALTERNATIVE TITLES + EXPANDED SEARCH
        # ----------------------------------------------------

        current_step = 3
        current_title = "Expanded Candidate Search"

        notify(current_step, current_title, "running")

        print("\n[STEP 3/7] Generating alternative job titles...")

        alternative_titles = generate_alternative_titles(
            job_profile
        )

        print("Alternative titles generated:", len(alternative_titles))

        print("\nStarting expanded candidate search...")

        expanded_candidates = find_expanded_candidates(
            job_profile=job_profile,
            alternative_titles=alternative_titles,
            company_location=company_location,
            max_results_per_region=10
        )

        candidates = merge_candidates(
            initial_candidates + expanded_candidates
        )

        print("Final unique candidates:", len(candidates))

        step_result = (
            f"Alternative titles generated: {len(alternative_titles)}\n"
            f"Candidates from initial search: {len(initial_candidates)}\n"
            f"Candidates from expanded search: {len(expanded_candidates)}\n"
            f"Final unique candidates: {len(candidates)}"
        )

        notify(current_step, current_title, "completed", step_result)

        # ----------------------------------------------------
        # STEP 4: COMPANY TALENT MAPPING
        # ----------------------------------------------------

        current_step = 4
        current_title = "Company Talent Mapping"

        notify(current_step, current_title, "running")

        print("\n[STEP 4/7] Mapping company talent...")

        if job_profile.company:
            talent_map = research_company_talent(
                company_name=job_profile.company,
                max_results=10
            )
        else:
            talent_map = None
            print("Skipped: hiring company was not identified.")

        if talent_map:
            step_result = (
                f"Employees analyzed: {talent_map.employees_analyzed}\n"
                f"Previous employers identified: "
                f"{len(talent_map.previous_companies)}"
            )
        else:
            step_result = "Skipped: hiring company was not identified."

        notify(current_step, current_title, "completed", step_result)

        # ----------------------------------------------------
        # STEP 5: CSV EXPORT
        # ----------------------------------------------------

        current_step = 5
        current_title = "Candidate CSV Export"

        notify(current_step, current_title, "running")

        print("\n[STEP 5/7] Exporting candidate CSV files...")

        with_email_path, without_email_path = (
            export_candidates_to_csv(candidates)
        )

        step_result = (
            f"Candidates with email: {with_email_path}\n"
            f"Candidates without email: {without_email_path}"
        )

        notify(current_step, current_title, "completed", step_result)

        # ----------------------------------------------------
        # STEP 6: SKILLS REPORT
        # ----------------------------------------------------

        current_step = 6
        current_title = "Skills Report"

        notify(current_step, current_title, "running")

        print("\n[STEP 6/7] Generating skills report...")

        skills_report_path = generate_skills_report(
            job_profile
        )

        step_result = (
            f"Required skills: {len(job_profile.must_have_skills)}\n"
            f"Desirable skills: {len(job_profile.desirable_skills)}\n"
            f"Saved to: {skills_report_path}"
        )

        notify(current_step, current_title, "completed", step_result)

        # ----------------------------------------------------
        # STEP 7: LINKEDIN CONTENT
        # ----------------------------------------------------

        current_step = 7
        current_title = "LinkedIn Content Generation"

        notify(current_step, current_title, "running")

        print("\n[STEP 7/7] Generating LinkedIn content...")

        linkedin_content = generate_linkedin_content(
            job_profile
        )

        linkedin_output_path = OUTPUT_DIR / "linkedin_content.txt"

        with open(
            linkedin_output_path,
            "w",
            encoding="utf-8"
        ) as file:

            file.write("LINKEDIN POST\n")
            file.write("=" * 60 + "\n\n")
            file.write(linkedin_content.linkedin_post)

            file.write("\n\nBANNER IMAGE PROMPT\n")
            file.write("=" * 60 + "\n\n")
            file.write(linkedin_content.banner_image_prompt)

        step_result = (
            "LinkedIn post generated successfully.\n"
            "Banner image prompt generated successfully."
        )

        notify(current_step, current_title, "completed", step_result)

        # ----------------------------------------------------
        # SAVE JOB PROFILE
        # ----------------------------------------------------

        job_profile_path = OUTPUT_DIR / "job_profile.json"

        with open(
            job_profile_path,
            "w",
            encoding="utf-8"
        ) as file:

            json.dump(
                job_profile.model_dump(),
                file,
                indent=4,
                ensure_ascii=False
            )

        # ----------------------------------------------------
        # FINAL SUMMARY
        # ----------------------------------------------------

        print("\n" + "=" * 65)
        print("RECRUITMENT WORKFLOW COMPLETED")
        print("=" * 65)

        print("Total candidates:", len(candidates))
        print("Candidates with email:", with_email_path)
        print("Candidates without email:", without_email_path)
        print("Skills report:", skills_report_path)
        print("LinkedIn content:", linkedin_output_path)

        return {
            "job_profile": job_profile,
            "company_location": company_location,
            "alternative_titles": alternative_titles,
            "initial_candidates": initial_candidates,
            "expanded_candidates": expanded_candidates,
            "candidates": candidates,
            "talent_map": talent_map,
            "csv_with_email": with_email_path,
            "csv_without_email": without_email_path,
            "skills_report": skills_report_path,
            "linkedin_content": linkedin_content,
            "linkedin_output": linkedin_output_path,
            "job_profile_file": job_profile_path
        }

    except Exception as error:

        if current_step:
            notify(
                current_step,
                current_title,
                "failed",
                str(error)
            )

        raise


