
import re
from html import unescape

from app.job_search.company_discovery import (
    fetch_job_listings,
    is_netherlands_job,
)

from app.job_filter.filters import (
    is_relevant_title,
    is_correct_language,
)



def clean_html(text: str) -> str:
    """Remove HTML tags and decode HTML entities."""

    if not text:
        return ""

    # Decode HTML entities first
    text = unescape(text)

    # Remove script and style blocks
    text = re.sub(
        r"<(script|style)[^>]*>.*?</\1>",
        " ",
        text,
        flags=re.IGNORECASE | re.DOTALL
    )

    # Replace common block tags with spaces
    text = re.sub(
        r"</?(div|p|br|li|ul|ol|h[1-6]|section|article)[^>]*>",
        " ",
        text,
        flags=re.IGNORECASE
    )

    # Remove all remaining HTML tags
    text = re.sub(r"<[^>]+>", " ", text)

    # Decode entities again
    text = unescape(text)

    # Clean whitespace
    text = re.sub(r"\s+", " ", text)

    return text.strip()



def normalize_job_types(job_types):
    """Ensure job types are represented as a list."""

    if isinstance(job_types, str):
        return [job_types]

    if isinstance(job_types, list):
        return job_types

    return []


def main():

    print("=" * 70)
    print("PERSONAL AI JOB-HUNTING AGENT")
    print("Job source: Arbeitnow")
    print("=" * 70)

    # 1. Fetch jobs
    print("\nFetching jobs from Arbeitnow...")

    jobs = fetch_job_listings(max_pages=3)

    print(f"Total jobs retrieved: {len(jobs)}")

    # 2. Remove duplicates
    unique_jobs = {}

    for job in jobs:
        job_id = job.get("slug") or job.get("url")

        if job_id and job_id not in unique_jobs:
            unique_jobs[job_id] = job

    jobs = list(unique_jobs.values())

    print(f"Unique jobs: {len(jobs)}")

    # 3. Filter jobs
    filtered_jobs = []

    stats = {
        "netherlands": 0,
        "relevant_title": 0,
        "english": 0,
    }

    for job in jobs:

        location = job.get("location", "")
        title = job.get("title", "")
        description = clean_html(job.get("description", ""))

        # Netherlands
        if not is_netherlands_job(location):
            continue

        stats["netherlands"] += 1

        # Relevant job title (keyword matching)
        if not is_relevant_title(title):
            continue

        stats["relevant_title"] += 1

        # English language
        if not is_correct_language(description):
            continue

        stats["english"] += 1

        job_types = normalize_job_types(job.get("job_types", []))

        filtered_jobs.append({
            "company": job.get("company_name", "Unknown"),
            "title": title,
            "location": location,
            "job_types": job_types,
            "tags": job.get("tags", []),
            "description": description,
            "url": job.get("url", ""),
        })

    # 4. Print statistics
    print("\n" + "=" * 70)
    print("FILTERING STATISTICS")
    print("=" * 70)

    print(f"Jobs retrieved:             {len(jobs)}")
    print(f"Netherlands jobs:           {stats['netherlands']}")
    print(f"Relevant titles:            {stats['relevant_title']}")
    print(f"English-language jobs:      {stats['english']}")
    print(f"\nFINAL MATCHES:              {len(filtered_jobs)}")

    # 5. Display matching jobs
    print("\n" + "=" * 70)
    print("MATCHING JOB OPPORTUNITIES")
    print("=" * 70)

    if not filtered_jobs:
        print("\nNo matching jobs found.")

    for index, job in enumerate(filtered_jobs, start=1):

        print(f"\nJOB {index}")
        print("-" * 70)

        print("Company:", job["company"])
        print("Position:", job["title"])
        print("Location:", job["location"])
        print("Employment type:", job["job_types"])
        print("Tags:", job["tags"])
        print("URL:", job["url"])

        print("\nJOB DESCRIPTION:")
        print(job["description"])

        print("-" * 70)


if __name__ == "__main__":
    main()
