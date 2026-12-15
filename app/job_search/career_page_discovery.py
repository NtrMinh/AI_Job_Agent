
import requests
from urllib.parse import urlparse

WIKIDATA_API_URL = "https://www.wikidata.org/w/api.php"

HEADERS = {
    "User-Agent": "AIJobAgent/1.0 (personal job search project)"
}


def find_company_website(company_name: str) -> str | None:
    """
    Find a company's official website using Wikidata.
    """

    params = {
        "action": "wbsearchentities",
        "search": company_name,
        "language": "en",
        "format": "json",
        "limit": 5,
    }

    try:
        response = requests.get(
            WIKIDATA_API_URL,
            params=params,
            headers=HEADERS,
            timeout=30,
        )
        response.raise_for_status()

        results = response.json().get("search", [])

        for result in results:
            entity_id = result.get("id")

            if not entity_id:
                continue

            entity_url = (
                f"https://www.wikidata.org/wiki/Special:EntityData/"
                f"{entity_id}.json"
            )

            entity_response = requests.get(
                entity_url,
                headers=HEADERS,
                timeout=30,
            )
            entity_response.raise_for_status()

            entity_data = entity_response.json()
            entity = entity_data.get("entities", {}).get(entity_id, {})

            claims = entity.get("claims", {})
            website_claims = claims.get("P856", [])

            for claim in website_claims:
                website = (
                    claim.get("mainsnak", {})
                    .get("datavalue", {})
                    .get("value")
                )

                if website:
                    return website

    except requests.RequestException as error:
        print(f"Wikidata API error for {company_name}: {error}")

    return None


def get_website_domain(website: str) -> str:
    """
    Extract the domain from a website URL.
    """

    if not website:
        return ""

    parsed_url = urlparse(website)

    return parsed_url.netloc.lower().removeprefix("www.")
