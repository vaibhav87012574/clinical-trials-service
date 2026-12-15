from sqlalchemy import (
    Column, String, Text, Date, DateTime,
    Integer, ForeignKey, Table, JSON
)

from sqlalchemy.orm import relationship

from app.database import Base


# Junction table
trial_conditions = Table(
    "trial_conditions",
    Base.metadata,

    Column(
        "trial_id",
        String,
        ForeignKey("trials.nct_id"),
        primary_key=True
    ),

    Column(
        "condition_id",
        Integer,
        ForeignKey("conditions.id"),
        primary_key=True
    )
)


# Trials table
class Trial(Base):

    __tablename__ = "trials"

    nct_id = Column(String, primary_key=True)

    title = Column(Text, nullable=False)

    phase = Column(String, index=True)

    recruitment_status = Column(String, index=True)

    lead_sponsor = Column(String, index=True)

    start_date = Column(Date)

    completion_date = Column(Date)

    source_updated_at = Column(DateTime)

    fetched_at = Column(DateTime)

    raw_payload = Column(JSON)

    content_hash = Column(String(64))

    conditions = relationship(
        "Condition",
        secondary=trial_conditions,
        back_populates="trials"
    )


# Conditions table
class Condition(Base):

    __tablename__ = "conditions"

    id = Column(Integer, primary_key=True, autoincrement=True)

    name = Column(String, unique=True, nullable=False)

    trials = relationship(
        "Trial",
        secondary=trial_conditions,
        back_populates="conditions"
    )
