from fastapi.testclient import TestClient

from app.main import app
from app.core.security import (
    hash_password,
    verify_password,
    create_access_token,
    decode_access_token
)

client = TestClient(app)

def test_password_hashing():

    password = "Example@123"

    hashed = hash_password(password)

    assert hashed != password

    assert verify_password(
        password,
        hashed
    )

    assert not verify_password(
        "WrongPassword",
        hashed
    )

def test_jwt_generation():

    token = create_access_token(
        user_id=1,
        role="CUSTOMER"
    )

    payload = decode_access_token(token)

    assert payload["sub"] == "1"
    assert payload["role"] == "CUSTOMER"

def test_protected_api_without_token():

    response = client.get(
        "/api/v1/users/me"
    )

    assert response.status_code == 401

def test_invalid_token():

    response = client.get(
        "/api/v1/users/me",
        headers={
            "Authorization": "Bearer invalid-token"
        }
    )

    assert response.status_code == 401