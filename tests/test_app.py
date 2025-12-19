import copy

from fastapi.testclient import TestClient
import pytest

from src.app import app, activities

client = TestClient(app)


@pytest.fixture(autouse=True)
def reset_activities():
    """Reset the in-memory `activities` dict before each test."""
    backup = copy.deepcopy(activities)
    yield
    activities.clear()
    activities.update(backup)


def test_get_activities():
    r = client.get("/activities")
    assert r.status_code == 200
    data = r.json()
    assert "Chess Club" in data
    assert isinstance(data["Chess Club"]["participants"], list)


def test_signup_and_unregister():
    activity = "Art Club"
    email = "testuser@example.com"

    # Ensure not registered
    r = client.get("/activities")
    assert email not in r.json()[activity]["participants"]

    # Signup
    r = client.post(f"/activities/{activity}/signup", params={"email": email})
    assert r.status_code == 200
    assert email in client.get("/activities").json()[activity]["participants"]

    # Unregister
    r = client.delete(f"/activities/{activity}/unregister", params={"email": email})
    assert r.status_code == 200
    assert email not in client.get("/activities").json()[activity]["participants"]


def test_signup_duplicate():
    activity = "Programming Class"
    email = "duplicate@example.com"

    r = client.post(f"/activities/{activity}/signup", params={"email": email})
    assert r.status_code == 200

    # second signup should fail
    r = client.post(f"/activities/{activity}/signup", params={"email": email})
    assert r.status_code == 400


def test_unregister_not_registered():
    activity = "Soccer Club"
    email = "notregistered@example.com"

    r = client.delete(f"/activities/{activity}/unregister", params={"email": email})
    assert r.status_code == 400
