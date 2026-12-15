
from app.job_search.career_page_discovery import find_company_website
from app.job_search.career_page_parser import find_career_pages
from app.job_search.platform_detector import detect_platforms


def discover_company_career_info(company_name: str) -> dict:
    """
    Discover a company's official website, career pages,
    and recruitment platforms.
    """

    website = find_company_website(company_name)

    if not website:
        return {
            "company_name": company_name,
            "website": None,
            "career_pages": [],
            "platforms": {},
        }

    career_pages = find_career_pages(website)
    platforms = detect_platforms(career_pages)

    return {
        "company_name": company_name,
        "website": website,
        "career_pages": career_pages,
        "platforms": platforms,
    }


def main():
    companies = [
        "Airwallex",
        "OpenAI",
        "Keylane",
    ]

    for company_name in companies:
        result = discover_company_career_info(company_name)

        print(f"\nCompany: {result['company_name']}")
        print(f"Website: {result['website']}")
        print(f"Career pages: {result['career_pages']}")
        print(f"Platforms: {result['platforms']}")


if __name__ == "__main__":
    main()
