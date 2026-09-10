import pandas as pd
import joblib
from pathlib import Path

from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score


# ============================================================
# PATHS
# ============================================================

# Project root
BASE_DIR = Path(__file__).resolve().parents[2]

# Dataset
DATASET_PATH = BASE_DIR / "backend" / "dataset" / "training_data.csv"

# Model output folder
MODEL_DIR = BASE_DIR / "backend" / "model"
MODEL_DIR.mkdir(parents=True, exist_ok=True)

# Saved model
MODEL_PATH = MODEL_DIR / "ats_model.pkl"


# ============================================================
# LOAD DATASET
# ============================================================

print("=" * 60)
print("ResumeLens - Random Forest Training")
print("=" * 60)

print("\nLoading dataset...")

data = pd.read_csv(DATASET_PATH)

print(f"Dataset loaded successfully.")
print(f"Total rows: {len(data)}")


# ============================================================
# CHECK REQUIRED COLUMNS
# ============================================================

features = [
    "tfidf_similarity",
    "skill_match_percentage",
    "keyword_match_percentage",
    "matched_skill_count",
    "missing_skill_count",
    "job_title_match",
    "resume_word_count",
    "contact_info_present",
    "education_section_present",
    "experience_section_present",
    "projects_section_present",
    "achievements_present",
    "resume_quality_score"
]

target = "target_ats_score"


required_columns = features + [target]

missing_columns = [
    column for column in required_columns
    if column not in data.columns
]

if missing_columns:
    print("\nERROR: The following columns are missing:")
    for column in missing_columns:
        print(f" - {column}")

    raise SystemExit(1)


# ============================================================
# CLEAN DATA
# ============================================================

print("\nChecking data...")

# Convert feature columns to numeric
for column in features + [target]:
    data[column] = pd.to_numeric(
        data[column],
        errors="coerce"
    )

# Remove rows with missing values
before = len(data)

data = data.dropna(
    subset=required_columns
)

after = len(data)

print(f"Rows before cleaning: {before}")
print(f"Rows after cleaning:  {after}")

if len(data) < 20:
    raise ValueError(
        "Not enough valid training data."
    )


# ============================================================
# INPUT AND TARGET
# ============================================================

X = data[features]
y = data[target]

print("\nFeatures used by Random Forest:")

for feature in features:
    print(f" - {feature}")

print(f"\nTarget variable: {target}")


# ============================================================
# TRAIN / TEST SPLIT
# ============================================================

print("\nSplitting dataset...")

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42
)

print(f"Training samples: {len(X_train)}")
print(f"Testing samples:  {len(X_test)}")


# ============================================================
# RANDOM FOREST MODEL
# ============================================================

print("\nTraining Random Forest...")

model = RandomForestRegressor(
    n_estimators=200,
    max_depth=None,
    min_samples_split=2,
    min_samples_leaf=1,
    random_state=42,
    n_jobs=-1
)

model.fit(X_train, y_train)

print("Model training completed.")


# ============================================================
# PREDICTION
# ============================================================

print("\nEvaluating model...")

y_pred = model.predict(X_test)

# Keep predictions between 0 and 100
y_pred = y_pred.clip(0, 100)


# ============================================================
# EVALUATION METRICS
# ============================================================

mae = mean_absolute_error(y_test, y_pred)

rmse = mean_squared_error(y_test, y_pred) ** 0.5

r2 = r2_score(y_test, y_pred)


# ------------------------------------------------------------
# Percentage of predictions within ±5 ATS points
# ------------------------------------------------------------

difference = abs(y_test.values - y_pred)

within_5 = (difference <= 5).mean() * 100


# ------------------------------------------------------------
# Percentage of predictions within ±10 ATS points
# ------------------------------------------------------------

within_10 = (difference <= 10).mean() * 100


print("\n" + "=" * 60)
print("MODEL PERFORMANCE")
print("=" * 60)

print(f"MAE                    : {mae:.2f} points")
print(f"RMSE                   : {rmse:.2f} points")
print(f"R² Score               : {r2:.4f}")
print(f"Within ±5 points       : {within_5:.2f}%")
print(f"Within ±10 points      : {within_10:.2f}%")

print("=" * 60)


print("\n" + "=" * 60)
print("MODEL PERFORMANCE")
print("=" * 60)

print(f"MAE  : {mae:.2f}")
print(f"RMSE : {rmse:.2f}")
print(f"R²   : {r2:.4f}")

print("=" * 60)


# ============================================================
# FEATURE IMPORTANCE
# ============================================================

print("\nFeature Importance:")
print("-" * 50)

importance = pd.DataFrame({
    "feature": features,
    "importance": model.feature_importances_
})

importance = importance.sort_values(
    by="importance",
    ascending=False
)

for _, row in importance.iterrows():
    print(
        f"{row['feature']:35} "
        f"{row['importance']:.4f}"
    )


# ============================================================
# SAVE MODEL
# ============================================================

joblib.dump(
    {
        "model": model,
        "features": features
    },
    MODEL_PATH
)

print("\nModel saved successfully!")

print(f"Location:")
print(MODEL_PATH)

print("\nTraining completed successfully.")