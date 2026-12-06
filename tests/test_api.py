import pytest
from fastapi.testclient import TestClient

from src import app as app_module


@pytest.fixture
def client(monkeypatch):
    activities = {
        "Test Activity": {
            "description": "Test activity",
            "schedule": "Fridays",
            "max_participants": 5,
            "participants": ["existing@example.com"],
        }
    }
    monkeypatch.setattr(app_module, "activities", activities)
    with TestClient(app_module.app) as test_client:
        yield test_client


def test_root_redirects_to_frontend(client):
    # Act
    response = client.get("/", follow_redirects=False)

    # Assert
    assert response.status_code == 307
    assert response.headers["location"] == "/static/index.html"


def test_get_activities_returns_activity_details(client):
    # Arrange
    expected = {
        "Test Activity": {
            "description": "Test activity",
            "schedule": "Fridays",
            "max_participants": 5,
            "participants": ["existing@example.com"],
        }
    }

    # Act
    response = client.get("/activities")

    # Assert
    assert response.status_code == 200
    assert response.json() == expected


def test_signup_adds_participant(client):
    # Arrange
    email = "new+student@example.com"

    # Act
    response = client.post("/activities/Test%20Activity/signup", params={"email": email})

    # Assert
    assert response.status_code == 200
    assert response.json() == {"message": f"Signed up {email} for Test Activity"}
    assert client.get("/activities").json()["Test Activity"]["participants"] == [
        "existing@example.com",
        email,
    ]


def test_signup_rejects_duplicate_participant(client):
    # Arrange
    email = "existing@example.com"

    # Act
    response = client.post("/activities/Test%20Activity/signup", params={"email": email})

    # Assert
    assert response.status_code == 400
    assert response.json()["detail"] == "Student already signed up for this activity"
    assert client.get("/activities").json()["Test Activity"]["participants"] == [email]


def test_signup_rejects_unknown_activity(client):
    # Arrange
    email = "new@example.com"

    # Act
    response = client.post("/activities/Missing%20Activity/signup", params={"email": email})

    # Assert
    assert response.status_code == 404
    assert response.json()["detail"] == "Activity not found"
    assert client.get("/activities").json()["Test Activity"]["participants"] == ["existing@example.com"]


@pytest.mark.parametrize("method", ["post", "delete"])
def test_signup_endpoint_requires_email(client, method):
    # Act
    response = client.request(method, "/activities/Test%20Activity/signup")

    # Assert
    assert response.status_code == 422
    assert client.get("/activities").json()["Test Activity"]["participants"] == ["existing@example.com"]
