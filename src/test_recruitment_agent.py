
from agent.recruitment_agent import run_recruitment_agent

JOB_URL = "https://job-boards.greenhouse.io/canonical/jobs/5150422"

print("\nStarting the autonomous recruitment workflow...")

results = run_recruitment_agent(JOB_URL)

print("\n" + "=" * 60)
print("FINAL TEST SUMMARY")
print("=" * 60)

print("Job:", results["job_profile"].job_title)
print("Candidates:", len(results["candidates"]))

print("\nGenerated files:")
print("CSV with email:", results["csv_with_email"])
print("CSV without email:", results["csv_without_email"])
print("Skills report:", results["skills_report"])
print("LinkedIn content:", results["linkedin_output"])

print("\nFull workflow test completed.")
