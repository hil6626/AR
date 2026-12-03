from __future__ import annotations

import os
import secrets
from pathlib import Path

from fastapi import Header, HTTPException


def get_or_create_token() -> str:
    root = Path(os.environ.get("LOCAL_AI_STUDIO_DATA", Path(__file__).resolve().parents[2] / "data"))
    root.mkdir(parents=True, exist_ok=True)
    token_file = root / "backend.token"
    if token_file.exists():
        token = token_file.read_text(encoding="utf-8").strip()
        if token:
            return token
    token = secrets.token_urlsafe(32)
    token_file.write_text(token, encoding="utf-8")
    token_file.chmod(0o600)
    return token


ACCESS_TOKEN = get_or_create_token()


def require_token(x_local_ai_token: str | None = Header(default=None)) -> None:
    if not secrets.compare_digest(x_local_ai_token or "", ACCESS_TOKEN):
        raise HTTPException(status_code=401, detail="Invalid local access token")
