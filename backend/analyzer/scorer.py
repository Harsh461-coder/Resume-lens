"""
scorer.py — ATS Scoring

Uses TF-IDF similarity for text matching and the trained Random Forest
model for the final ATS score.
"""

import os
import joblib
import pandas as pd

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


# Path to trained Random Forest model
MODEL_PATH = os.path.join(
    os.path.dirname(os.path.dirname(__file__)),
    "model",
    "ats_model.pkl"
)


def calculate_ats_score(resume_text: str, jd_text: str) -> float:
    """
    Calculate TF-IDF similarity between resume and job description.
    Returns a score from 0 to 100.
    """

    documents = [resume_text, jd_text]

    if not documents[0] or not documents[1]:
        return 0.0

    vectorizer = TfidfVectorizer(stop_words="english")

    try:
        tfidf_matrix = vectorizer.fit_transform(documents)
    except ValueError:
        return 0.0

    similarity = cosine_similarity(
        tfidf_matrix[0:1],
        tfidf_matrix[1:2]
    )[0][0]

    return round(float(similarity) * 100, 2)


def calculate_skill_match_score(matched_skills: list, jd_skills: list) -> float:
    """
    Calculate percentage of required JD skills found in the resume.
    """

    if not jd_skills:
        return 0.0

    return round(
        (len(matched_skills) / len(jd_skills)) * 100,
        2
    )


def calculate_keyword_match_percentage(resume_text: str, jd_text: str) -> float:
    """
    Calculate percentage of important words from the job description
    that are also present in the resume.

    This is different from TF-IDF similarity.
    """

    if not resume_text or not jd_text:
        return 0.0

    resume_words = set(resume_text.lower().split())
    jd_words = set(jd_text.lower().split())

    if not jd_words:
        return 0.0

    matched_words = resume_words.intersection(jd_words)

    return round(
        (len(matched_words) / len(jd_words)) * 100,
        2
    )


def predict_ats_score(features: dict) -> float:
    """
    Use the trained Random Forest model to predict the final ATS score.
    """

    if not os.path.exists(MODEL_PATH):
        raise FileNotFoundError(
            f"Trained model not found at: {MODEL_PATH}"
        )

    model_data = joblib.load(MODEL_PATH)

    model = model_data["model"]
    expected_features = model_data["features"]

    # Create DataFrame using the exact feature order
    feature_values = {
        feature: features.get(feature, 0)
        for feature in expected_features
    }

    input_data = pd.DataFrame(
        [[feature_values[feature] for feature in expected_features]],
        columns=expected_features
    )

    prediction = model.predict(input_data)[0]

    # Keep score between 0 and 100
    prediction = max(0, min(100, float(prediction)))

    return round(prediction, 2)


def get_verdict(score: float) -> str:
    """
    Convert ATS score into a simple verdict.
    """

    if score >= 80:
        return "Excellent Match"

    if score >= 50:
        return "Good Match"

    return "Needs Improvement"