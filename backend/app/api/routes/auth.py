from __future__ import annotations

from fastapi import APIRouter

from backend.app.core.security import generate_api_key, hash_api_key


router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/api-keys/dev")
def create_dev_api_key() -> dict[str, str]:
    api_key = generate_api_key()
    return {
        "api_key": api_key,
        "api_key_hash": hash_api_key(api_key),
        "warning": "Development helper only. Store only the hash in production.",
    }

