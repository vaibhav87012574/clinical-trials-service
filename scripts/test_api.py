from app.services.clinical_trials import fetch_trials


# Fetch five clinical trials
data = fetch_trials(
    condition="Rheumatoid Arthritis",
    page_size=5
)


if data:

    studies = data.get("studies", [])

    print("\nAPI CONNECTION SUCCESSFUL")

    print(f"Total records fetched: {len(studies)}")

    print("\nCLINICAL TRIAL DETAILS\n")

    for study in studies:

        protocol = study.get("protocolSection", {})

        identification = protocol.get(
            "identificationModule", {}
        )

        status = protocol.get(
            "statusModule", {}
        )

        design = protocol.get(
            "designModule", {}
        )

        sponsor = protocol.get(
            "sponsorCollaboratorsModule", {}
        )

        nct_id = identification.get("nctId")

        title = identification.get("briefTitle")

        recruitment_status = status.get("overallStatus")

        phases = design.get("phases", [])

        lead_sponsor = sponsor.get(
            "leadSponsor", {}
        ).get("name")

        print("NCT ID:", nct_id)
        print("Title:", title)
        print("Status:", recruitment_status)
        print("Phase:", phases)
        print("Sponsor:", lead_sponsor)
        print("-" * 60)

else:
    print("Unable to fetch clinical trials.")
