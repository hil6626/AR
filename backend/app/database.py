from __future__ import annotations

import os
import sqlite3
from pathlib import Path


def data_directory() -> Path:
    root = Path(os.environ.get("LOCAL_AI_STUDIO_DATA", Path(__file__).resolve().parents[2] / "data"))
    root.mkdir(parents=True, exist_ok=True)
    (root / "database").mkdir(parents=True, exist_ok=True)
    (root / "tasks").mkdir(parents=True, exist_ok=True)
    (root / "history").mkdir(parents=True, exist_ok=True)
    return root


def database_path() -> Path:
    return data_directory() / "database" / "studio.db"


def connect() -> sqlite3.Connection:
    connection = sqlite3.connect(database_path())
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def initialize_database() -> None:
    with connect() as db:
        db.executescript(
            """
            CREATE TABLE IF NOT EXISTS tasks (
                id TEXT PRIMARY KEY,
                task_type TEXT NOT NULL,
                provider TEXT NOT NULL,
                engine TEXT,
                status TEXT NOT NULL,
                progress INTEGER NOT NULL DEFAULT 0,
                input_files TEXT NOT NULL DEFAULT '[]',
                output_files TEXT NOT NULL DEFAULT '[]',
                model_id TEXT,
                created_at TEXT,
                started_at TEXT,
                completed_at TEXT,
                error_code TEXT,
                error_message TEXT
            );
            CREATE TABLE IF NOT EXISTS settings (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS provider_configs (
                provider_id TEXT PRIMARY KEY,
                base_url TEXT,
                model TEXT,
                timeout_seconds INTEGER NOT NULL DEFAULT 60,
                enabled INTEGER NOT NULL DEFAULT 0,
                updated_at TEXT
            );
            CREATE TABLE IF NOT EXISTS model_registry (
                model_id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                category TEXT NOT NULL,
                version TEXT,
                source TEXT,
                download_url TEXT,
                file_size INTEGER DEFAULT 0,
                sha256 TEXT,
                license TEXT,
                commercial_use TEXT DEFAULT 'unknown',
                redistribution TEXT DEFAULT 'unknown',
                min_vram_gb INTEGER DEFAULT 0,
                recommended_ram_gb INTEGER DEFAULT 0,
                supported_engines TEXT DEFAULT '[]',
                installed INTEGER DEFAULT 0,
                verified INTEGER DEFAULT 0,
                install_path TEXT
            );
            """
        )
