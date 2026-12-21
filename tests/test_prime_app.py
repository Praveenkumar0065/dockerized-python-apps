"""Unit and API tests for the Prime Number Explorer Flask app."""

import pytest

from prime_app.app import create_app, is_prime, prime_factors


@pytest.fixture()
def client():
    app = create_app()
    app.config["TESTING"] = True
    with app.test_client() as c:
        yield c


def test_is_prime_and_factors():
    assert is_prime(-5) is False
    assert is_prime(0) is False
    assert is_prime(1) is False
    assert is_prime(2) is True
    assert is_prime(3) is True
    assert is_prime(4) is False
    assert is_prime(97) is True
    assert is_prime(100) is False

    assert prime_factors(1) == []
    assert prime_factors(28) == [2, 2, 7]
    assert prime_factors(97) == [97]


def test_health_and_ui(client):
    assert client.get("/health").get_json() == {"status": "ok", "service": "prime-number-app"}
    res = client.get("/")
    assert res.status_code == 200
    assert b"Prime Number Explorer" in res.data


def test_api_check_valid_and_invalid(client):
    ok = client.get("/api/check?n=29")
    assert ok.status_code == 200
    assert ok.get_json() == {"number": 29, "is_prime": True, "factors": [29]}

    comp = client.get("/api/check?n=12")
    assert comp.status_code == 200
    assert comp.get_json() == {"number": 12, "is_prime": False, "factors": [2, 2, 3]}

    assert client.get("/api/check").status_code == 400
    assert client.get("/api/check?n=abc").status_code == 400


def test_api_range_valid_and_bounds(client):
    res = client.get("/api/range?start=1&end=10")
    assert res.status_code == 200
    assert res.get_json() == {"start": 1, "end": 10, "count": 4, "primes": [2, 3, 5, 7]}

    assert client.get("/api/range?start=20&end=10").status_code == 400
    assert client.get("/api/range?start=1&end=99999").status_code == 400
