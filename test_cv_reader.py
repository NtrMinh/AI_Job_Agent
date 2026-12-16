
import json
from pathlib import Path

from app.cv_reader.pdf_reader import extract_text_from_pdf
from app.cv_reader.cv_parser import parse_cv


# Path to your CV
pdf_path = r"C:\Users\20232122\Documents\App_việc\SendCloud_Minh_Nguyen_CV.pdf"

# Output path
project_folder = Path(__file__).resolve().parent
json_path = project_folder / "data" / "cv_profile.json"


# Step 1: Extract text from PDF
print("Reading CV...")

cv_text = extract_text_from_pdf(pdf_path)

if not cv_text:
    print("Could not extract text from CV.")
    raise SystemExit


# Step 2: Parse CV into structured data
print("Parsing CV...")

cv_profile = parse_cv(cv_text)


# Step 3: Exclude personal contact information
cv_profile.pop("personal_info", None)


# Step 4: Save profile as JSON
json_path.parent.mkdir(parents=True, exist_ok=True)

with open(json_path, "w", encoding="utf-8") as file:
    json.dump(
        cv_profile,
        file,
        ensure_ascii=False,
        indent=4
    )


# Step 5: Display results
print("\n" + "=" * 60)
print("STRUCTURED CV PROFILE")
print("=" * 60)

for section, content in cv_profile.items():
    print(f"\n{section.upper()}:")

    if isinstance(content, dict):
        for key, value in content.items():
            print(f"  {key}: {value}")
    else:
        print(content)


print("\n" + "=" * 60)
print("CV PROFILE SAVED SUCCESSFULLY")
print(f"Location: {json_path}")
print("=" * 60)
