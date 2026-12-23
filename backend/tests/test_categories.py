from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)

def test_get_categories():

    response = client.get("/api/v1/categories")

    assert response.status_code == 200
    assert isinstance(response.json(), list)

def test_invalid_category_id():

    response = client.get("/api/v1/categories/-1")

    assert response.status_code == 422

def test_category_not_found():

    response = client.get(
        "/api/v1/categories/2147483647"
    )

    assert response.status_code == 404
    assert response.json()["success"] is False