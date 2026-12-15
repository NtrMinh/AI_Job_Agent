
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse


CAREER_KEYWORDS = [
    "career",
    "careers",
    "jobs",
    "job opportunities",
    "work with us",
    "join us",
    "join our team",
    "open positions",
    "vacancies",
    "vacature",
    "werken bij",
]

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (compatible; AIJobAgent/1.0)"
    )
}


def find_career_pages(company_website: str) -> list:
    """
    Find potential career page URLs from a company's homepage.
    """

    if not company_website:
        return []

    if not company_website.startswith(("http://", "https://")):
        company_website = "https://" + company_website

    try:
        response = requests.get(
            company_website,
            headers=HEADERS,
            timeout=20,
            allow_redirects=True,
        )
        response.raise_for_status()

        soup = BeautifulSoup(response.text, "html.parser")

        homepage_domain = urlparse(response.url).netloc.lower()
        career_pages = set()

        for link in soup.find_all("a", href=True):
            link_text = link.get_text(" ", strip=True).lower()
            href = link["href"].strip()

            if not href or href.startswith(("#", "mailto:", "tel:", "javascript:")):
                continue

            combined_text = f"{link_text} {href.lower()}"

            if not any(
                keyword in combined_text
                for keyword in CAREER_KEYWORDS
            ):
                continue

            full_url = urljoin(response.url, href)
            parsed_url = urlparse(full_url)

            if parsed_url.scheme not in ("http", "https"):
                continue

            if not parsed_url.netloc:
                continue

            career_pages.add(full_url)

        return sorted(career_pages)

    except requests.RequestException as error:
        print(f"Website access error for {company_website}: {error}")
        return []
