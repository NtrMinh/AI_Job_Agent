
import requests
import time

API_URL = "https://api.yubhub.co/search"

keywords = [
    "Data Scientist",
    "Data Analyst",
    "Data Engineer",
    "Analytics",
    "Business Intelligence",
    "Machine Learning",
    "AI Engineer",
]

cities = [
    "Amsterdam",
    "Eindhoven",
    "Rotterdam",
    "Utrecht",
    "The Hague",
]

def search_jobs(keyword, city):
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

        response.raise_for_status()
        data = response.json().get("data", {})

        return data.get("count", 0)

    except requests.exceptions.RequestException as error:
        print(f"  {keyword}: Request failed - {error}")
        return None

    except ValueError:
        print(f"  {keyword}: Invalid JSON response")
        return None


def main():
    print("Testing YubHub job search")
    print("=" * 50)

    for city in cities:
        print(f"\n{city}")

        total = 0
        successful_requests = 0

        for keyword in keywords:
            count = search_jobs(keyword, city)

            if count is not None:
                total += count
                successful_requests += 1
                print(f"  {keyword}: {count}")

            # Short pause between requests
            time.sleep(1)

        print(f"  Total reported results: {total}")
        print(
            f"  Successful requests: "
            f"{successful_requests}/{len(keywords)}"
        )

    print("\n" + "=" * 50)
    print("YubHub test completed.")


if __name__ == "__main__":
    main()
