
from agent.candidate_sourcing import find_candidates
from agent.csv_exporter import export_candidates_to_csv

# Job profile details
# We use the existing job analysis and sourcing workflow.

from agent.job_analyzer import read_job_advert
from agent.gemini_client import analyze_job_advert

JOB_URL = "https://job-boards.greenhouse.io/canonical/jobs/5150422?utm_source=chatgpt.com"

print("\nAnalyzing job advertisement...")

job_text = read_job_advert(JOB_URL)
job_profile = analyze_job_advert(job_text, JOB_URL)

print("\nFinding candidates...")

candidates = find_candidates(job_profile)

print("\nExporting candidates...")

with_email, without_email = export_candidates_to_csv(candidates)

print("\nCSV files created successfully!")
print("With email:", with_email)
print("Without email:", without_email)
