"""
Unit tests for API endpoints
"""
import pytest
from fastapi.testclient import TestClient
from main import app


@pytest.fixture
def client():
    """Create test client"""
    return TestClient(app)


class TestAPIEndpoints:
    """Test API endpoints"""

    def test_root_endpoint(self, client):
        """Test root endpoint"""
        response = client.get("/")
        assert response.status_code == 200
        assert "status" in response.json()

    def test_health_endpoint(self, client):
        """Test health check endpoint"""
        response = client.get("/health")
        assert response.status_code == 200
        assert response.json()["status"] == "healthy"

    def test_status_endpoint(self, client):
        """Test status endpoint"""
        response = client.get("/api/v1/status")
        assert response.status_code == 200
        assert "status" in response.json()

    def test_start_simulation(self, client):
        """Test start simulation endpoint"""
        response = client.post("/api/v1/simulation/start", json={})
        assert response.status_code == 200
        assert "simulation_id" in response.json()

    def test_stop_simulation(self, client):
        """Test stop simulation endpoint"""
        # Start first
        client.post("/api/v1/simulation/start", json={})

        # Then stop
        response = client.post("/api/v1/simulation/stop")
        assert response.status_code == 200

    def test_get_simulation_status(self, client):
        """Test get simulation status endpoint"""
        response = client.get("/api/v1/simulation/status")
        assert response.status_code == 200
        assert "status" in response.json()

    def test_get_metrics(self, client):
        """Test get metrics endpoint"""
        response = client.get("/api/v1/metrics")
        assert response.status_code == 200
        assert "metrics" in response.json()

