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