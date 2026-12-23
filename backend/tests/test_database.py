from unittest.mock import Mock

from fastapi.testclient import TestClient
from sqlalchemy.exc import SQLAlchemyError

from app.main import app
from app.db.database import get_db

client = TestClient(app)

def test_database_readiness():

    response = client.get("/api/v1/health/ready")

    assert response.status_code == 200

    assert response.json() == {
        "status": "UP",
        "database": "UP"
    }

def test_database_unavailable():

    mock_db = Mock()

    mock_db.execute.side_effect = SQLAlchemyError(
        "Simulated database failure"
    )

    def override_get_db():
        yield mock_db

    app.dependency_overrides[get_db] = override_get_db

    try:
        response = client.get("/api/v1/health/ready")

        assert response.status_code == 503

        assert response.json()["detail"]["database"] == "DOWN"

    finally:
        app.dependency_overrides.pop(get_db, None)