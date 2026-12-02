
from backend.analyzer.matcher import calculate_role_relevance

test_cases = [
    (
        "Python Developer",
        "We are hiring a Python Developer."
    ),
    (
        "Data Analyst",
        "We are hiring a Python Developer."
    ),
    (
        "Java Developer",
        "We are hiring a Python Developer."
    ),
    (
        "Full Stack Developer",
        "We are hiring a Backend Developer."
    ),
    (
        "Data Scientist",
        "We are hiring a Machine Learning Engineer."
    ),
    (
        "UI/UX Designer",
        "We are hiring a Data Scientist."
    ),
    (
        "DevOps Engineer",
        "We are hiring a Cloud Engineer."
    )
]

print("\nRESUMELENS ROLE MATCHING TEST")
print("=" * 55)

for resume_role, job_description in test_cases:

    resume_text = (
        f"Experienced {resume_role} "
        "with relevant skills and projects."
    )

    relevance = calculate_role_relevance(
        resume_text,
        job_description
    )

    print(f"\nResume Role: {resume_role}")
    print(f"Job Description: {job_description}")
    print(f"Role Relevance: {relevance:.2f}")

print("\nTesting completed.")
