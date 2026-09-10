from pathlib import Path
import joblib
import pandas as pd


# Project root
BASE_DIR = Path(__file__).resolve().parents[2]

MODEL_PATH = BASE_DIR / "backend" / "model" / "ats_model.pkl"


# Load trained model
saved_data = joblib.load(MODEL_PATH)

model = saved_data["model"]
features = saved_data["features"]

print("=" * 60)
print("ResumeLens - Trained Model Test")
print("=" * 60)

print("\nModel loaded successfully!")
print("\nFeatures expected by model:")

for feature in features:
    print(" -", feature)


# Example feature values
sample = pd.DataFrame([{
    "tfidf_similarity": 0.78,
    "skill_match_percentage": 75,
    "keyword_match_percentage": 80,
    "matched_skill_count": 6,
    "missing_skill_count": 2,
    "job_title_match": 1,
    "resume_word_count": 550,
    "contact_info_present": 1,
    "education_section_present": 1,
    "experience_section_present": 1,
    "projects_section_present": 1,
    "achievements_present": 1,
    "resume_quality_score": 85
}])

# Make prediction
prediction = model.predict(sample[features])[0]

# Keep score between 0 and 100
prediction = max(0, min(100, prediction))

print("\nSample Resume/JD Prediction:")
print(f"Predicted ATS Score: {prediction:.2f}/100")

print("\n" + "=" * 60)
print("Model test completed successfully!")
print("=" * 60)