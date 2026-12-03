from __future__ import annotations

import json
import threading
import uuid
from datetime import datetime, timezone
from typing import Any

from .database import connect


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


class TaskManager:
    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._cancelled: set[str] = set()

    def create(self, task_type: str, provider: str = "local", engine: str | None = None,
               input_files: list[str] | None = None, model_id: str | None = None) -> dict[str, Any]:
        task_id = str(uuid.uuid4())
        now = utc_now()
        record = {
            "task_id": task_id,
            "task_type": task_type,
            "provider": provider,
            "engine": engine,
            "status": "created",
            "progress": 0,
            "input_files": input_files or [],
            "output_files": [],
            "model_id": model_id,
            "created_at": now,
            "started_at": None,
            "completed_at": None,
            "error_code": None,
            "error_message": None,
        }
        with connect() as db:
            db.execute(
                """INSERT INTO tasks (id,task_type,provider,engine,status,progress,input_files,output_files,
                model_id,created_at,started_at,completed_at,error_code,error_message)
                VALUES (:task_id,:task_type,:provider,:engine,:status,:progress,:input_files,:output_files,
                :model_id,:created_at,:started_at,:completed_at,:error_code,:error_message)""",
                {
                    **record,
                    "input_files": json.dumps(record["input_files"]),
                    "output_files": "[]",
                },
            )
        self.update(task_id, "queued", 5)
        return self.get(task_id)

    def get(self, task_id: str) -> dict[str, Any]:
        with connect() as db:
            row = db.execute("SELECT * FROM tasks WHERE id=?", (task_id,)).fetchone()
        if row is None:
            raise KeyError(task_id)
        data = dict(row)
        data["task_id"] = data.pop("id")
        data["input_files"] = json.loads(data["input_files"])
        data["output_files"] = json.loads(data["output_files"])
        return data

    def list(self) -> list[dict[str, Any]]:
        with connect() as db:
            rows = db.execute("SELECT * FROM tasks ORDER BY created_at DESC").fetchall()
        result = []
        for row in rows:
            data = dict(row)
            data["task_id"] = data.pop("id")
            data["input_files"] = json.loads(data["input_files"])
            data["output_files"] = json.loads(data["output_files"])
            result.append(data)
        return result

    def update(self, task_id: str, status: str, progress: int | None = None,
               output_files: list[str] | None = None, error_code: str | None = None,
               error_message: str | None = None) -> dict[str, Any]:
        with self._lock:
            fields = ["status=?"]
            values: list[Any] = [status]
            if progress is not None:
                fields.append("progress=?")
                values.append(max(0, min(100, progress)))
            if output_files is not None:
                fields.append("output_files=?")
                values.append(json.dumps(output_files))
            if error_code is not None:
                fields.append("error_code=?")
                values.append(error_code)
            if error_message is not None:
                fields.append("error_message=?")
                values.append(error_message)
            if status in {"running", "loading_model"}:
                fields.append("started_at=COALESCE(started_at, ?)")
                values.append(utc_now())
            if status in {"completed", "failed", "cancelled"}:
                fields.append("completed_at=?")
                values.append(utc_now())
            values.append(task_id)
            with connect() as db:
                db.execute(f"UPDATE tasks SET {','.join(fields)} WHERE id=?", values)
        return self.get(task_id)

    def cancel(self, task_id: str) -> dict[str, Any]:
        self._cancelled.add(task_id)
        return self.update(task_id, "cancelled", error_code="USER_CANCELLED", error_message="Cancelled by user")

    def is_cancelled(self, task_id: str) -> bool:
        return task_id in self._cancelled

    def retry(self, task_id: str) -> dict[str, Any]:
        self._cancelled.discard(task_id)
        return self.update(task_id, "queued", 5, error_code=None, error_message=None)


tasks = TaskManager()
