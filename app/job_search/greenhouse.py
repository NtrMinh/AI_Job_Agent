import requests
from bs4 import BeautifulSoup
import html

GREENHOUSE_API_URL = "https://boards-api.greenhouse.io/v1/boards"


def get_jobs(board_token: str) -> list:
    """
    Retrieve job postings from a company's Greenhouse job board.
    """

    url = f"{GREENHOUSE_API_URL}/{board_token}/jobs"

    try:
        response = requests.get(
            url,
            params={"content": "true"},
            timeout=30,
        )

        response.raise_for_status()

        data = response.json()

        return data.get("jobs", [])

    except requests.RequestException as error:
        print(f"Greenhouse API error: {error}")
        return []


def clean_job_description(raw_content: str) -> str:
    """
    Convert HTML job description into clean readable text.
    """

    decoded_content = html.unescape(raw_content)

    soup = BeautifulSoup(decoded_content, "html.parser")

    for element in soup(["script", "style"]):
        element.decompose()

    clean_text = soup.get_text(separator="\n")

    lines = [
        line.strip()
        for line in clean_text.splitlines()
        if line.strip()
    ]

    return "\n".join(lines)