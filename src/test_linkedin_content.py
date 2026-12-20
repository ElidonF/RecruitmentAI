
from agent.job_analyzer import read_job_advert
from agent.gemini_client import analyze_job_advert
from agent.linkedin_content import generate_linkedin_content

JOB_URL = "https://job-boards.greenhouse.io/canonical/jobs/5150422"

print("\nAnalyzing job advertisement...")

job_text = read_job_advert(JOB_URL)
job_profile = analyze_job_advert(job_text, JOB_URL)

print("\nGenerating LinkedIn content...")

content = generate_linkedin_content(job_profile)

print("\n" + "=" * 60)
print("LINKEDIN POST")
print("=" * 60)

print(content.linkedin_post)

print("\n" + "=" * 60)
print("BANNER IMAGE PROMPT")
print("=" * 60)

print(content.banner_image_prompt)

print("\nTest completed successfully.")
