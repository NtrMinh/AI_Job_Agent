
from app.cv_reader.profile_loader import load_cv_profile

from app.cv_generator.jd_analyzer import (
    analyze_job_description,
    normalize_text,
)


def flatten_cv_profile(cv_profile: dict) -> str:
    """
    Convert the structured CV profile into searchable text.
    """

    return normalize_text(str(cv_profile))


def contains_keyword(text: str, keyword: str) -> bool:
    """
    Check whether a normalized keyword exists in normalized text.
    """

    normalized_text = f" {normalize_text(text)} "
    normalized_keyword = f" {normalize_text(keyword)} "

    return normalized_keyword in normalized_text


def match_technical_skills(
    required_skills: list,
    cv_text: str
) -> dict:
    """
    Compare required technical skills against the CV.
    """

    matched = []
    missing = []

    for skill in required_skills:

        if contains_keyword(cv_text, skill):
            matched.append(skill)
        else:
            missing.append(skill)

    return {
        "matched": matched,
        "missing": missing
    }


def match_responsibilities(
    responsibilities: list,
    cv_text: str
) -> dict:
    """
    Compare responsibility keywords against the CV.
    """

    matched = []
    missing = []

    for keyword in responsibilities:

        if contains_keyword(cv_text, keyword):
            matched.append(keyword)
        else:
            missing.append(keyword)

    return {
        "matched": matched,
        "missing": missing
    }


def find_relevant_sections(
    cv_profile: dict,
    keywords: list
) -> dict:
    """
    Find relevant CV experience and projects
    based on normalized JD keywords.
    """

    relevant = {
        "experience": [],
        "projects": [],
        "research": []
    }

    for section in relevant:

        for item in cv_profile.get(section, []):

            item_text = normalize_text(str(item))

            if any(
                contains_keyword(item_text, keyword)
                for keyword in keywords
            ):
                relevant[section].append(item)

    return relevant


def calculate_match_score(
    skill_results: dict,
    responsibility_results: dict,
    education_requirements: list,
    cv_text: str
) -> float:
    """
    Calculate a preliminary keyword-based match score.

    Technical skills: 60%
    Responsibilities: 25%
    Education: 15%
    """

    skill_score = 0

    total_skills = (
        len(skill_results["matched"])
        + len(skill_results["missing"])
    )

    if total_skills:
        skill_score = (
            len(skill_results["matched"]) / total_skills
        ) * 60

    responsibility_score = 0

    total_responsibilities = (
        len(responsibility_results["matched"])
        + len(responsibility_results["missing"])
    )

    if total_responsibilities:
        responsibility_score = (
            len(responsibility_results["matched"])
            / total_responsibilities
        ) * 25

    education_score = 0

    if education_requirements:

        matched_education = sum(
            1 for keyword in education_requirements
            if contains_keyword(cv_text, keyword)
        )

        education_score = (
            matched_education / len(education_requirements)
        ) * 15

    return round(
        skill_score + responsibility_score + education_score,
        2
    )


def match_cv_with_jd(jd_text: str) -> dict:
    """
    Compare the CV profile with a job description.
    """

    cv_profile = load_cv_profile()

    jd_analysis = analyze_job_description(jd_text)

    cv_text = flatten_cv_profile(cv_profile)

    skill_results = match_technical_skills(
        jd_analysis["technical_skills"],
        cv_text
    )

    responsibility_results = match_responsibilities(
        jd_analysis["responsibilities"],
        cv_text
    )

    relevant_keywords = (
        jd_analysis["technical_skills"]
        + jd_analysis["responsibilities"]
    )

    relevant_sections = find_relevant_sections(
        cv_profile,
        relevant_keywords
    )

    score = calculate_match_score(
        skill_results,
        responsibility_results,
        jd_analysis["education_requirements"],
        cv_text
    )

    return {
        "match_score": score,
        "matched_skills": skill_results["matched"],
        "missing_skills": skill_results["missing"],
        "matched_responsibilities": responsibility_results["matched"],
        "missing_responsibilities": responsibility_results["missing"],
        "relevant_sections": relevant_sections,
        "education_requirements": jd_analysis["education_requirements"]
    }


if __name__ == "__main__":

    sample_jd = """
    Junior Data Analyst

    Requirements:
    - Strong SQL and Python skills.
    - Experience with data analysis and visualization.
    - Knowledge of Power BI.
    - Ability to communicate analytical findings.

    Responsibilities:
    - Develop dashboards.
    - Analyze business data.
    - Present insights to stakeholders.

    Bachelor's degree in Data Science or related field.
    0-2 years of experience.
    """

    result = match_cv_with_jd(sample_jd)

    print("=" * 60)
    print("CV - JOB DESCRIPTION MATCHING")
    print("=" * 60)

    for section, content in result.items():
        print(f"\n{section.upper()}:")
        print(content)
