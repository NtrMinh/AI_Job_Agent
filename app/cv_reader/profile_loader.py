
import json
from pathlib import Path


def load_cv_profile() -> dict:
    """
    Load the structured CV profile from the JSON file.
    """

    project_folder = Path(__file__).resolve().parents[2]
    json_path = project_folder / "data" / "cv_profile.json"

    if not json_path.exists():
        raise FileNotFoundError(
            f"CV profile not found: {json_path}. "
            "Please run test_cv_reader.py first."
        )

    try:
        with open(json_path, "r", encoding="utf-8") as file:
            cv_profile = json.load(file)

        return cv_profile

    except json.JSONDecodeError as error:
        raise ValueError(
            f"CV profile contains invalid JSON: {error}"
        )


if __name__ == "__main__":
    profile = load_cv_profile()

    print("=" * 60)
    print("LOADED CV PROFILE")
    print("=" * 60)

    for section, content in profile.items():
        print(f"\n{section.upper()}:")

        if isinstance(content, dict):
            for key, value in content.items():
                print(f"  {key}: {value}")
        else:
            print(content)
