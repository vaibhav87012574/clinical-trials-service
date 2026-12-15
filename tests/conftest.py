import pytest

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from fastapi.testclient import TestClient

from app.database import Base
from app.models import Trial, Condition

from app.main import app
import app.routes.trials as trial_routes
import app.services.ingestion as ingestion_service


@pytest.fixture
def test_db(tmp_path, monkeypatch):

    # Create a separate temporary SQLite database
    database_path = tmp_path / "test.db"

    engine = create_engine(
        f"sqlite:///{database_path}",
        connect_args={"check_same_thread": False}
    )

    TestingSessionLocal = sessionmaker(
        autocommit=False,
        autoflush=False,
        bind=engine
    )

    # Create database tables
    Base.metadata.create_all(bind=engine)

    # Replace production database sessions with test sessions
    monkeypatch.setattr(
        trial_routes,
        "SessionLocal",
        TestingSessionLocal
    )

    monkeypatch.setattr(
        ingestion_service,
        "SessionLocal",
        TestingSessionLocal
    )

    yield TestingSessionLocal

    # Clean up temporary database
    Base.metadata.drop_all(bind=engine)
    engine.dispose()


@pytest.fixture
def client(test_db):

    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def sample_trial(test_db):

    db = test_db()

    condition = Condition(
        name="Rheumatoid Arthritis"
    )

    trial = Trial(
        nct_id="NCT12345678",
        title="Test Rheumatoid Arthritis Study",
        phase="PHASE2",
        recruitment_status="RECRUITING",
        lead_sponsor="Pfizer",
        conditions=[condition]
    )

    db.add(trial)
    db.commit()

    db.close()
