
import re


DATE_PATTERN = re.compile(r"\b\d{2}/\d{4}\b")


def clean_lines(cv_text: str) -> list:
    lines = []

    for line in cv_text.splitlines():
        line = line.strip()

        if not line:
            continue

        if (
            lines
            and lines[-1].endswith("-")
            and not line.startswith(("•", "▪", "●"))
        ):
            lines[-1] = lines[-1][:-1] + line
        else:
            lines.append(line)

    return lines


def is_bullet(line: str) -> bool:
    return bool(re.match(r"^[•\-▪●]\s*", line))


def clean_bullet(line: str) -> str:
    return re.sub(r"^[•\-▪●]\s*[-•▪●]?\s*", "", line).strip()


def split_sections(lines: list) -> dict:
    sections = {
        "about": [],
        "education": [],
        "experience": [],
        "research": [],
        "projects": [],
        "skills": []
    }

    section_names = {
        "about": "about",
        "education": "education",
        "experience": "experience",
        "research": "research",
        "projects": "projects",
        "skills & interests": "skills"
    }

    current_section = None

    for line in lines:
        heading = line.lower().strip()

        if heading in section_names:
            current_section = section_names[heading]
            continue

        if current_section:
            sections[current_section].append(line)

    return sections


def extract_bullets(lines: list) -> list:
    bullets = []

    for line in lines:
        if is_bullet(line):
            bullets.append(clean_bullet(line))
        elif bullets:
            bullets[-1] += " " + line

    return bullets


def parse_education(lines: list) -> list:
    if not lines:
        return []

    education = {
        "institution": lines[0],
        "location": "",
        "degree": "",
        "duration": "",
        "coursework": []
    }

    for line in lines[1:]:

        if "netherlands" in line.lower():
            education["location"] = line

        elif DATE_PATTERN.search(line):
            education["duration"] = line

        elif line.lower().startswith("relevant coursework:"):
            coursework = line.split(":", 1)[1]
            education["coursework"].extend([
                item.strip() for item in coursework.split(",")
                if item.strip()
            ])

        elif education["coursework"]:
            education["coursework"].extend([
                item.strip() for item in line.split(",")
                if item.strip()
            ])

        elif not education["degree"]:
            education["degree"] = line

    return [education]


def parse_experience(lines: list) -> list:
    if not lines:
        return []

    return [{
        "company": lines[0],
        "location": lines[1] if len(lines) > 1 else "",
        "position": lines[2] if len(lines) > 2 else "",
        "duration": lines[3] if len(lines) > 3 else "",
        "responsibilities": extract_bullets(lines)
    }]


def parse_research(lines: list) -> list:
    if not lines:
        return []

    title_parts = []

    for line in lines:
        if is_bullet(line):
            break

        if line.lower() == "first author":
            continue

        if "vietnam" in line.lower() or "hanoi" in line.lower():
            continue

        if DATE_PATTERN.search(line):
            continue

        title_parts.append(line)

    return [{
        "title": " ".join(title_parts),
        "location": next(
            (line for line in lines
             if "vietnam" in line.lower() or "hanoi" in line.lower()),
            ""
        ),
        "role": "First Author" if any(
            line.lower() == "first author" for line in lines
        ) else "",
        "duration": next(
            (line for line in lines if DATE_PATTERN.search(line)), ""
        ),
        "responsibilities": extract_bullets(lines)
    }]


def looks_like_project_header(lines: list, index: int) -> bool:
    if index + 1 >= len(lines) or is_bullet(lines[index]):
        return False

    for next_line in lines[index + 1:index + 4]:
        if DATE_PATTERN.search(next_line):
            return True

    return False


def parse_project_header(header_lines: list) -> dict:
    project = {
        "title": "",
        "location": "",
        "role": "",
        "duration": "",
        "description": []
    }

    title_parts = []

    for line in header_lines:

        if DATE_PATTERN.search(line):
            project["duration"] = line
            continue

        lower_line = line.lower()

        if "eindhoven, netherlands" in lower_line:
            project["location"] = "Eindhoven, Netherlands"

            title_part = re.sub(
                r"\s*Eindhoven,\s*Netherlands\s*",
                "",
                line,
                flags=re.IGNORECASE
            ).strip()

            if title_part:
                title_parts.append(title_part)

        elif "netherlands" in lower_line:
            project["location"] = line

        elif any(word in lower_line for word in [
            "thesis",
            "technical lead",
            "product developer"
        ]):
            project["role"] = line

        else:
            title_parts.append(line)

    project["title"] = " ".join(title_parts).strip()

    return project


def parse_projects(lines: list) -> list:
    projects = []
    header_lines = []
    current_project = None
    description_started = False

    for index, line in enumerate(lines):

        if (
            not is_bullet(line)
            and description_started
            and looks_like_project_header(lines, index)
        ):
            if current_project:
                projects.append(current_project)

            header_lines = [line]
            current_project = None
            description_started = False
            continue

        if not description_started:
            header_lines.append(line)

            if DATE_PATTERN.search(line):
                current_project = parse_project_header(header_lines)
                header_lines = []
                description_started = True

            continue

        if current_project:
            if is_bullet(line):
                current_project["description"].append(clean_bullet(line))
            elif current_project["description"]:
                current_project["description"][-1] += " " + line

    if current_project:
        projects.append(current_project)

    return projects


def parse_skills(lines: list) -> dict:
    skills = {
        "programming_and_database": [],
        "data_and_analytics": [],
        "visualization": [],
        "languages": []
    }

    for line in lines:
        if ":" not in line:
            continue

        key, value = line.split(":", 1)

        key = key.strip().lower()
        key = key.replace("&", "and").replace(" ", "_")

        separator = "|" if key == "languages" else ","

        items = [
            item.strip() for item in value.split(separator)
            if item.strip()
        ]

        if key in skills:
            skills[key] = items

    return skills


def parse_cv(cv_text: str) -> dict:
    profile = {
        "personal_info": {},
        "about": "",
        "education": [],
        "experience": [],
        "research": [],
        "projects": [],
        "skills": {}
    }

    if not cv_text or not cv_text.strip():
        return profile

    lines = clean_lines(cv_text)
    sections = split_sections(lines)

    profile["about"] = " ".join(sections["about"])
    profile["education"] = parse_education(sections["education"])
    profile["experience"] = parse_experience(sections["experience"])
    profile["research"] = parse_research(sections["research"])
    profile["projects"] = parse_projects(sections["projects"])
    profile["skills"] = parse_skills(sections["skills"])

    return profile
