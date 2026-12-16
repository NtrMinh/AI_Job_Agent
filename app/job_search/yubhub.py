
import requests
import time
from config.settings import JOB_TITLES

API_URL = "https://api.yubhub.co/search"


CITIES = [
    "Amsterdam",
    "Eindhoven",
    "Rotterdam",
    "Utrecht",
    "The Hague",
]



def search_jobs(keyword: str, city: str) -> list:
    max_retries = 4

    for attempt in range(max_retries):
        try:
            response = requests.get(
                API_URL,
                params={
                    "q": keyword,
                    "city": city,
                    "page": 1,
                    "perPage": 10,
                },
                timeout=(10, 60),
            )

            if response.status_code == 429:
                wait_time = 15 * (2 ** attempt)
                print(
                    f"Rate limited. Waiting {wait_time} seconds..."
                )
                time.sleep(wait_time)
                continue

            response.raise_for_status()

            data = response.json().get("data", {})
            return data.get("jobs", [])

        except requests.exceptions.RequestException as error:
            print(f"YubHub error ({keyword}, {city}): {error}")

            if attempt < max_retries - 1:
                time.sleep(5 * (2 ** attempt))

        except ValueError:
            print("YubHub returned invalid JSON.")
            return []

    print(f"Skipping: {keyword} - {city}")
    return []



def fetch_yubhub_jobs() -> list:
    all_jobs = {}

    for city in CITIES:
        print(f"\nSearching YubHub: {city}")

        for keyword in JOB_TITLES:
            jobs = search_jobs(keyword, city)

            for job in jobs:
                job_id = job.get("id")

                if not job_id:
                    continue

                if job_id not in all_jobs:
                    all_jobs[job_id] = job

            time.sleep(1)

    results = list(all_jobs.values())

    print(f"\nUnique YubHub jobs found: {len(results)}")

    return results


if __name__ == "__main__":
    jobs = fetch_yubhub_jobs()

    for index, job in enumerate(jobs[:10], start=1):
        print(f"\nJOB {index}")
        print("Company:", job.get("company"))
        print("Position:", job.get("title"))
        print("Location:", job.get("location"))
        print("Job link:", job.get("source_url"))
        print("Experience:", job.get("experience_level"))
        print("Work arrangement:", job.get("work_arrangement"))
        print("-" * 50)
