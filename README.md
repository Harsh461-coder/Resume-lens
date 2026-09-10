# ResumeLens

<p align="center">
  <strong>ATS Resume Analyzer for Better Job Applications</strong>
</p>

<p align="center">
  Upload your resume, compare it with a job description, and get an ATS-style score with skill-gap insights.
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-Flask-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python and Flask">
  <img src="https://img.shields.io/badge/Database-SQLite-003B57?style=for-the-badge&logo=sqlite&logoColor=white" alt="SQLite">
  <img src="https://img.shields.io/badge/Frontend-HTML%20%7C%20CSS%20%7C%20JavaScript-E34F26?style=for-the-badge" alt="Frontend">
</p>

---

## About the Project

**ResumeLens** is an ATS-style resume analyzer built as a BCA final-year project. It helps job seekers evaluate how well their resume matches a specific job description.

Users can upload a PDF resume, paste a job description, and receive:

- ATS-style match score
- Matched skills
- Missing skills
- Resume improvement suggestions
- Saved analysis history
- Downloadable PDF report

> ResumeLens is designed to provide helpful guidance. The score does not guarantee interview selection.

---

## Features

- Secure user registration and sign-in
- PDF resume upload with a 4 MB limit
- Job-description comparison
- Resume text extraction using PDF parsing
- ATS-style match score
- Skill matching and missing-skill detection
- Personalized improvement suggestions
- Dashboard with analysis statistics
- Analysis history for each user
- Downloadable PDF reports
- Responsive interface for desktop and mobile

---

## How It Works

```text
Upload Resume + Job Description
              ↓
       Extract PDF Text
              ↓
      Clean and Process Text
              ↓
 Match Skills and Compare Content
              ↓
   Calculate ATS-Style Score
              ↓
 Show Skills, Gaps, and Suggestions
              ↓
 Save Analysis and Generate Report
```

---

## Tech Stack

| Area | Technology |
| --- | --- |
| Frontend | HTML, CSS, JavaScript |
| Backend | Python, Flask |
| PDF Text Extraction | pdfplumber |
| Text Matching | scikit-learn |
| Scoring Method | TF-IDF and Cosine Similarity |
| Database | SQLite |
| Report Generation | ReportLab |
| Production Server | Gunicorn |
| Deployment | Render |

---

## Project Structure

```text
resumelens/
│
├── app.py
├── database.py
├── requirements.txt
├── Procfile
├── .env.example
├── README.md
│
├── backend/
│   ├── analyzer/
│   │   ├── analyzer.py
│   │   ├── parser.py
│   │   ├── cleaner.py
│   │   ├── matcher.py
│   │   ├── scorer.py
│   │   ├── suggestion.py
│   │   ├── report.py
│   │   └── __init__.py
│   │
│   └── dataset/
│       ├── skills.csv
│       ├── keywords.csv
│       ├── job_titles.csv
│       ├── technologies.csv
│       └── synonyms.csv
│
├── templates/
│   ├── index.html
│   ├── signin.html
│   ├── signup.html
│   ├── dashboard.html
│   ├── analyze.html
│   ├── results.html
│   ├── history.html
│   ├── profile.html
│   └── _sidebar.html
│
├── static/
│   ├── css/
│   ├── js/
│   └── images/
│
├── database/
├── uploads/
└── reports/
    └── generated/
```

---

## File Roles

| File / Folder | Role |
| --- | --- |
| `app.py` | Main Flask application. Handles pages, authentication, uploads, analysis requests, history, and report downloads. |
| `database.py` | Creates and manages the SQLite database, users, and analysis history. |
| `requirements.txt` | Lists Python packages required by the project. |
| `Procfile` | Provides the production start command for Render. |
| `.env.example` | Example configuration file for environment variables. |
| `backend/analyzer/analyzer.py` | Connects the complete resume analysis workflow. |
| `backend/analyzer/parser.py` | Extracts text from uploaded PDF resumes. |
| `backend/analyzer/cleaner.py` | Cleans resume and job-description text. |
| `backend/analyzer/matcher.py` | Identifies matched and missing skills. |
| `backend/analyzer/scorer.py` | Calculates the ATS-style score. |
| `backend/analyzer/suggestion.py` | Generates improvement suggestions. |
| `backend/analyzer/report.py` | Creates downloadable PDF reports. |
| `backend/dataset/` | Contains skills, keywords, technologies, synonyms, and job-title data. |
| `templates/` | Contains HTML pages rendered by Flask. |
| `static/css/` | Contains stylesheets for the interface. |
| `static/js/` | Contains JavaScript for upload, authentication, results, and dashboard interactions. |
| `static/images/` | Contains logo and visual image assets. |
| `database/` | Stores the local SQLite database file. |
| `uploads/` | Stores uploaded resume files temporarily. |
| `reports/generated/` | Stores generated PDF reports. |

---

## Getting Started

### Prerequisites

Before running the project, install:

- Python 3.10 or later
- pip
- Git

### Clone the Repository

```bash
git clone https://github.com/your-github-username/resumelens.git
cd resumelens
```

### Create a Virtual Environment

**Windows PowerShell**

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

**macOS / Linux**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### Install Dependencies

```bash
pip install -r requirements.txt
```

### Configure Environment Variables

Create a `.env` file in the root folder:

```env
FLASK_SECRET_KEY=replace-with-a-long-random-secret
```

### Run the Application

```bash
python app.py
```

Then open:

```text
http://127.0.0.1:5000
```

---

## Deploying on Render

1. Push the project to GitHub.
2. Log in to [Render](https://render.com).
3. Click **New +** → **Web Service**.
4. Connect your GitHub repository.
5. Use these deployment settings:

| Setting | Value |
| --- | --- |
| Runtime | Python 3 |
| Build Command | `pip install -r requirements.txt` |
| Start Command | `gunicorn --workers 2 --timeout 120 --bind 0.0.0.0:$PORT app:app` |

6. Add this environment variable in Render:

```text
FLASK_SECRET_KEY
```

7. Enter a long, private random value.
8. Deploy the service.

### Important Database Note

ResumeLens uses SQLite, which is suitable for a prototype. On Render, database data can be lost after a restart or redeployment unless a persistent disk is attached.

Mount the persistent disk at:

```text
/opt/render/project/src/database
```

For a larger production version, PostgreSQL is recommended.

---

## Analysis Method

ResumeLens uses a simple and explainable analysis pipeline:

1. Extract text from the uploaded PDF resume.
2. Clean the resume and job-description text.
3. Identify skills using the included datasets.
4. Compare the content using TF-IDF and cosine similarity.
5. Calculate an ATS-style score.
6. Find matched and missing skills.
7. Generate suggestions based on skill gaps and score.

---

## Limitations

- Scanned or image-only resumes may not work correctly without OCR.
- The score depends on the quality of the job description.
- Suggestions are rule-based and should be reviewed before editing a resume.
- SQLite is best for a prototype or small project.

---

## Future Improvements

- OCR support for scanned resumes
- Advanced NLP-based resume matching
- PostgreSQL database integration
- Password reset functionality
- Multiple resume comparison
- Better charts and analytics
- Automated testing
- Resume template suggestions

---

## Author

**Harsh Saini**  
**Kush Garg**
BCA-CTIS, Panipat Institute of Engineering & Technology  
2024–2027

---

## License

This project is intended for academic and portfolio use. Add a license file before commercial use or public distribution.