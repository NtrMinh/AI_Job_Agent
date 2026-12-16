
from app.cv_reader.profile_loader import load_cv_profile

from app.cv_generator.jd_analyzer import (
    analyze_job_description,
    normalize_text,
)


def calculate_relevance(item: dict, keywords: list) -> dict:
    """
    Calculate how relevant a CV item is to the job description.
    """

    item_text = normalize_text(str(item))

    matched_keywords = []
    missing_keywords = []

    for keyword in keywords:

        normalized_keyword = normalize_text(keyword)

        if normalized_keyword and normalized_keyword in item_text:
            matched_keywords.append(keyword)
        else:
            missing_keywords.append(keyword)

    if keywords:
        score = round(
            len(matched_keywords) / len(keywords) * 100,
            2
        )
    else:
        score = 0

    return {
        "score": score,
        "matched_keywords": matched_keywords,
        "missing_keywords": missing_keywords
    }


def rank_cv_items(
    items: list,
    keywords: list,
    top_n: int = 5
) -> list:
    """
    Rank CV items by their relevance to the JD.
    """

    ranked_items = []

    for item in items:

        relevance = calculate_relevance(item, keywords)

        ranked_items.append({
            "content": item,
            "relevance_score": relevance["score"],
            "matched_keywords": relevance["matched_keywords"],
            "missing_keywords": relevance["missing_keywords"]
        })

    ranked_items.sort(
        key=lambda item: item["relevance_score"],
        reverse=True
    )

    return ranked_items[:top_n]


def select_relevant_cv_content(
    jd_text: str,
    top_n: int = 5
) -> dict:
    """
    Select the most relevant CV content for a specific JD.
    """

    if top_n < 1:
        raise ValueError("top_n must be at least 1.")

    cv_profile = load_cv_profile()

    jd_analysis = analyze_job_description(jd_text)

    keywords = (
        jd_analysis["technical_skills"]
        + jd_analysis["responsibilities"]
    )

    selected_content = {
        "experience": rank_cv_items(
            cv_profile.get("experience", []),
            keywords,
            top_n
        ),
        "projects": rank_cv_items(
            cv_profile.get("projects", []),
            keywords,
            top_n
        ),
        "research": rank_cv_items(
            cv_profile.get("research", []),
            keywords,
            top_n
        )
    }

    return {
        "job_keywords": keywords,
        "selected_content": selected_content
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

    result = select_relevant_cv_content(sample_jd)

    print("=" * 60)
    print("SELECTED CV CONTENT")
    print("=" * 60)

    print("\nJOB KEYWORDS:")
    print(result["job_keywords"])

    for section, items in result["selected_content"].items():

        print(f"\n{section.upper()}:")

        for index, item in enumerate(items, start=1):

            print(f"\n  {index}. Relevance: {item['relevance_score']}%")
            print(f"     Matched: {item['matched_keywords']}")
            print(f"     Missing: {item['missing_keywords']}")
            print(f"     Content: {item['content']}")
