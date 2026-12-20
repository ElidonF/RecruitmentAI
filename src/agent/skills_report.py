
from pathlib import Path
from typing import Optional

from agent.job_profile import JobProfile


PROJECT_ROOT = Path(__file__).resolve().parents[2]


def generate_skills_report(
    job_profile: JobProfile,
    output_dir: Optional[Path] = None
) -> Path:
    """
    Generate a text report containing required
    and desirable skills from the job profile.
    """

    if output_dir is None:
        output_dir = PROJECT_ROOT / "outputs"

    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    report_path = output_dir / "skills_report.txt"

    required_skills = job_profile.must_have_skills
    desirable_skills = job_profile.desirable_skills

    with open(
        report_path,
        "w",
        encoding="utf-8"
    ) as report:

        report.write("JOB SKILLS REPORT\n")
        report.write("=" * 50 + "\n\n")

        report.write(f"Job Title: {job_profile.job_title}\n")
        report.write(f"Company: {job_profile.company or 'Unknown'}\n")
        report.write(f"Location: {job_profile.location or 'Unknown'}\n\n")

        report.write("REQUIRED SKILLS\n")
        report.write("-" * 50 + "\n")

        if required_skills:
            for skill in required_skills:
                report.write(f"- {skill}\n")
        else:
            report.write("No required skills identified.\n")

        report.write("\nDESIRABLE SKILLS\n")
        report.write("-" * 50 + "\n")

        if desirable_skills:
            for skill in desirable_skills:
                report.write(f"- {skill}\n")
        else:
            report.write("No desirable skills identified.\n")

    print("\nSkills report generated successfully!")
    print("File:", report_path)

    return report_path
