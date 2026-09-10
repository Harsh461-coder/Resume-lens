"""
quality.py — Resume Quality Checks.

These checks look at the resume on its own (not compared against a job
description) and catch things that hurt a resume with almost any ATS
or recruiter: missing contact details, no measurable achievements, or
a resume that's clearly too short or too long.

Runs on the RAW extracted text (before cleaner.py strips punctuation),
since things like "@" in an email and "%" in "increased sales by 20%"
matter here and cleaner.py deliberately removes them for matching.
"""

import re


def check_contact_info(raw_text: str) -> dict:
    """Look for an email address and a phone number in the resume."""
    email_pattern = r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}"
    has_email = re.search(email_pattern, raw_text) is not None

    # Phone numbers get written in too many different ways to match with one
    # rigid pattern (e.g. "+91 98765 43210" vs "(123) 456-7890" vs "9876543210").
    # Instead, grab any run of digits/spaces/dashes/parentheses at least 9
    # characters long, then strip the separators and just count the digits —
    # a real phone number will have 10-13 digits once the punctuation is gone.
    candidates = re.findall(r"[\d][\d\s\-\(\)]{7,}\d", raw_text)
    has_phone = any(10 <= len(re.sub(r"\D", "", candidate)) <= 13 for candidate in candidates)

    return {"has_email": has_email, "has_phone": has_phone}


def check_quantifiable_achievements(raw_text: str) -> bool:
    """
    Does the resume include any numbers that look like measurable results?
    e.g. "increased sales by 20%", "led a team of 5", "reduced load time by 2s"
    This is one of the most common pieces of real resume advice, so it's
    worth flagging when a resume is all descriptions and no numbers.
    """
    number_pattern = r"\d+(\.\d+)?\s?(%|percent|x|\+)?"
    matches = re.findall(number_pattern, raw_text)
    # A couple of stray numbers (like a phone number or a year) shouldn't count,
    # so we only call it "quantified" once there are a few numeric mentions.
    return len(matches) >= 3


def get_word_count(raw_text: str) -> int:
    return len(raw_text.split())


def check_resume_length(word_count: int) -> dict:
    """
    A very short resume usually means missing detail; a very long one is
    often hard for both ATS and recruiters to skim. These thresholds are
    rough guides for a single-page resume, not a strict rule.
    """
    if word_count < 150:
        return {"status": "too_short", "message": "Your resume looks quite short — consider adding more detail to your experience and projects."}
    if word_count > 1000:
        return {"status": "too_long", "message": "Your resume is quite long — for most roles, keeping it to one page (or two at most) reads better."}
    return {"status": "good", "message": "Your resume length looks reasonable."}


def calculate_quality_score(quality_checks: dict) -> float:
    """
    Turn the individual pass/fail checks above into a single 0-100 score,
    so "resume quality" can be blended into the overall ATS score instead
    of only being shown as a separate checklist. Each of the 4 checks is
    worth an equal 25 points.
    """
    points = 0

    if quality_checks["contact_info"]["has_email"]:
        points += 25
    if quality_checks["contact_info"]["has_phone"]:
        points += 25
    if quality_checks["has_quantifiable_achievements"]:
        points += 25
    if quality_checks["length_check"]["status"] == "good":
        points += 25

    return float(points)

def check_section_presence(raw_text: str) -> dict:
    """
    Check whether important resume sections are present.
    """

    text = raw_text.lower()

    return {
        "education_section_present": bool(
            re.search(r"\b(education|academic|qualification)\b", text)
        ),

        "experience_section_present": bool(
            re.search(
                r"\b(experience|work experience|employment|professional experience)\b",
                text
            )
        ),

        "projects_section_present": bool(
            re.search(r"\b(projects|personal projects|academic projects)\b", text)
        ),

        "achievements_present": bool(
            re.search(
                r"\b(achievements|accomplishments|awards|honors|certifications)\b",
                text
            )
        ),
    }