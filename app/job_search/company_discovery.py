
import requests

ARBEITNOW_API_URL = "https://www.arbeitnow.com/api/job-board-api"

DUTCH_LOCATIONS = [
    "netherlands",
    "amsterdam",
    "eindhoven",
    "rotterdam",
    "utrecht",
    "the hague",
    "den haag",
    "groningen",
    "maastricht",
    "tilburg",
    "nijmegen",
    "leiden",
    "delft",
    "enschede",
    "breda",
    "arnhem",
]


def fetch_job_listings(max_pages: int = 3) -> list:
    """
    Retrieve public job listings from Arbeitnow.
    """

    all_jobs = []
    next_url = ARBEITNOW_API_URL

    for _ in range(max_pages):
        if not next_url:
            break

        try:
            response = requests.get(next_url, timeout=30)
            response.raise_for_status()

            data = response.json()
            jobs = data.get("data", [])

            all_jobs.extend(jobs)
            next_url = data.get("links", {}).get("next")

        except requests.RequestException as error:
            print(f"Arbeitnow API error: {error}")
            break

    return all_jobs


def is_netherlands_job(location: str) -> bool:
    """
    Check whether a job location appears to be in the Netherlands.
    """

    location = location.lower()

    return any(
        keyword in location
        for keyword in DUTCH_LOCATIONS
    ) or location.endswith(", nl")


def discover_companies(jobs: list) -> list:
    """
    Extract unique companies from job listings in the Netherlands.
    """

    companies = {}

    for job in jobs:
        location = job.get("location", "")

        if not is_netherlands_job(location):
            continue

        company_name = job.get("company_name", "").strip()

        if not company_name:
            continue

        if company_name not in companies:
            companies[company_name] = {
                "company_name": company_name,
                "locations": set(),
                "job_titles": set(),
                "job_urls": set(),
            }

        company = companies[company_name]

        if location:
            company["locations"].add(location)

        if job.get("title"):
            company["job_titles"].add(job["title"])

        if job.get("url"):
            company["job_urls"].add(job["url"])

    results = []

    for company in companies.values():
        results.append({
            "company_name": company["company_name"],
            "locations": sorted(company["locations"]),
            "job_titles": sorted(company["job_titles"]),
            "job_urls": sorted(company["job_urls"]),
        })

    return results
