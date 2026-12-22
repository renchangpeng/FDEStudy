import uuid

from fastapi.testclient import TestClient

from app.main import app
from uuid import UUID

client = TestClient(app)

def test_request_id_auto_generate():
    response = client.post(
        "/api/v1/reviews/analyze",
        json={
            "product_name": "蓝牙耳机",
            "reviews": ["续航不错"]
        }
    )

    request_id = response.headers.get("X-Request-ID")

    assert request_id is not None
    UUID(request_id)

def test_request_id_reuse():
    request_id = "test-20261222-001"
    response = client.post(
        "/api/v1/reviews/analyze",
        json={
            "product_name": "蓝牙耳机",
            "reviews": ["续航不错"]
        },
        headers={"X-Request-ID": request_id}
    )

    assert response.headers.get("X-Request-ID") == request_id

def test_request_id_empty():
    response = client.post(
        "/api/v1/reviews/analyze",
        json={
            "product_name": "蓝牙耳机",
            "reviews": ["续航不错"]
        },
        headers={"X-Request-ID": ""}
    )

    request_id = response.headers.get("X-Request-ID")

    assert request_id is not None
    assert request_id != ""
    UUID(request_id)