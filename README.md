# Coursera Django Final Project

A Django implementation of the **Final Project: Submission and Evaluation** assignment.

## Features

- Course, lesson, instructor, and learner records.
- Question, choice, and submission models.
- Django Admin management with lesson, question, and choice inlines.
- Bootstrap course detail page showing related lessons and practice questions.
- Authenticated mock-exam submission.
- Per-question result page with correctness feedback and score.
- Automated tests and GitHub Actions checks.

## Run locally

Python 3.12 or newer is recommended.

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python manage.py makemigrations
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Open http://127.0.0.1:8000/admin/ for the administration site.

## Assignment mapping

| Coursera task | File |
|---|---|
| 1. Question, Choice, Submission models | `onlinecourse/models.py` |
| 2. Admin classes and inlines | `onlinecourse/admin.py` |
| 3. Authentication and Authorization / OnlineCourse admin sections | Django built-in admin + `OnlineCourseConfig` |
| 4. Course detail Bootstrap template | `templates/onlinecourse/course_details_bootstrap.html` |
| 5. Submit and result views | `onlinecourse/views.py` |
| 6. Submit and result routes | `onlinecourse/urls.py` |
| 7. Successful mock exam | Run the app, create course content in admin, then submit a correct answer |

## Validation

GitHub Actions runs Django's system checks, creates/applies database migrations, and executes the automated test suite on pushes and pull requests to `main`.

This is a learning assignment, not a production-ready examination platform. Production deployments should use environment-based secrets, stronger authorization rules, and a complete exam-attempt model.
