from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)

def test_product_pagination():

    response = client.get(
        "/api/v1/products?limit=2&offset=0"
    )

    assert response.status_code == 200

    data = response.json()

    assert len(data["items"]) <= 2
    assert data["limit"] == 2
    assert data["offset"] == 0
    assert data["total"] >= len(data["items"])

def test_invalid_price_range():

    response = client.get(
        "/api/v1/products?min_price=5000&max_price=1000"
    )

    assert response.status_code == 400

def test_invalid_limit():

    response = client.get(
        "/api/v1/products?limit=101"
    )

    assert response.status_code == 422

def test_invalid_sort():

    response = client.get(
        "/api/v1/products?sort_by=invalid"
    )

    assert response.status_code == 422