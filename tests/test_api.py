def test_health_endpoint(client):

    response = client.get("/health")

    assert response.status_code == 200

    assert response.json()["status"] == "healthy"


def test_get_all_trials(client, sample_trial):

    response = client.get("/trials")

    assert response.status_code == 200

    data = response.json()

    assert data["total"] == 1

    assert data["trials"][0]["nct_id"] == "NCT12345678"


def test_filter_by_condition(client, sample_trial):

    response = client.get(
        "/trials",
        params={"condition": "Rheumatoid Arthritis"}
    )

    assert response.status_code == 200

    assert response.json()["total"] == 1


def test_filter_by_phase(client, sample_trial):

    response = client.get(
        "/trials",
        params={"phase": "PHASE2"}
    )

    assert response.status_code == 200

    assert response.json()["total"] == 1


def test_filter_by_sponsor(client, sample_trial):

    response = client.get(
        "/trials",
        params={"sponsor": "Pfizer"}
    )

    assert response.status_code == 200

    assert response.json()["total"] == 1


def test_get_individual_trial(client, sample_trial):

    response = client.get(
        "/trials/NCT12345678"
    )

    assert response.status_code == 200

    assert response.json()["lead_sponsor"] == "Pfizer"


def test_trial_not_found(client):

    response = client.get(
        "/trials/NCT00000000"
    )

    assert response.status_code == 404


def test_database_statistics(client, sample_trial):

    response = client.get("/stats")

    assert response.status_code == 200

    data = response.json()

    assert data["total_trials"] == 1

    assert data["total_conditions"] == 1

