import pytest
from fastapi.testclient import TestClient

from src.app import activities, app


@pytest.fixture
def client(monkeypatch):
    monkeypatch.setitem(
        activities,
        "Test Activity",
        {
            "description": "Test",
            "schedule": "Test",
            "max_participants": 5,
            "participants": ["student+1@example.com", "student+1@example.com", "other@example.com"],
        },
    )
    return TestClient(app)


def test_unregister_removes_participant_and_frees_spots(client):
    # Arrange
    email = "student+1@example.com"

    # Act
    response = client.delete(
        "/activities/Test%20Activity/signup",
        params={"email": email},
    )

    # Assert
    assert response.status_code == 200
    activity = client.get("/activities").json()["Test Activity"]
    assert activity["participants"] == ["other@example.com"]
    assert activity["max_participants"] - len(activity["participants"]) == 4


@pytest.mark.parametrize(
    ("activity", "email", "detail"),
    [
        ("Missing Activity", "student+1@example.com", "Activity not found"),
        ("Test Activity", "missing@example.com", "Student not signed up for this activity"),
    ],
)
def test_unregister_missing_activity_or_participant(client, activity, email, detail):
    # Act
    response = client.delete(f"/activities/{activity}/signup", params={"email": email})

    # Assert
    assert response.status_code == 404
    assert response.json()["detail"] == detail
    assert activities["Test Activity"]["participants"] == [
        "student+1@example.com", "student+1@example.com", "other@example.com"
    ]
