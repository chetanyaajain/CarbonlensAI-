from __future__ import annotations

import hashlib
import hmac
import secrets

from backend.app.core.config import settings


def generate_api_key(prefix: str = "gwg") -> str:
    token = secrets.token_urlsafe(32)
    return f"{prefix}_{token}"


def hash_api_key(api_key: str) -> str:
    return hmac.new(
        settings.api_key_salt.encode("utf-8"),
        api_key.encode("utf-8"),
        hashlib.sha256,
    ).hexdigest()


def constant_time_equals(left: str, right: str) -> bool:
    return hmac.compare_digest(left, right)

