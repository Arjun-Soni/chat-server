"""Tests for REST API endpoints."""

import pytest
from fastapi.testclient import TestClient

from chat_server.main import app


@pytest.fixture
def client():
    """Create a test client."""
    return TestClient(app)


def test_root_endpoint(client):
    """Test GET / endpoint."""
    response = client.get("/")
    assert response.status_code == 200


def test_health_check(client):
    """Test GET /api/health endpoint."""
    response = client.get("/api/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert "version" in data


def test_get_rooms_empty(client):
    """Test GET /api/rooms when no rooms exist."""
    response = client.get("/api/rooms")
    assert response.status_code == 200
    data = response.json()
    assert "rooms" in data
    assert "total_rooms" in data


def test_get_room_info(client):
    """Test GET /api/rooms/{room_name}."""
    response = client.get("/api/rooms/general")
    assert response.status_code == 200
    data = response.json()
    assert "room_name" in data
    assert "members" in data
    assert "status" in data


def test_get_room_empty(client):
    """Test getting an empty room returns correct status."""
    response = client.get("/api/rooms/nonexistent")
    data = response.json()
    assert data["status"] == "empty"
    assert data["members"] == 0


def test_api_documentation(client):
    """Test API documentation endpoint."""
    response = client.get("/docs")
    assert response.status_code == 200


def test_openapi_schema(client):
    """Test OpenAPI schema endpoint."""
    response = client.get("/openapi.json")
    assert response.status_code == 200
    data = response.json()
    assert "openapi" in data
    assert "paths" in data
