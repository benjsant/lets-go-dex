"""Tests for API key authentication middleware."""

import os
from unittest.mock import patch

from fastapi.testclient import TestClient


def test_auth_disabled_allows_requests(seeded_client):
    """Requests pass when API_KEY_REQUIRED=false."""
    response = seeded_client.get("/pokemon/")
    assert response.status_code == 200


def test_auth_enabled_rejects_missing_key():
    """Requests without API key are rejected when auth is required."""
    env = {
        "API_KEY_REQUIRED": "true",
        "API_KEYS": "test-secret-key",
        "DEV_MODE": "false",
    }
    with patch.dict(os.environ, env, clear=False):
        # Re-import to pick up new env
        from api.main import app

        with TestClient(app) as client:
            response = client.get("/pokemon/")
            assert response.status_code == 401


def test_auth_enabled_rejects_invalid_key():
    """Requests with wrong API key are rejected."""
    env = {
        "API_KEY_REQUIRED": "true",
        "API_KEYS": "correct-key",
        "DEV_MODE": "false",
    }
    with patch.dict(os.environ, env, clear=False):
        from api.main import app

        with TestClient(app) as client:
            response = client.get("/pokemon/", headers={"X-API-Key": "wrong-key"})
            assert response.status_code == 403


def test_auth_enabled_accepts_valid_key():
    """Requests with valid API key pass."""
    env = {
        "API_KEY_REQUIRED": "true",
        "API_KEYS": "correct-key",
        "DEV_MODE": "false",
    }
    with patch.dict(os.environ, env, clear=False):
        from api.main import app

        with TestClient(app) as client:
            response = client.get("/health", headers={"X-API-Key": "correct-key"})
            assert response.status_code == 200


def test_dev_mode_skips_auth_when_no_keys():
    """Dev mode with no keys configured bypasses auth."""
    env = {
        "API_KEY_REQUIRED": "true",
        "API_KEYS": "",
        "DEV_MODE": "true",
    }
    with patch.dict(os.environ, env, clear=False):
        from api.main import app

        with TestClient(app) as client:
            response = client.get("/health")
            assert response.status_code == 200
