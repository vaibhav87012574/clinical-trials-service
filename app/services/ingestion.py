import hashlib
import json

from datetime import datetime, date, time

from app.database import SessionLocal
from app.models import Trial, Condition


def parse_date(value):
    """Convert API date strings into Python date objects."""

    if not value:
        return None

    try:
        return date.fromisoformat(value)
    except (ValueError, TypeError):
        return None


def parse_datetime(value):
    """Convert API date strings into Python datetime objects."""

    parsed_date = parse_date(value)

    if parsed_date is None:
        return None

    return datetime.combine(parsed_date, time.min)


def calculate_hash(study):
    """Generate SHA256 hash of the clinical trial data."""

    content = json.dumps(
        study,
        sort_keys=True,
        separators=(",", ":"),
        default=str
    )
    return hashlib.sha256(
        content.encode("utf-8")
    ).hexdigest()


def transform_trial(study):
    """Extract relevant information from API JSON."""

    protocol = study.get("protocolSection", {})

    identification = protocol.get("identificationModule", {})
    status = protocol.get("statusModule", {})
    design = protocol.get("designModule", {})
    sponsor = protocol.get("sponsorCollaboratorsModule", {})
    conditions_module = protocol.get("conditionsModule", {})

    # Basic information
    nct_id = identification.get("nctId")

    title = identification.get("briefTitle")

    phases = design.get("phases", [])

    phase = ", ".join(phases) if phases else None

    recruitment_status = status.get("overallStatus")

    lead_sponsor = sponsor.get(
        "leadSponsor", {}
    ).get("name")

    # Dates
    start_date = parse_date(
        status.get("startDateStruct", {}).get("date")
    )

    completion_date = parse_date(
        status.get("completionDateStruct", {}).get("date")
    )

    source_updated_at = parse_datetime(
        status.get("lastUpdatePostDateStruct", {}).get("date")
    )

    # Conditions
    conditions = conditions_module.get("conditions", [])

    return {
        "nct_id": nct_id,
        "title": title,
        "phase": phase,
        "recruitment_status": recruitment_status,
        "lead_sponsor": lead_sponsor,
        "start_date": start_date,
        "completion_date": completion_date,
        "source_updated_at": source_updated_at,
        "fetched_at": datetime.now(),
        "raw_payload": study,
        "conditions": conditions,
        "content_hash": calculate_hash(study)
    }


def ingest_trials(studies):
    """
    Insert new trials and update modified trials.
    Leave unchanged trials untouched.
    """

    db = SessionLocal()

    inserted = 0
    updated = 0
    unchanged = 0
    skipped = 0

    try:

        for study in studies:

            trial_data = transform_trial(study)

            nct_id = trial_data["nct_id"]

            # Skip records without essential information
            if not nct_id or not trial_data["title"]:
                skipped += 1
                continue

            # Check whether trial already exists
            existing_trial = db.query(Trial).filter(
                Trial.nct_id == nct_id
            ).first()

            # Skip if content has not changed
            if (
                existing_trial
                and existing_trial.content_hash
                == trial_data["content_hash"]
            ):
                unchanged += 1
                continue

            # Get or create conditions
            condition_objects = []

            for condition_name in set(trial_data["conditions"]):

                if not condition_name:
                    continue

                condition = db.query(Condition).filter(
                    Condition.name == condition_name
                ).first()

                if not condition:

                    condition = Condition(
                        name=condition_name
                    )

                    db.add(condition)
                    db.flush()

                condition_objects.append(condition)

            # Fields to insert or update
            trial_fields = {
                "title": trial_data["title"],
                "phase": trial_data["phase"],
                "recruitment_status": trial_data["recruitment_status"],
                "lead_sponsor": trial_data["lead_sponsor"],
                "start_date": trial_data["start_date"],
                "completion_date": trial_data["completion_date"],
                "source_updated_at": trial_data["source_updated_at"],
                "fetched_at": trial_data["fetched_at"],
                "raw_payload": trial_data["raw_payload"],
                "content_hash": trial_data["content_hash"],
                "conditions": condition_objects
            }

            if existing_trial:

                # Update existing record
                for key, value in trial_fields.items():
                    setattr(existing_trial, key, value)

                updated += 1

            else:

                # Insert new record
                new_trial = Trial(
                    nct_id=nct_id,
                    **trial_fields
                )

                db.add(new_trial)

                inserted += 1

        # Commit all changes together
        db.commit()

        result = {
            "inserted": inserted,
            "updated": updated,
            "unchanged": unchanged,
            "skipped": skipped
        }

        print("\nSYNCHRONIZATION COMPLETED")
        print("--------------------------------")

        for key, value in result.items():
            print(f"{key.capitalize()}: {value}")

        print("--------------------------------")

        return result

    except Exception as error:

        db.rollback()

        print("Synchronization failed:", error)

        raise

    finally:

        db.close()
