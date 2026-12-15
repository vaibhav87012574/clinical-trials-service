# Clinical Trials Data Management Service

A Python-based service that fetches clinical trial data from the ClinicalTrials.gov API, stores it in a relational database, and supports synchronization of updated trial records.

## Project Overview

This project focuses on Phase 2 clinical trials related to Rheumatoid Arthritis.

Key features:
- Fetch clinical trials from ClinicalTrials.gov API v2.
- Store trial information in a SQLite database.
- Update existing records without creating duplicates.
- Filter trials by condition, phase, recruitment status, and sponsor.
- Expose REST APIs using FastAPI.
- Automated testing using Pytest.
- Logging and retry handling for API requests.

## Tech Stack

- Python
- FastAPI
- SQLAlchemy
- SQLite
- Pydantic
- HTTPX
- Pytest
- ClinicalTrials.gov API v2

## Project Structure

```text
clinical-trials-service/
├── app/
│   ├── routes/
│   ├── services/
│   ├── database.py
│   ├── models.py
│   ├── schemas.py
│   ├── logger.py
│   └── main.py
├── scripts/
├── tests/
├── data/
├── logs/
├── requirements.txt
└── README.md
