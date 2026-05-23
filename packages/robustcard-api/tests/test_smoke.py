"""Smoke tests for the API. Uses SQLite in-memory DB, no real LLM calls."""
import os
import pytest

# Force a test DB before importing the app
os.environ["DATABASE_URL"] = "sqlite:///:memory:"
os.environ["ENCRYPTION_KEY"] = "z9F4Tjl0aE_yKqZQO8sR2vGdJ7XmBn1WpHcUiYxLwAs="  # valid Fernet key
os.environ["REDIS_URL"] = "redis://localhost:6379/0"

from fastapi.testclient import TestClient
from robustcard_api.main import app


@pytest.fixture
def client():
    with TestClient(app) as c:
        yield c


def test_root(client):
    r = client.get("/")
    assert r.status_code == 200
    assert r.json()["service"] == "robustcard-api"


def test_health(client):
    r = client.get("/health")
    assert r.status_code == 200


def test_unknown_scan_404(client):
    r = client.get("/api/scans/nonexistent-id")
    assert r.status_code == 404
