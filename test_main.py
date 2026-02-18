from fastapi.testclient import TestClient
from main import app

client = TestClient(app)


def test_root():
    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == {"message": "Teams API is running"}


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_create_team():
    response = client.post("/teams", json={"name": "Platform Engineering"})
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "Platform Engineering"
    assert "id" in data
    assert "created_at" in data


def test_create_duplicate_team():
    client.post("/teams", json={"name": "Duplicate Squad"})
    response = client.post("/teams", json={"name": "Duplicate Squad"})
    assert response.status_code == 400
    assert response.json()["detail"] == "Team name already exists"


def test_get_teams():
    response = client.get("/teams")
    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_get_team_not_found():
    response = client.get("/teams/nonexistent-id")
    assert response.status_code == 404
    assert response.json()["detail"] == "Team not found"


def test_delete_team():
    create_response = client.post("/teams", json={"name": "Temp Team"})
    team_id = create_response.json()["id"]

    delete_response = client.delete(f"/teams/{team_id}")
    assert delete_response.status_code == 200
    assert "deleted successfully" in delete_response.json()["message"]

    get_response = client.get(f"/teams/{team_id}")
    assert get_response.status_code == 404


def test_delete_team_not_found():
    response = client.delete("/teams/nonexistent-id")
    assert response.status_code == 404
    assert response.json()["detail"] == "Team not found"
