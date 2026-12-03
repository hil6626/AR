from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
from typing import Iterator

import httpx

from .database import connect, data_directory


def seed_models() -> None:
    registry = data_directory() / "config" / "model-registry.json"
    registry.parent.mkdir(parents=True, exist_ok=True)
    if registry.exists():
        return
    models = [
        {
            "model_id": "insightface-buffalo-l",
            "name": "InsightFace Buffalo L",
            "category": "face",
            "version": "unverified",
            "source": "official repository",
            "download_url": "",
            "file_size": 0,
            "sha256": "",
            "license": "Separate model-weight license must be reviewed",
            "commercial_use": "unknown",
            "redistribution": "unknown",
            "min_vram_gb": 2,
            "recommended_ram_gb": 8,
            "supported_engines": ["insightface"],
        },
        {
            "model_id": "liveportrait",
            "name": "LivePortrait",
            "category": "video",
            "version": "unverified",
            "source": "official repository",
            "download_url": "",
            "file_size": 0,
            "sha256": "",
            "license": "Review official release license",
            "commercial_use": "unknown",
            "redistribution": "unknown",
            "min_vram_gb": 6,
            "recommended_ram_gb": 16,
            "supported_engines": ["liveportrait"],
        },
        {
            "model_id": "realesrgan-x4plus",
            "name": "Real-ESRGAN x4plus",
            "category": "enhancement",
            "version": "unverified",
            "source": "official release",
            "download_url": "",
            "file_size": 0,
            "sha256": "",
            "license": "Verify official model license",
            "commercial_use": "unknown",
            "redistribution": "unknown",
            "min_vram_gb": 4,
            "recommended_ram_gb": 8,
            "supported_engines": ["realesrgan"],
        },
    ]
    registry.write_text(json.dumps(models, ensure_ascii=False, indent=2), encoding="utf-8")


def list_models() -> list[dict]:
    seed_models()
    registry = data_directory() / "config" / "model-registry.json"
    models = json.loads(registry.read_text(encoding="utf-8"))
    with connect() as db:
        for model in models:
            row = db.execute("SELECT installed,verified,install_path FROM model_registry WHERE model_id=?", (model["model_id"],)).fetchone()
            model["installed"] = bool(row["installed"]) if row else False
            model["verified"] = bool(row["verified"]) if row else False
            model["install_path"] = row["install_path"] if row else None
    return models


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def download_file(model_id: str, url: str, destination: Path) -> Iterator[dict]:
    destination.parent.mkdir(parents=True, exist_ok=True)
    temp = destination.with_suffix(destination.suffix + ".part")
    downloaded = temp.stat().st_size if temp.exists() else 0
    headers = {"Range": f"bytes={downloaded}-"} if downloaded else {}
    with httpx.stream("GET", url, headers=headers, follow_redirects=True, timeout=60) as response:
        response.raise_for_status()
        total = int(response.headers.get("Content-Length", "0")) + downloaded
        mode = "ab" if downloaded else "wb"
        with temp.open(mode) as stream:
            for chunk in response.iter_bytes(chunk_size=1024 * 1024):
                stream.write(chunk)
                downloaded += len(chunk)
                yield {"downloaded": downloaded, "total": total or None}
    temp.replace(destination)
