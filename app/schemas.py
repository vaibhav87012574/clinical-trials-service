from datetime import date, datetime
from typing import Optional, Any

from pydantic import BaseModel, ConfigDict


class TrialResponse(BaseModel):

    nct_id: str
    title: str

    phase: Optional[str] = None

    recruitment_status: Optional[str] = None

    lead_sponsor: Optional[str] = None

    start_date: Optional[date] = None

    completion_date: Optional[date] = None

    source_updated_at: Optional[datetime] = None

    fetched_at: Optional[datetime] = None

    conditions: list[str] = []

    model_config = ConfigDict(from_attributes=True)


class TrialListResponse(BaseModel):

    total: int

    skip: int

    limit: int

    trials: list[TrialResponse]


class SyncResponse(BaseModel):

    total_fetched: int

    inserted: int

    updated: int

    unchanged: int

    skipped: int


class HealthResponse(BaseModel):

    status: str

    message: str
