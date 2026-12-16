import re
from config.settings import MAX_EXPERIENCE_YEARS

from config.settings import (
    JOB_TITLES,
    CAREER_PROGRAM_KEYWORDS,
    EXPERIENCE_LEVELS,
    EXCLUDED_TITLE_KEYWORDS,
)

def is_relevant_title(job_title: str) -> bool:
    """
    Check whether a job title matches our target roles
    or graduate recruitment programmes.
    """

    title = job_title.lower()

    for keyword in JOB_TITLES:
        if keyword.lower() in title:
            return True

    for keyword in CAREER_PROGRAM_KEYWORDS:
        if keyword.lower() in title:
            return True

    return False


def is_entry_level(job_title: str) -> bool:
    """
    Check whether a job title indicates an entry-level role.
    """

    title = job_title.lower()

    for keyword in EXPERIENCE_LEVELS:
        if keyword.lower() in title:
            return True

    return False

def is_excluded_title(job_title: str) -> bool:
    """
    Exclude senior and management-level job titles.
    """

    title = job_title.lower()

    for keyword in EXCLUDED_TITLE_KEYWORDS:
        if keyword.lower() in title:
            return True

    return False



from langdetect import detect, LangDetectException

def is_correct_language(text: str) -> bool:
    """
    Check whether a job description matches the configured language.
    """
    if not text or len(text.strip()) < 50:
        return False

    try:
        detected_language = detect(text)
        return detected_language == "en"
    except LangDetectException:
        return False


def is_experience_acceptable(description: str) -> bool:
    """
    Reject jobs explicitly requiring more experience
    than the configured maximum.
    """
    patterns = [
        r"(\d+)\+?\s*(?:years?|yrs?)\s+of\s+(?:relevant\s+|professional\s+)?experience",
        r"minimum\s+of\s+(\d+)\s*(?:years?|yrs?)",
        r"at\s+least\s+(\d+)\s*(?:years?|yrs?)",
    ]

    for pattern in patterns:
        matches = re.findall(pattern, description.lower())

        for match in matches:
            required_years = int(match)

            if required_years > MAX_EXPERIENCE_YEARS:
                return False

    return True


def is_employment_acceptable(job_types: list) -> bool:
    """
    Reject clearly unsuitable employment types.
    Keep jobs when employment type is missing or unclear.
    """
    if not job_types:
        return True

    job_type_text = " ".join(job_types).lower()

    excluded_types = [
        "part-time",
        "part time",
        "internship",
        "intern",
        "temporary internship",
    ]

    for excluded in excluded_types:
        if excluded in job_type_text:
            return False

    return True

