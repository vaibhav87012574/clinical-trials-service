from app.services.clinical_trials import fetch_trials
from app.services.ingestion import ingest_trials


def main():

    print("Starting clinical trial synchronization...")

    # Fetch trials from ClinicalTrials.gov
    data = fetch_trials(
        condition="Rheumatoid Arthritis",
        page_size=5
    )

    if not data:

        print("Unable to fetch clinical trials.")
        return

    studies = data.get("studies", [])

    print("Total trials fetched:", len(studies))

    # Insert new records and update modified records
    result = ingest_trials(studies)

    print("\nSync process finished successfully.")


if __name__ == "__main__":

    main()
