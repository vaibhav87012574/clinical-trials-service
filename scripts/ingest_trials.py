from app.services.clinical_trials import fetch_trials
from app.services.ingestion import ingest_trials


def main():

    print("Fetching clinical trials...")

    # Fetch Phase 2 Rheumatoid Arthritis trials
    data = fetch_trials(
        condition="Rheumatoid Arthritis",
        page_size=5
    )

    if not data:

        print("Unable to fetch trials.")
        return

    studies = data.get("studies", [])

    print("Trials fetched:", len(studies))

    # Send API data to database ingestion service
    ingest_trials(studies)


if __name__ == "__main__":

    main()
