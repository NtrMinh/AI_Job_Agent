
import re

from app.cv_reader.profile_loader import load_cv_profile

from app.cv_generator.jd_analyzer import (
    analyze_job_description,
    normalize_text,
)


# Scoring weights
SKILL_WEIGHT = 40
RESPONSIBILITY_WEIGHT = 30
ACHIEVEMENT_WEIGHT = 20
CONTEXT_WEIGHT = 10


def extract_bullets(cv_profile: dict) -> list:
    """
    Extract individual bullet points from CV sections.
    """

    bullets = []

    section_mapping = {
        "experience": "responsibilities",
        "projects": "description",
        "research": "responsibilities"
    }

    for section, bullet_field in section_mapping.items():

        for item in cv_profile.get(section, []):

            title = item.get(
                "position",
                item.get("title", item.get("company", ""))
            )

            for bullet in item.get(bullet_field, []):

                bullets.append({
                    "section": section,
                    "title": title,
                    "bullet": bullet
                })

    return bullets


def calculate_keyword_match(
    text: str,
    keywords: list
) -> tuple:
    """
    Calculate the percentage of matched keywords.
    """

    normalized_text = normalize_text(text)

    matched = []
    missing = []

    for keyword in keywords:

        normalized_keyword = normalize_text(keyword)

        if (
            normalized_keyword
            and normalized_keyword in normalized_text
        ):
            matched.append(keyword)
        else:
            missing.append(keyword)

    if keywords:
        score = len(matched) / len(keywords) * 100
    else:
        score = 0

    return round(score, 2), matched, missing


def calculate_achievement_score(bullet: str) -> float:
    """
    Reward bullets containing measurable achievements.
    """

    score = 0

    patterns = [
        r"\b\d+(?:\.\d+)?\s*%",
        r"\b\d+(?:\.\d+)?\s*(?:accuracy|precision|recall|f1-score)",
        r"\b\d+(?:\.\d+)?\s*(?:hours?|days?|weeks?|months?|years?)\b",
        r"\b(?:improved|increased|reduced|decreased|achieved|boosted)\b",
        r"\b(?:from\s+\d+(?:\.\d+)?\s+to\s+\d+(?:\.\d+)?)\b",
    ]

    for pattern in patterns:

        if re.search(pattern, bullet, re.IGNORECASE):
            score += 20

    return min(score, 100)


def calculate_context_score(
    bullet: str,
    job_description: str
) -> float:
    """
    Estimate contextual relevance using meaningful word overlap.
    """

    stop_words = {
        "the", "and", "for", "with", "from", "that",
        "this", "you", "your", "our", "are", "was",
        "were", "will", "have", "has", "had", "can",
        "using", "used", "use", "into", "their",
        "they", "them", "its", "a", "an", "to",
        "of", "in", "on", "at", "by", "as", "or",
        "is", "be", "we", "it"
    }

    bullet_words = set(normalize_text(bullet).split())
    jd_words = set(normalize_text(job_description).split())

    bullet_words -= stop_words
    jd_words -= stop_words

    if not bullet_words:
        return 0

    overlap = bullet_words.intersection(jd_words)

    return round(
        len(overlap) / len(bullet_words) * 100,
        2
    )


def calculate_bullet_score(
    bullet: str,
    technical_skills: list,
    responsibilities: list,
    job_description: str
) -> dict:
    """
    Calculate a weighted relevance score for one bullet.
    """

    skill_score, matched_skills, missing_skills = (
        calculate_keyword_match(
            bullet,
            technical_skills
        )
    )

    responsibility_score, matched_responsibilities, missing_responsibilities = (
        calculate_keyword_match(
            bullet,
            responsibilities
        )
    )

    achievement_score = calculate_achievement_score(bullet)

    context_score = calculate_context_score(
        bullet,
        job_description
    )

    total_score = (
        skill_score * SKILL_WEIGHT / 100
        + responsibility_score * RESPONSIBILITY_WEIGHT / 100
        + achievement_score * ACHIEVEMENT_WEIGHT / 100
        + context_score * CONTEXT_WEIGHT / 100
    )

    return {
        "total_score": round(total_score, 2),
        "skill_score": skill_score,
        "responsibility_score": responsibility_score,
        "achievement_score": achievement_score,
        "context_score": context_score,
        "matched_skills": matched_skills,
        "missing_skills": missing_skills,
        "matched_responsibilities": matched_responsibilities,
        "missing_responsibilities": missing_responsibilities
    }


def rank_bullets(
    bullets: list,
    technical_skills: list,
    responsibilities: list,
    job_description: str,
    top_n: int = 10
) -> list:
    """
    Rank individual CV bullets by weighted relevance.
    """

    ranked_bullets = []

    for item in bullets:

        score = calculate_bullet_score(
            item["bullet"],
            technical_skills,
            responsibilities,
            job_description
        )

        ranked_bullets.append({
            **item,
            **score
        })

    ranked_bullets.sort(
        key=lambda item: item["total_score"],
        reverse=True
    )

    return ranked_bullets[:top_n]


def select_relevant_bullets(
    jd_text: str,
    top_n: int = 10
) -> dict:
    """
    Select the most relevant CV bullets for a job description.
    """

    if not jd_text or not jd_text.strip():
        raise ValueError("Job description cannot be empty.")

    if top_n < 1:
        raise ValueError("top_n must be at least 1.")

    cv_profile = load_cv_profile()

    jd_analysis = analyze_job_description(jd_text)

    technical_skills = jd_analysis["technical_skills"]
    responsibilities = jd_analysis["responsibilities"]

    bullets = extract_bullets(cv_profile)

    selected_bullets = rank_bullets(
        bullets,
        technical_skills,
        responsibilities,
        jd_analysis["original_jd"],
        top_n
    )

    return {
        "job_keywords": technical_skills + responsibilities,
        "total_bullets": len(bullets),
        "selected_bullets": selected_bullets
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

    result = select_relevant_bullets(
        sample_jd,
        top_n=10
    )

    print("=" * 60)
    print("WEIGHTED CV BULLET SELECTION")
    print("=" * 60)

    print(f"\nTotal original bullets: {result['total_bullets']}")

    for index, item in enumerate(
        result["selected_bullets"],
        start=1
    ):

        print(f"\n{index}. SECTION: {item['section'].upper()}")
        print(f"   TITLE: {item['title']}")
        print(f"   TOTAL SCORE: {item['total_score']}%")

        print(f"   Skill match: {item['skill_score']}%")
        print(f"   Responsibility match: {item['responsibility_score']}%")
        print(f"   Achievement: {item['achievement_score']}%")
        print(f"   Context: {item['context_score']}%")

        print(f"   Matched skills: {item['matched_skills']}")
        print(
            "   Matched responsibilities: "
            f"{item['matched_responsibilities']}"
        )

        print(f"   BULLET: {item['bullet']}")
