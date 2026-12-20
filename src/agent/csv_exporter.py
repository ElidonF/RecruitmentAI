import csv
from pathlib import Path
from typing import Optional


PROJECT_ROOT = Path(__file__).resolve().parents[2]

CSV_COLUMNS = [
    "name",
    "surname",
    "linkedin_url",
    "job_title",
    "company",
    "work_email",
    "country",
    "city",
    "skills",
    "languages"
]


def candidate_to_row(candidate) -> dict:
    """
    Convert a Candidate object into a CSV-compatible dictionary.
    """

    return {
        "name": candidate.name or "",
        "surname": candidate.surname or "",
        "linkedin_url": candidate.linkedin_url or "",
        "job_title": candidate.job_title or "",
        "company": candidate.company or "",
        "work_email": candidate.work_email or "",
        "country": candidate.country or "",
        "city": candidate.city or "",
        "skills": "; ".join(candidate.skills or []),
        "languages": "; ".join(candidate.languages or [])
    }


def export_candidates_to_csv(
    candidates: list,
    output_dir: Optional[Path] = None
) -> tuple[Path, Path]:
    """
    Export candidates into two CSV files:
    - candidates_with_email.csv
    - candidates_without_email.csv
    """

    if output_dir is None:
        output_dir = PROJECT_ROOT / "outputs"

    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    candidates_with_email = []
    candidates_without_email = []

    for candidate in candidates:

        row = candidate_to_row(candidate)

        if row["work_email"].strip():
            candidates_with_email.append(row)
        else:
            candidates_without_email.append(row)

    with_email_path = output_dir / "candidates_with_email.csv"
    without_email_path = output_dir / "candidates_without_email.csv"

    def write_csv(file_path: Path, rows: list[dict]):

        with open(
            file_path,
            mode="w",
            newline="",
            encoding="utf-8-sig"
        ) as csv_file:

            writer = csv.DictWriter(
                csv_file,
                fieldnames=CSV_COLUMNS
            )

            writer.writeheader()
            writer.writerows(rows)

    write_csv(with_email_path, candidates_with_email)
    write_csv(without_email_path, candidates_without_email)

    print("\n" + "=" * 60)
    print("CSV EXPORT COMPLETED")
    print("=" * 60)

    print("Total candidates:", len(candidates))
    print("Candidates with email:", len(candidates_with_email))
    print("Candidates without email:", len(candidates_without_email))

    print("\nGenerated files:")
    print(with_email_path)
    print(without_email_path)

    return with_email_path, without_email_path