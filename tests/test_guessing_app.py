"""Unit and API tests for the Number Guessing Game Flask app."""

import pytest

from guessing_app.app import create_app


@pytest.fixture()
def client():
    app = create_app()
    app.config["TESTING"] = True
    app.secret_key = "test-secret-key"
    with app.test_client() as c:
        yield c


def test_health_and_ui(client):
    assert client.get("/health").get_json() == {"status": "ok", "service": "number-guessing-app"}
    res = client.get("/")
    assert res.status_code == 200
    assert b"Number Guessing Game" in res.data


def test_guess_flow_and_best_score(client):
    # Force deterministic secret target inside session
    client.post("/api/new", json={"min": 1, "max": 10})
    with client.session_transaction() as sess:
        sess["target"] = 7

    low = client.post("/api/guess", json={"guess": 3})
    assert low.status_code == 200
    assert "LOW" in low.get_json()["message"]
    assert low.get_json()["attempts"] == 1

    high = client.post("/api/guess", json={"guess": 9})
    assert high.status_code == 200
    assert "HIGH" in high.get_json()["message"]
    assert high.get_json()["attempts"] == 2

    win = client.post("/api/guess", json={"guess": 7})
    assert win.status_code == 200
    data = win.get_json()
    assert data["won"] is True
    assert data["attempts"] == 3
    assert data["best_score"] == 3


def test_validation_errors(client):
    assert client.post("/api/new", json={"min": 10, "max": 5}).status_code == 400
    assert client.post("/api/guess", json={}).status_code == 400
    assert client.post("/api/guess", json={"guess": "abc"}).status_code == 400
    assert client.post("/api/guess", json={"guess": 999}).status_code == 400
    assert client.post("/api/guess", json={"guess": True}).status_code == 400
