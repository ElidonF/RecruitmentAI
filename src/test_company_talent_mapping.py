
from agent.company_talent_mapping import research_company_talent


# ============================================================
# TEST CONFIGURATION
# ============================================================

COMPANY_NAME = "Canonical"


# ============================================================
# RUN TEST
# ============================================================

print("\n" + "=" * 60)
print("COMPANY TALENT MAPPING TEST")
print("=" * 60)

print("\nResearching company:", COMPANY_NAME)

talent_map = research_company_talent(
    company_name=COMPANY_NAME,
    max_results=10
)


# ============================================================
# DISPLAY EMPLOYEE PROFILES
# ============================================================

print("\n" + "=" * 60)
print("CURRENT EMPLOYEES IDENTIFIED")
print("=" * 60)

for index, employee in enumerate(
    talent_map.source_profiles,
    start=1
):

    print(f"\n{index}. {employee.name or 'Unknown'}")

    print(
        "Current position:",
        employee.current_job_title or "Unknown"
    )

    print(
        "Current company:",
        employee.current_company
    )

    print(
        "LinkedIn:",
        employee.linkedin_url
    )

    print(
        "Previous companies:",
        ", ".join(employee.previous_companies)
        or "Not identified"
    )

    print(
        "Evidence:",
        employee.evidence or "Not available"
    )

    print("-" * 60)


# ============================================================
# DISPLAY PREVIOUS EMPLOYERS
# ============================================================

print("\n" + "=" * 60)
print("PREVIOUS EMPLOYERS")
print("=" * 60)

for company in talent_map.previous_companies:

    print(
        f"\nCompany: {company.company_name}"
    )

    print(
        "Employees from this company:",
        company.employee_count
    )

    print("Employee LinkedIn profiles:")

    for profile in company.employee_profiles:

        print("-", profile)


# ============================================================
# SUMMARY
# ============================================================

print("\n" + "=" * 60)
print("TALENT MAPPING SUMMARY")
print("=" * 60)

print(
    "Hiring company:",
    talent_map.hiring_company
)

print(
    "Employees analyzed:",
    talent_map.employees_analyzed
)

print(
    "Previous companies identified:",
    len(talent_map.previous_companies)
)

print("\nTest completed.")
