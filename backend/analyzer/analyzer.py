"""
analyzer.py — Main Analyzer (Pipeline).

Orchestrates the full workflow: PDF Parser -> Text Cleaner -> Keyword
Matcher -> ATS Scorer -> Quality Checks -> Suggestions. This is the
single entry point app.py calls; it doesn't do any of the work itself,
just wires the modules together in order.
"""

from .parser import extract_text_from_pdf
from .cleaner import clean_text
from .matcher import match_resume_to_job, match_job_titles
from .scorer import calculate_ats_score, calculate_skill_match_score, get_verdict
from .suggestion import generate_suggestions
from . import quality


def analyze_resume(file_stream, job_description: str, resume_filename: str = "resume.pdf") -> dict:
    """
    Run the full analysis pipeline on an uploaded resume PDF against a
    job description, and return a single results dict ready to be sent
    to the frontend as JSON.
    """
    # Step 3: Parser
    raw_resume_text = extract_text_from_pdf(file_stream)

    # Step 4: Cleaner
    resume_text = clean_text(raw_resume_text)
    jd_text = clean_text(job_description)

    # Step 5: Matcher
    match_result = match_resume_to_job(resume_text, jd_text)
    job_title_match = match_job_titles(resume_text, jd_text)

    # Step 6: Scorer
    keyword_match_score = calculate_ats_score(resume_text, jd_text)
    skill_score = calculate_skill_match_score(
        match_result["matched_skills"], match_result["jd_skills"]
    )

    # Quality checks — these run on the RAW (uncleaned) text, since email
    # addresses, phone numbers, and "%" symbols get stripped by the cleaner
    word_count = quality.get_word_count(raw_resume_text)
    quality_checks = {
        "contact_info": quality.check_contact_info(raw_resume_text),
        "has_quantifiable_achievements": quality.check_quantifiable_achievements(raw_resume_text),
        "word_count": word_count,
        "length_check": quality.check_resume_length(word_count),
        "job_title_match": job_title_match,
    }
    quality_score = quality.calculate_quality_score(quality_checks)

    # The final "ATS Score" applicants see isn't just keyword overlap — a
    # resume with perfect keywords but no contact info or achievements
    # would still get rejected in practice. So the headline score blends
    # keyword match (70%, the bigger factor) with resume quality (30%).
    ats_score = round((keyword_match_score * 0.7) + (quality_score * 0.3), 2)
    verdict = get_verdict(ats_score)

    # Keep the two ingredient scores visible too, so the breakdown is
    # transparent instead of the final number feeling like a black box.
    quality_checks["quality_score"] = quality_score
    quality_checks["keyword_match_score"] = keyword_match_score

    # Step 7: Suggestions
    suggestions = generate_suggestions(
        match_result["missing_skills"], ats_score, resume_text, quality_checks
    )

    return {
        "resume_filename": resume_filename,
        "match_score": ats_score,
        "skill_match_score": skill_score,
        "verdict": verdict,
        # Note: matcher.py already has its own fallback for when the JD text
        # has no detectable skills at all (falls back to showing the resume's
        # own top skills). We don't re-apply a broader fallback here, because
        # that would misleadingly show irrelevant resume skills as "matched"
        # even when the JD had real skills and there was genuinely zero overlap
        # (e.g. a backend resume against a graphic design job).
        "matched_skills": match_result["matched_skills"],
        "missing_skills": match_result["missing_skills"],
        "suggestions": suggestions,
        "quality_checks": quality_checks,
    }
