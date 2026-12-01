"""
matcher.py — Step 5 in the workflow: Keyword Matcher.

Loads the skills dataset and synonym map, then figures out which
skills appear in a given piece of text — and normalizes synonyms
("JS" -> "javascript") so matching isn't thrown off by wording.
"""

import csv
import os
import re

DATASET_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "dataset")


def _load_skills() -> list:
    path = os.path.join(DATASET_DIR, "skills.csv")
    with open(path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        return [row["skill"].strip().lower() for row in reader if row["skill"].strip()]


def _load_synonyms() -> dict:
    path = os.path.join(DATASET_DIR, "synonyms.csv")
    mapping = {}
    with open(path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            mapping[row["synonym"].strip().lower()] = row["canonical_skill"].strip().lower()
    return mapping


def _load_job_titles() -> list:
    path = os.path.join(DATASET_DIR, "job_titles.csv")
    with open(path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        return [row["job_title"].strip().lower() for row in reader if row["job_title"].strip()]


SKILLS_DATASET = _load_skills()
SYNONYMS = _load_synonyms()
JOB_TITLES_DATASET = _load_job_titles()


def normalize_synonyms(text: str) -> str:
    """Replace known synonyms/abbreviations with their canonical skill name."""
    for synonym, canonical in SYNONYMS.items():
        pattern = r"(?<![a-z0-9])" + re.escape(synonym) + r"(?![a-z0-9])"
        text = re.sub(pattern, canonical, text)
    return text


def find_skills_in_text(text: str, skills_dataset: list = None) -> list:
    """Return the list of dataset skills that appear in the given (already-cleaned) text."""
    if skills_dataset is None:
        skills_dataset = SKILLS_DATASET

    text = normalize_synonyms(text)

    found = []
    for skill in skills_dataset:
        # Very short skills (like "c" or "r") need a stricter boundary —
        # otherwise "c" wrongly matches inside dotted abbreviations like
        # "b.c.a" or "m.c.a", since a period isn't a letter or digit and
        # would normally count as a valid word boundary. Longer skills
        # keep the looser boundary so "python." at the end of a sentence,
        # or "node.js" mid-sentence, still match correctly.
        if len(skill) <= 2:
            pattern = r"(?<![a-z0-9.])" + re.escape(skill) + r"(?![a-z0-9.])"
        else:
            pattern = r"(?<![a-z0-9])" + re.escape(skill) + r"(?![a-z0-9])"

        if re.search(pattern, text):
            found.append(skill)
    return found



def find_job_title_in_text(text: str) -> str:
    """
    Detect the most specific known job title in the text.
    Longer titles are checked first to avoid matching
    a shorter title inside a longer one.
    """
    text = text.lower()

    titles = sorted(
        JOB_TITLES_DATASET,
        key=len,
        reverse=True
    )

    for title in titles:
        pattern = (
            r"(?<![a-z0-9])"
            + re.escape(title)
            + r"(?![a-z0-9])"
        )

        if re.search(pattern, text):
            return title

    return None


# Related job roles are grouped into broad career families.
ROLE_FAMILIES = {
    "software_development": [
        "python developer",
        "java developer",
        "backend developer",
        "frontend developer",
        "full stack developer"
    ],

    "data": [
        "data analyst",
        "data scientist",
        "machine learning engineer",
        "business analyst"
    ],

    "cloud_devops": [
        "cloud engineer",
        "devops engineer"
    ],

    "cybersecurity": [
        "cybersecurity analyst"
    ],

    "quality_assurance": [
        "qa engineer"
    ],

    "design": [
        "ui/ux designer"
    ],

    "marketing": [
        "digital marketing specialist"
    ]
}


def calculate_role_relevance(resume_text: str, jd_text: str) -> float:
    """
    Estimate how closely the detected resume role relates
    to the target role in the job description.

    Returns a value between 0.0 and 1.0.
    """

    resume_role = find_job_title_in_text(resume_text)
    target_role = find_job_title_in_text(jd_text)

    # If either role cannot be detected, do not assume
    # that the roles are unrelated.
    if not resume_role or not target_role:
        return 0.0

    # Exact role match
    if resume_role == target_role:
        return 1.0

    # Find the career family of each role
    resume_family = None
    target_family = None

    for family, roles in ROLE_FAMILIES.items():
        if resume_role in roles:
            resume_family = family

        if target_role in roles:
            target_family = family

    # Same family means related roles.
    if resume_family and resume_family == target_family:
        return 0.5

    # Different families or unknown relationships.
    return 0.0



def match_job_titles(resume_text: str, jd_text: str) -> dict:
    """
    Figure out what role the job description is for, and whether the
    resume mentions that same title anywhere (e.g. in a summary line
    or previous job title). A resume that doesn't mention the target
    title at all is an easy, common thing to fix.
    """
    jd_title = find_job_title_in_text(jd_text)

    if jd_title is None:
        return {"target_title": None, "found_in_resume": None}

    pattern = r"(?<![a-z0-9])" + re.escape(jd_title) + r"(?![a-z0-9])"
    found_in_resume = re.search(pattern, resume_text) is not None

    return {"target_title": jd_title, "found_in_resume": found_in_resume}


def match_resume_to_job(resume_text: str, jd_text: str) -> dict:
    """
    Compare cleaned resume text against a cleaned job description.

    Returns a dict with matched_skills (present in both) and missing_skills
    (required by the JD but not found in the resume).
    """
    resume_skills = find_skills_in_text(resume_text)
    jd_skills = find_skills_in_text(jd_text)

    resume_set = set(resume_skills)
    jd_set = set(jd_skills)

    matched = sorted(resume_set & jd_set)
    missing = sorted(jd_set - resume_set)

    # If the JD didn't mention any dataset skills at all, fall back to
    # showing what the resume has, so the user still gets a useful result.
    if not matched and not jd_set:
        matched = sorted(resume_set)[:10]

    return {
        "matched_skills": matched,
        "missing_skills": missing,
        "resume_skills": sorted(resume_set),
        "jd_skills": sorted(jd_set),
    }
