"""Tests for API health endpoint."""


def test_health_endpoint(api_client):
    """Health check should return 200."""
    response = api_client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert data["service"] == "lets-go-dex"
