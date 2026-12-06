from app import app


def test_health():
    with app.test_client() as client:
        response = client.get("/health")
        assert response.status_code == 200
        assert response.get_json() == {"status": "ok"}


def test_home_page():
    with app.test_client() as client:
        response = client.get("/")
        assert response.status_code == 200
        assert b"The Vault CMS" in response.data


def test_ingest_rejects_empty_input():
    with app.test_client() as client:
        response = client.post("/api/ingest", json={})
        assert response.status_code == 400
