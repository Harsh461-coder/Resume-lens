"""
analyzer.py — Main Analyzer

Complete ResumeLens analysis pipeline:

PDF Parser
    ↓
Text Cleaner
    ↓
Skill Matcher
    ↓
TF-IDF + Keyword Analysis
    ↓
Resume Quality Analysis
    ↓
Random Forest ATS Prediction
    ↓
Suggestions
"""

from .parser import extract_text_from_pdf
from .cleaner import clean_text
from .matcher import (
    match_resume_to_job,
    match_job_titles,
    calculate_role_relevance
)
from .scorer import (
    calculate_ats_score,
    calculate_skill_match_score,
    calculate_keyword_match_percentage,
    predict_ats_score,
    get_verdict
)

from .suggestion import generate_suggestions
from . import quality


def analyze_resume(
    file_stream,
    job_description: str,
    resume_filename: str = "resume.pdf"
) -> dict:

    # ---------------------------------------------------------
    # Step 1: Extract PDF text
    # ---------------------------------------------------------

    raw_resume_text = extract_text_from_pdf(file_stream)

    if not raw_resume_text:
        raise ValueError("Could not extract text from the uploaded resume.")

    # ---------------------------------------------------------
    # Step 2: Clean text
    # ---------------------------------------------------------

    resume_text = clean_text(raw_resume_text)
    jd_text = clean_text(job_description)

    # ---------------------------------------------------------
    # Step 3: Match skills
    # ---------------------------------------------------------

    match_result = match_resume_to_job(
        resume_text,
        jd_text
    )

    job_title_match = match_job_titles(
        resume_text,
        jd_text
    )
    role_relevance = calculate_role_relevance(
    resume_text,
    jd_text
)

    # ---------------------------------------------------------
    # Step 4: Calculate basic scores
    # ---------------------------------------------------------

    # TF-IDF similarity
    tfidf_similarity = calculate_ats_score(
        resume_text,
        jd_text
    )

    # Skill match percentage
    skill_match_percentage = calculate_skill_match_score(
        match_result["matched_skills"],
        match_result["jd_skills"]
    )

    # Keyword match percentage
    keyword_match_percentage = calculate_keyword_match_percentage(
        resume_text,
        jd_text
    )

    # ---------------------------------------------------------
    # Step 5: Resume quality checks
    # ---------------------------------------------------------

    word_count = quality.get_word_count(
        raw_resume_text
    )

    quality_checks = {
        "contact_info": quality.check_contact_info(
            raw_resume_text
        ),

        "has_quantifiable_achievements":
            quality.check_quantifiable_achievements(
                raw_resume_text
            ),

        "word_count": word_count,

        "length_check":
            quality.check_resume_length(
                word_count
            ),

        "job_title_match": job_title_match,
    }

    # Existing quality score
    quality_score = quality.calculate_quality_score(
        quality_checks
    )

    # ---------------------------------------------------------
    # Step 6: Check resume sections
    # ---------------------------------------------------------

    section_checks = quality.check_section_presence(
        raw_resume_text
    )

    quality_checks.update(section_checks)

    # ---------------------------------------------------------
    # Step 7: Prepare Random Forest features
    # ---------------------------------------------------------

    job_title_found = 0

    if job_title_match.get("found_in_resume"):
        job_title_found = 1

    features = {
        "tfidf_similarity":
            tfidf_similarity,

        "skill_match_percentage":
            skill_match_percentage,

        "keyword_match_percentage":
            keyword_match_percentage,

        "matched_skill_count":
            len(match_result["matched_skills"]),

        "missing_skill_count":
            len(match_result["missing_skills"]),

        "job_title_match":
            job_title_found,

        "role_relevance":
        role_relevance,

        "resume_word_count":
            word_count,

        "contact_info_present":
            int(
                quality_checks["contact_info"]["has_email"]
                or
                quality_checks["contact_info"]["has_phone"]
            ),

        "education_section_present":
            int(
                section_checks["education_section_present"]
            ),

        "experience_section_present":
            int(
                section_checks["experience_section_present"]
            ),

        "projects_section_present":
            int(
                section_checks["projects_section_present"]
            ),

        "achievements_present":
            int(
                section_checks["achievements_present"]
            ),

        "resume_quality_score":
            quality_score,
    }

    # ---------------------------------------------------------
    # Step 8: Random Forest prediction
    # ---------------------------------------------------------

    ats_score = predict_ats_score(
        features
    )

    verdict = get_verdict(
        ats_score
    )

    # ---------------------------------------------------------
    # Step 9: Keep score details visible
    # ---------------------------------------------------------

    quality_checks["quality_score"] = quality_score

    quality_checks["tfidf_similarity"] = tfidf_similarity

    quality_checks["keyword_match_percentage"] = (
        keyword_match_percentage
    )

    # ---------------------------------------------------------
    # Step 10: Generate suggestions
    # ---------------------------------------------------------

    suggestions = generate_suggestions(
        match_result["missing_skills"],
        ats_score,
        resume_text,
        quality_checks
    )

    # ---------------------------------------------------------
    # Step 11: Return final result
    # ---------------------------------------------------------

    return {
        "resume_filename": resume_filename,

        "match_score": ats_score,

        "skill_match_score":
            skill_match_percentage,

        "verdict": verdict,

        "matched_skills":
            match_result["matched_skills"],

        "missing_skills":
            match_result["missing_skills"],

        "suggestions": suggestions,

        "quality_checks": quality_checks,
    }
