
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin

from app.job_search.platform_detector import detect_platform


HEADERS = {
    "User-Agent": "Mozilla/5.0 (compatible; AIJobAgent/1.0)"
}


def inspect_career_page(career_url: str) -> dict:
    """
    Inspect a career page and search for recruitment platform links.
    """

    result = {
        "career_url": career_url,
        "platforms": set(),
        "job_links": set(),
        "status": "Unknown",
    }

    try:
        response = requests.get(
            career_url,
            headers=HEADERS,
            timeout=30,
            allow_redirects=True,
        )
        response.raise_for_status()

        soup = BeautifulSoup(response.text, "html.parser")

        # Check the final URL after redirects.
        final_platform = detect_platform(response.url)

        if final_platform != "Unknown":
            result["platforms"].add(final_platform)

        # Inspect links on the page.
        for link in soup.find_all("a", href=True):
            full_url = urljoin(response.url, link["href"])
            platform = detect_platform(full_url)

            if platform != "Unknown":
                result["platforms"].add(platform)
                result["job_links"].add(full_url)

        # Inspect scripts and embedded HTML references.
        html_content = response.text.lower()

        platform_signatures = {
            "Greenhouse": [
                "boards.greenhouse.io",
                "job-boards.greenhouse.io",
                "greenhouse.io/embed",
            ],
            "Lever": [
                "jobs.lever.co",
                "api.lever.co",
            ],
            "Ashby": [
                "jobs.ashbyhq.com",
                "api.ashbyhq.com",
            ],
            "Workday": [
                "myworkdayjobs.com",
                "workday.com",
            ],
            "SmartRecruiters": [
                "jobs.smartrecruiters.com",
            ],
            "Workable": [
                "apply.workable.com",
            ],
        }

        for platform, signatures in platform_signatures.items():
            if any(
                signature in html_content
                for signature in signatures
            ):
                result["platforms"].add(platform)

        result["status"] = "Inspected"

    except requests.RequestException as error:
        result["status"] = f"Error: {error}"

    result["platforms"] = sorted(result["platforms"])
    result["job_links"] = sorted(result["job_links"])

    return result
