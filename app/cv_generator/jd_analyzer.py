
import re


TECHNICAL_SKILLS = [
    "Python",
    "SQL",
    "R",
    "MATLAB",
    "Power BI",
    "Tableau",
    "Excel",
    "Machine Learning",
    "Deep Learning",
    "Artificial Intelligence",
    "Statistics",
    "Predictive Modelling",
    "Predictive Modeling",
    "Data Visualization",
    "Data Visualisation",
    "Data Analysis",
    "Data Analytics",
    "Data Engineering",
    "Data Transformation",
    "Data Cleaning",
    "ETL",
    "Data Warehousing",
    "Oracle",
    "Git",
    "PyTorch",
    "TensorFlow",
    "Scikit-learn",
    "Pandas",
    "NumPy",
    "Azure",
    "AWS",
    "Google Cloud",
    "Databricks",
    "Spark",
    "Snowflake",
    "dbt",
    "Airflow",
]


EXPERIENCE_PATTERNS = [
    r"\d+\+?\s*(?:years?|yrs?)\s+of\s+(?:relevant\s+|professional\s+)?experience",
    r"minimum\s+of\s+\d+\s*(?:years?|yrs?)",
    r"at\s+least\s+\d+\s*(?:years?|yrs?)",
    r"\d+\s*-\s*\d+\s*(?:years?|yrs?)\s+of\s+experience",
    r"no\s+experience\s+required",
    r"recent\s+graduate",
    r"entry.level",
    r"graduate",
    r"junior",
]


EDUCATION_KEYWORDS = [
    "bachelor",
    "master",
    "phd",
    "degree",
    "computer science",
    "data science",
    "statistics",
    "mathematics",
    "engineering",
    "econometrics",
]


RESPONSIBILITY_KEYWORDS = [
    "analyze",
    "develop",
    "build",
    "create",
    "maintain",
    "manage",
    "design",
    "implement",
    "monitor",
    "report",
    "visualize",
    "dashboard",
    "forecast",
    "optimize",
    "automate",
    "collaborate",
    "communicate",
    "present",
    "investigate",
    "evaluate",
    "support",
]


# Map different English forms to one canonical form.
WORD_ALIASES = {
    # Analyze / Analyse
    "analyse": "analyze",
    "analysed": "analyze",
    "analyzed": "analyze",
    "analysing": "analyze",
    "analyzing": "analyze",
    "analysis": "analyze",
    "analyses": "analyze",
    "analytical": "analyze",

    # Visualize / Visualise
    "visualise": "visualize",
    "visualised": "visualize",
    "visualising": "visualize",
    "visualization": "visualize",
    "visualisation": "visualize",
    "visualizations": "visualize",
    "visualisations": "visualize",

    # Develop
    "developed": "develop",
    "developing": "develop",

    # Build
    "built": "build",
    "building": "build",

    # Create
    "created": "create",
    "creating": "create",

    # Present
    "presented": "present",
    "presenting": "present",
    "presentation": "present",
    "presentations": "present",

    # Communicate
    "communicated": "communicate",
    "communicating": "communicate",
    "communication": "communicate",
    "communications": "communicate",

    # Optimize / Optimise
    "optimise": "optimize",
    "optimised": "optimize",
    "optimising": "optimize",
    "optimized": "optimize",
    "optimizing": "optimize",
    "optimisation": "optimize",
    "optimization": "optimize",

    # Model / Modelling
    "modelling": "model",
    "modeling": "model",
    "modelled": "model",
    "modeled": "model",

    # Other common forms
    "forecasted": "forecast",
    "forecasting": "forecast",
    "automated": "automate",
    "automating": "automate",
    "implemented": "implement",
    "implementing": "implement",
    "managed": "manage",
    "managing": "manage",
    "designed": "design",
    "designing": "design",
    "maintained": "maintain",
    "maintaining": "maintain",
    "reported": "report",
    "reporting": "report",
    "evaluated": "evaluate",
    "evaluating": "evaluate",
    "investigated": "investigate",
    "investigating": "investigate",
    "supported": "support",
    "supporting": "support",
    "collaborated": "collaborate",
    "collaborating": "collaborate",
}


def normalize_word(word: str) -> str:
    """
    Convert common English word variations into canonical forms.
    """

    word = word.lower().strip()

    return WORD_ALIASES.get(word, word)


def normalize_text(text: str) -> str:
    """
    Normalize text word by word for more reliable matching.
    """

    words = re.findall(r"[a-zA-Z0-9+#.]+", text.lower())

    normalized_words = [
        normalize_word(word)
        for word in words
    ]

    return " ".join(normalized_words)


def clean_jd_text(jd_text: str) -> str:
    """
    Normalize whitespace in the job description.
    """

    return re.sub(r"\s+", " ", jd_text).strip()


def extract_technical_skills(jd_text: str) -> list:
    """
    Identify technical skills mentioned in the JD.
    """

    text = normalize_text(jd_text)
    found_skills = []

    for skill in TECHNICAL_SKILLS:
        normalized_skill = normalize_text(skill)

        pattern = (
            r"(?<!\w)"
            + re.escape(normalized_skill)
            + r"(?!\w)"
        )

        if re.search(pattern, text):
            found_skills.append(skill)

    return found_skills


def extract_experience_requirements(jd_text: str) -> list:
    """
    Extract experience-related phrases from the JD.
    """

    text = jd_text.lower()
    requirements = []

    for pattern in EXPERIENCE_PATTERNS:
        matches = re.findall(pattern, text)

        for match in matches:
            if isinstance(match, tuple):
                match = " ".join(match)

            if match not in requirements:
                requirements.append(match)

    return requirements


def extract_education_requirements(jd_text: str) -> list:
    """
    Identify education-related keywords.
    """

    text = jd_text.lower()
    found = []

    for keyword in EDUCATION_KEYWORDS:
        if keyword in text:
            found.append(keyword)

    return found


def extract_responsibilities(jd_text: str) -> list:
    """
    Identify responsibility-related keywords.
    """

    text = normalize_text(jd_text)
    found = []

    for keyword in RESPONSIBILITY_KEYWORDS:
        normalized_keyword = normalize_text(keyword)

        pattern = (
            r"(?<!\w)"
            + re.escape(normalized_keyword)
            + r"(?!\w)"
        )

        if re.search(pattern, text):
            found.append(keyword)

    return found


def analyze_job_description(jd_text: str) -> dict:
    """
    Analyze a job description and return structured requirements.
    """

    if not jd_text or not jd_text.strip():
        raise ValueError("Job description cannot be empty.")

    cleaned_text = clean_jd_text(jd_text)

    return {
        "technical_skills": extract_technical_skills(cleaned_text),
        "experience_requirements": extract_experience_requirements(cleaned_text),
        "education_requirements": extract_education_requirements(cleaned_text),
        "responsibilities": extract_responsibilities(cleaned_text),
        "original_jd": cleaned_text
    }


if __name__ == "__main__":

    sample_jd = """
    Junior Data Analyst

    Requirements:
    - Strong SQL and Python skills.
    - Experience with data analysis and visualization.
    - Knowledge of Power BI.
    - Ability to communicate analytical findings.

    Responsibilities:
    - Develop dashboards.
    - Analyze business data.
    - Present insights to stakeholders.

    Bachelor's degree in Data Science or related field.
    0-2 years of experience.
    """

    result = analyze_job_description(sample_jd)

    print("=" * 60)
    print("JOB DESCRIPTION ANALYSIS")
    print("=" * 60)

    for section, content in result.items():
        print(f"\n{section.upper()}:")
        print(content)
