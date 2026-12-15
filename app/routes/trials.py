from fastapi import APIRouter, HTTPException, Query
from sqlalchemy import func

from app.database import SessionLocal
from app.models import Trial, Condition

from app.schemas import (
    TrialResponse,
    TrialListResponse,
    SyncResponse
)

from app.services.clinical_trials import fetch_trials
from app.services.ingestion import ingest_trials


router = APIRouter()


# Convert SQLAlchemy trial object into API response
def serialize_trial(trial):

    return TrialResponse(
        nct_id=trial.nct_id,
        title=trial.title,
        phase=trial.phase,
        recruitment_status=trial.recruitment_status,
        lead_sponsor=trial.lead_sponsor,
        start_date=trial.start_date,
        completion_date=trial.completion_date,
        source_updated_at=trial.source_updated_at,
        fetched_at=trial.fetched_at,
        conditions=sorted(
            [condition.name for condition in trial.conditions]
        )
    )


# 1. Synchronize clinical trials
@router.post("/sync", response_model=SyncResponse)
def sync_clinical_trials(
    condition: str = "Rheumatoid Arthritis",
    page_size: int = Query(default=100, ge=1, le=1000)
):

    total_fetched = 0

    statistics = {
        "inserted": 0,
        "updated": 0,
        "unchanged": 0,
        "skipped": 0
    }

    page_token = None
    seen_tokens = set()

    while True:

        data = fetch_trials(
            condition=condition,
            page_size=page_size,
            page_token=page_token
        )

        if not data:
            raise HTTPException(
                status_code=502,
                detail="ClinicalTrials.gov API request failed"
            )

        studies = data.get("studies", [])

        total_fetched += len(studies)

        # Store or update fetched trials
        result = ingest_trials(studies)

        for key in statistics:
            statistics[key] += result[key]

        # Check for next page
        next_token = data.get("nextPageToken")

        if not next_token:
            break

        if next_token in seen_tokens:
            raise HTTPException(
                status_code=502,
                detail="Repeated pagination token received"
            )

        seen_tokens.add(next_token)

        page_token = next_token

    return {
        "total_fetched": total_fetched,
        **statistics
    }


# 2. Retrieve all trials with filters
@router.get("/trials", response_model=TrialListResponse)
def get_trials(

    condition: str = None,

    phase: str = None,

    status: str = None,

    sponsor: str = None,

    skip: int = Query(default=0, ge=0),

    limit: int = Query(default=20, ge=1, le=100)

):

    db = SessionLocal()

    try:

        query = db.query(Trial)

        # Filter by medical condition
        if condition:

            query = query.join(
                Trial.conditions
            ).filter(
                Condition.name.ilike(f"%{condition}%")
            )

        # Filter by phase
        if phase:

            query = query.filter(
                Trial.phase.ilike(f"%{phase}%")
            )

        # Filter by recruitment status
        if status:

            query = query.filter(
                Trial.recruitment_status.ilike(f"%{status}%")
            )

        # Filter by sponsor
        if sponsor:

            query = query.filter(
                Trial.lead_sponsor.ilike(f"%{sponsor}%")
            )

        # Avoid duplicate trials after joining conditions
        query = query.distinct()

        # Calculate total matching records
        total = query.count()

        # Apply pagination
        trials = query.offset(skip).limit(limit).all()

        return {
            "total": total,
            "skip": skip,
            "limit": limit,
            "trials": [
                serialize_trial(trial)
                for trial in trials
            ]
        }

    finally:

        db.close()


# 3. Retrieve a particular trial
@router.get("/trials/{nct_id}", response_model=TrialResponse)
def get_trial(nct_id: str):

    db = SessionLocal()

    try:

        trial = db.query(Trial).filter(
            Trial.nct_id == nct_id
        ).first()

        if not trial:

            raise HTTPException(
                status_code=404,
                detail="Clinical trial not found"
            )

        return serialize_trial(trial)

    finally:

        db.close()


# 4. Database statistics
@router.get("/stats")
def get_statistics():

    db = SessionLocal()

    try:

        total_trials = db.query(Trial).count()

        total_conditions = db.query(Condition).count()

        status_counts = db.query(
            Trial.recruitment_status,
            func.count(Trial.nct_id)
        ).group_by(
            Trial.recruitment_status
        ).all()

        return {
            "total_trials": total_trials,
            "total_conditions": total_conditions,
            "recruitment_status_breakdown": {
                status or "UNKNOWN": count
                for status, count in status_counts
            }
        }

    finally:

        db.close()
