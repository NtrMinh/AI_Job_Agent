
from urllib.parse import urlparse


PLATFORM_DOMAINS = {
    "Greenhouse": [
        "boards.greenhouse.io",
        "job-boards.greenhouse.io",
    ],
    "Lever": [
        "jobs.lever.co",
    ],
    "Ashby": [
        "jobs.ashbyhq.com",
    ],
    "Workday": [
        "myworkdayjobs.com",
    ],
    "SmartRecruiters": [
        "jobs.smartrecruiters.com",
    ],
    "Workable": [
        "apply.workable.com",
    ],
    "Teamtailor": [
        "teamtailor.com",
    ],
}


def detect_platform(url: str) -> str:
    """
    Identify the recruitment platform from a URL.
    """

    if not url:
        return "Unknown"

    hostname = urlparse(url).netloc.lower()

    for platform, domains in PLATFORM_DOMAINS.items():
        for domain in domains:
            if hostname == domain or hostname.endswith("." + domain):
                return platform

    return "Unknown"


def detect_platforms(urls: list) -> dict:
    """
    Identify platforms from a list of career page URLs.
    """

    results = {}

    for url in urls:
        results[url] = detect_platform(url)

    return results
