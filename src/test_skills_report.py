
from agent.job_analyzer import read_job_advert
from agent.gemini_client import analyze_job_advert
from agent.skills_report import generate_skills_report

JOB_URL = "https://job-boards.greenhouse.io/canonical/jobs/5150422"

print("Analyzing job advertisement...")

job_text = read_job_advert(JOB_URL)
job_profile = analyze_job_advert(job_text, JOB_URL)

print("\nGenerating skills report...")

report_path = generate_skills_report(job_profile)

print("\nReport created:", report_path)
