
from app.cv_reader.profile_loader import load_cv_profile


def load_job_description(jd_text: str) -> str:
    """
    Validate and return a job description.
    """

    if not jd_text or not jd_text.strip():
        raise ValueError("Job description cannot be empty.")

    return jd_text.strip()


def prepare_cv_tailoring(jd_text: str) -> dict:
    """
    Load the original CV profile and prepare it
    for tailoring against a specific job description.
    """

    cv_profile = load_cv_profile()
    job_description = load_job_description(jd_text)

    return {
        "original_cv": cv_profile,
        "job_description": job_description
    }


if __name__ == "__main__":

    sample_jd = """
    Junior Data Analyst

    Requirements:
    - Strong SQL and Python skills.
    - Experience with data analysis and visualization.
    - Knowledge of Power BI.
    - Ability to communicate analytical findings.
    """

    tailoring_data = prepare_cv_tailoring(sample_jd)

    print("=" * 60)
    print("CV TAILORING INPUT")
    print("=" * 60)

    print("\nCV sections:")
    for section in tailoring_data["original_cv"]:
        print(f"- {section}")

    print("\nJob Description:")
    print(tailoring_data["job_description"])
