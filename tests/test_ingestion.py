from app.services.ingestion import ingest_trials
from app.models import Trial


def create_sample_study():

    return {
        "protocolSection": {

            "identificationModule": {
                "nctId": "NCT98765432",
                "briefTitle": "Rheumatoid Arthritis Treatment Study"
            },

            "statusModule": {
                "overallStatus": "RECRUITING",

                "startDateStruct": {
                    "date": "2025-01-01"
                },

                "completionDateStruct": {
                    "date": "2026-01-01"
                },

                "lastUpdatePostDateStruct": {
                    "date": "2025-02-01"
                }
            },

            "designModule": {
                "phases": ["PHASE2"]
            },

            "sponsorCollaboratorsModule": {
                "leadSponsor": {
                    "name": "Pfizer"
                }
            },

            "conditionsModule": {
                "conditions": [
                    "Rheumatoid Arthritis"
                ]
            }
        }
    }


def test_new_trial_insertion(test_db):

    study = create_sample_study()

    result = ingest_trials([study])

    db = test_db()

    trial = db.query(Trial).filter(
        Trial.nct_id == "NCT98765432"
    ).first()

    assert result["inserted"] == 1

    assert trial is not None

    assert trial.phase == "PHASE2"

    db.close()


def test_duplicate_prevention(test_db):

    study = create_sample_study()

    first_result = ingest_trials([study])

    second_result = ingest_trials([study])

    assert first_result["inserted"] == 1

    assert second_result["inserted"] == 0

    assert second_result["unchanged"] == 1


def test_trial_update(test_db):

    study = create_sample_study()

    ingest_trials([study])

    # Change the recruitment status
    study["protocolSection"]["statusModule"]["overallStatus"] = "COMPLETED"

    result = ingest_trials([study])

    db = test_db()

    trial = db.query(Trial).filter(
        Trial.nct_id == "NCT98765432"
    ).first()

    assert result["updated"] == 1

    assert trial.recruitment_status == "COMPLETED"

    db.close()


def test_condition_relationship(test_db):

    study = create_sample_study()

    ingest_trials([study])

    db = test_db()

    trial = db.query(Trial).filter(
        Trial.nct_id == "NCT98765432"
    ).first()

    condition_names = [
        condition.name for condition in trial.conditions
    ]

    assert "Rheumatoid Arthritis" in condition_names

    db.close()
