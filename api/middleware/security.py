"""API key authentication middleware."""

import hashlib
import os
import secrets

from fastapi import HTTPException, Security
from fastapi.security import APIKeyHeader

API_KEY_HEADER = APIKeyHeader(name="X-API-Key", auto_error=False)


def _get_valid_key_hashes() -> set[str]:
    """Load and hash valid API keys from environment."""
    raw_keys = os.getenv("API_KEYS", "")
    if not raw_keys:
        return set()
    return {
        hashlib.sha256(k.strip().encode()).hexdigest()
        for k in raw_keys.split(",")
        if k.strip()
    }


def verify_api_key(api_key: str | None = Security(API_KEY_HEADER)):
    """Verify the API key from the X-API-Key header.

    Auth is skipped when API_KEY_REQUIRED != "true" or when
    DEV_MODE is "true" and no API_KEYS are configured.
    """
    if os.getenv("API_KEY_REQUIRED", "true").lower() != "true":
        return

    valid_hashes = _get_valid_key_hashes()

    # In dev mode, skip auth if no keys are configured
    if os.getenv("DEV_MODE", "false").lower() == "true" and not valid_hashes:
        return

    if not api_key:
        raise HTTPException(status_code=401, detail="Missing API key")

    key_hash = hashlib.sha256(api_key.encode()).hexdigest()

    if not any(secrets.compare_digest(key_hash, h) for h in valid_hashes):
        raise HTTPException(status_code=403, detail="Invalid API key")


def generate_api_key() -> str:
    """Generate a new random API key."""
    return secrets.token_urlsafe(32)
