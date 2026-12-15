from app.job_filter.filters import (
    is_relevant_title,
    is_entry_level,
    is_excluded_title,
)

print("AI Job Agent")
print("System initialized successfully.")

test_jobs = [
    "Graduate Data Scientist",
    "Junior Data Analyst",
    "Senior Data Engineer",
    "Marketing Manager",
    "Graduate Business Intelligence Analyst",
]

for job in test_jobs:
    relevant = is_relevant_title(job)
    entry_level = is_entry_level(job)
    excluded = is_excluded_title(job)

    accepted = relevant and not excluded

    print(f"\nJob: {job}")
    print(f"Relevant: {relevant}")
    print(f"Entry-level: {entry_level}")
    print(f"Excluded: {excluded}")
    print(f"Accepted: {accepted}")