# Intelligent ATS Resume Analyzer — ResumeLens

A BCA final year project: a working web app that helps job applicants check
how well their resume matches a job description before they apply, with
real user accounts, a dashboard, and downloadable reports.

> This is a college prototype, built only for applicants — not recruiters.
> A few things (like social login) are intentionally left as disabled
> placeholders since they're out of scope for this project.

## What it does

- **Sign up / sign in** with a real account (hashed passwords, sessions)
- Upload a resume (PDF) and paste a job description
- Get an ATS-style match score, verdict (Excellent / Good / Needs Improvement),
  matching skills, and missing skills
- **Resume quality checks** — flags a missing email/phone, a resume that's too
  short or too long, and whether the resume includes any quantifiable
  achievements (numbers/percentages)
- **Job title match** — checks whether the resume mentions the same job title
  as the one in the job description
- Get a short, prioritized list of suggestions to improve the resume
- **Compare 2–5 resumes at once** against the same job description and see
  them ranked best to worst
- **Dashboard** — total analyses, average/best score, a score-trend chart,
  and the skills that show up most often as missing across your history
- **History** — every past analysis, with a download link for each
- **Profile page** — edit your name, change your password
- **Download a PDF report** for any analysis, any time

## Tech stack

- **Frontend:** HTML, CSS, JavaScript (no framework), Chart.js for the dashboard trend chart
- **Backend:** Python, Flask
- **PDF text extraction:** pdfplumber
- **Matching/scoring:** scikit-learn (TF-IDF + cosine similarity) + keyword
  matching against CSV datasets, with synonym normalization (e.g. "JS" → "javascript")
- **Auth:** Flask sessions + werkzeug password hashing
- **Database:** SQLite, scoped per user
- **PDF reports:** reportlab

## Project structure

```
resumelens/
├── app.py                          # Flask routes
├── database.py                       # SQLite setup, users + analysis history
├── requirements.txt
├── backend/
│   ├── analyzer/
│   │   ├── parser.py                    # PDF text extraction
│   │   ├── cleaner.py                     # text normalization
│   │   ├── matcher.py                       # skill + job-title matching
│   │   ├── scorer.py                          # TF-IDF score + verdict label
│   │   ├── quality.py                           # contact info / length / achievements checks
│   │   ├── suggestion.py                          # improvement suggestions
│   │   ├── report.py                                # PDF report generation
│   │   └── analyzer.py                                # orchestrates all of the above
│   └── dataset/
│       ├── skills.csv, technologies.csv, job_titles.csv,
│       │   synonyms.csv, keywords.csv
├── templates/                       # index, analyze, compare, results,
│                                       dashboard, history, profile, signin, signup
├── static/
│   ├── css/                             # styles.css, dashboard.css, signup.css
│   ├── js/                                # upload.js, compare.js, dashboard.js, etc.
│   └── images/
├── database/                        # resumelens.db (gitignored, created at runtime)
└── reports/generated/                # downloadable PDF reports (gitignored)
```

## Setup and running locally

1. Clone the repository
   ```
   git clone https://github.com/<your-username>/resumelens.git
   cd resumelens
   ```

2. Create a virtual environment (recommended)
   ```
   python -m venv venv
   venv\Scripts\activate      # Windows
   source venv/bin/activate   # macOS/Linux
   ```

3. Install dependencies
   ```
   pip install -r requirements.txt
   ```

4. Run the app
   ```
   python app.py
   ```

5. Open your browser at `http://127.0.0.1:5000`

## Deploying on Render

1. Push this `resumelens` folder to a GitHub repository.
2. In Render, create a **Web Service** and connect that repository.
3. Render will use the included `Procfile`. Set the build command to
   `pip install -r requirements.txt` if Render does not detect it automatically.
4. Add a `FLASK_SECRET_KEY` environment variable. Use a long random value,
   not the sample value in `.env.example`.
5. For a prototype, SQLite will work. Its data is reset after a Render restart
   unless you attach a persistent disk. Mount the disk at `/opt/render/project/src/database`
   to keep accounts and analysis history.

## How the analysis pipeline works

1. **Parser** — extracts raw text from the uploaded resume PDF.
2. **Cleaner** — lowercases and normalizes the text for matching (a separate
   copy of the raw text is kept for the quality checks, since things like
   "@" and "%" matter there and get stripped for matching).
3. **Matcher** — compares resume text against the job description using the
   skill datasets, with synonym normalization, and also checks whether the
   resume mentions the same job title as the posting.
4. **Scorer** — TF-IDF + cosine similarity for the overall match score, turned
   into a plain-English verdict (Excellent / Good / Needs Improvement).
5. **Quality checks** — contact info, resume length, quantifiable achievements
   — run independently of the job description, since these matter for any application.
6. **Suggestions** — a short, prioritized list built from all of the above.
7. Everything is saved to SQLite, scoped to the logged-in user, and a PDF
   report can be generated and downloaded at any time from the history page.

## Known simplifications (intentional, for a college prototype)

- Google/GitHub sign-in buttons are visibly disabled — no OAuth integration.
- No email verification or password reset flow.
- Uploaded resumes are processed in memory and not saved to disk (more
  privacy-friendly, but means re-analyzing needs the file re-uploaded).

## Author

Harsh Saini
BCA, Panipat Institute of Engineering & Technology (2024–2027)
