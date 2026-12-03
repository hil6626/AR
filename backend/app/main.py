from __future__ import annotations

import json
import os
import shutil
import subprocess
import threading
import shutil
import cv2
from pathlib import Path
from typing import Any

from fastapi import Depends, FastAPI, HTTPException, UploadFile, File, WebSocket, WebSocketDisconnect
from fastapi.responses import FileResponse
from PIL import Image

from .database import initialize_database, connect, data_directory
from .engine_adapters import PillowImageEngine, FFmpegEngine
from .hardware import hardware_report
from .model_manager import list_models, sha256_file, download_file
from .provider_adapters import OpenAICompatibleProvider
from .schemas import TaskCreate, ProviderConfig, DownloadRequest, WorkflowRequest
from .security import require_token
from .task_manager import tasks
from .workflow import plan_workflow

initialize_database()
app = FastAPI(title="Local AI Studio Backend", version="1.0.0")
image_engine = PillowImageEngine()
image_engine.initialize({})
ffmpeg_engine = FFmpegEngine()
ffmpeg_engine.initialize({})


@app.get("/api/system/health")
def health():
    return {"status": "ok", "backend": "running", "listen": "127.0.0.1"}


@app.get("/api/system/status", dependencies=[Depends(require_token)])
def status():
    return {
        "status": "running",
        "hardware": hardware_report(),
        "engines": {
            "pillow": image_engine.health_check(),
            "ffmpeg": ffmpeg_engine.health_check(),
            "facefusion": {"available": False, "detail": "Not installed in this environment"},
            "insightface": {"available": False, "detail": "Not installed in this environment"},
            "liveportrait": {"available": False, "detail": "Not installed in this environment"},
        },
    }


@app.get("/api/system/hardware", dependencies=[Depends(require_token)])
def hardware():
    return hardware_report()


@app.get("/api/system/engines", dependencies=[Depends(require_token)])
def engines():
    return {
        "pillow": image_engine.health_check(),
        "ffmpeg": ffmpeg_engine.health_check(),
        "facefusion": {"available": False, "detail": "Not installed"},
        "insightface": {"available": False, "detail": "Not installed"},
        "liveportrait": {"available": False, "detail": "Not installed"},
        "comfyui": {"available": False, "detail": "Not installed"},
    }


def validate_local_files(paths: list[str]) -> None:
    for path in paths:
        resolved = Path(path).resolve()
        if not resolved.is_file():
            raise HTTPException(status_code=400, detail=f"Input file does not exist: {path}")


@app.post("/api/face/detect", dependencies=[Depends(require_token)])
def face_detect(file: UploadFile = File(...)):
    if file.content_type not in {"image/jpeg", "image/png", "image/bmp", "image/webp"}:
        raise HTTPException(status_code=400, detail="Only JPEG, PNG, BMP, or WebP images are supported")
    input_dir = data_directory() / "input"
    input_dir.mkdir(parents=True, exist_ok=True)
    source = input_dir / Path(file.filename or "face").name
    with source.open("wb") as stream:
        shutil.copyfileobj(file.file, stream)
    try:
        image = cv2.imread(str(source))
        if image is None:
            raise HTTPException(status_code=400, detail="Image cannot be decoded")
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        cascade_path = cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
        detector = cv2.CascadeClassifier(cascade_path)
        faces = detector.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5, minSize=(24, 24))
    except HTTPException:
        raise
    except Exception as error:
        raise HTTPException(status_code=500, detail=f"Face detection failed: {error}")
    detections = [
        {"x": int(x), "y": int(y), "width": int(width), "height": int(height), "confidence": None}
        for x, y, width, height in faces
    ]
    return {
        "input_file": str(source),
        "engine": "opencv-haar",
        "count": len(detections),
        "faces": detections,
        "authorization_required": True,
        "synthetic_content_warning": "Any face processing output must be labeled as synthetic.",
    }


@app.post("/api/face/recognize", dependencies=[Depends(require_token)])
def face_recognize(file: UploadFile = File(...)):
    raise HTTPException(status_code=501, detail="Face recognition engine is not installed")


@app.post("/api/face/process", dependencies=[Depends(require_token)])
def face_process(file: UploadFile = File(...)):
    raise HTTPException(status_code=501, detail="Face processing engine is not installed")


@app.post("/api/image/edit", dependencies=[Depends(require_token)])
def image_edit(input_file: str, prompt: str = "", scale: int = 1):
    raise HTTPException(
        status_code=501,
        detail="Generative image editing requires a separately validated and installed ComfyUI or image model",
    )


@app.post("/api/image/upscale", dependencies=[Depends(require_token)])
def image_upscale(input_file: str, scale: int = 2):
    try:
        validate_local_files([input_file])
        task = tasks.create("image_upscale", "local", "pillow", [input_file])
        tasks.update(task["task_id"], "running", 30)
        result = image_engine.execute({"input_file": input_file, "scale": scale})
        task = tasks.update(task["task_id"], "completed", 100, result["output_files"])
        return task
    except (ValueError, OSError, HTTPException) as error:
        detail = error.detail if isinstance(error, HTTPException) else str(error)
        raise HTTPException(status_code=400, detail=detail)


@app.post("/api/video/animate", dependencies=[Depends(require_token)])
def video_animate(input_file: str):
    raise HTTPException(
        status_code=501,
        detail="Photo animation requires a separately licensed and installed LivePortrait model",
    )


@app.post("/api/video/process", dependencies=[Depends(require_token)])
def video_process(input_file: str):
    raise HTTPException(status_code=501, detail="Video processing engine is not installed")


@app.post("/api/video/export", dependencies=[Depends(require_token)])
def video_export(input_file: str):
    try:
        validate_local_files([input_file])
        task = tasks.create("video_export", "local", "ffmpeg", [input_file])
        tasks.update(task["task_id"], "running", 20)
        result = ffmpeg_engine.execute({"input_file": input_file})
        return tasks.update(task["task_id"], "completed", 100, result["output_files"])
    except HTTPException:
        raise
    except Exception as error:
        raise HTTPException(status_code=500, detail=f"FFmpeg export failed: {error}")


@app.get("/api/models", dependencies=[Depends(require_token)])
def models():
    return list_models()


@app.get("/api/models/recommend", dependencies=[Depends(require_token)])
def recommend_models():
    hardware = hardware_report()
    vram = hardware["gpu"].get("total_vram_mb") or 0
    recommendations = []
    for model in list_models():
        if vram and vram >= model["min_vram_gb"] * 1024:
            recommendations.append({**model, "recommendation": "compatible_candidate"})
        else:
            recommendations.append({**model, "recommendation": "requires_hardware_verification"})
    return recommendations


@app.get("/api/models/{model_id}", dependencies=[Depends(require_token)])
def model_detail(model_id: str):
    for model in list_models():
        if model["model_id"] == model_id:
            return model
    raise HTTPException(status_code=404, detail="Model not found")


@app.post("/api/models/download", dependencies=[Depends(require_token)])
def model_download(request: DownloadRequest):
    if not request.download_url.startswith(("http://", "https://")):
        raise HTTPException(status_code=400, detail="HTTPS or HTTP download URL is required")
    destination = data_directory() / "models" / request.model_id / Path(request.download_url).name
    downloaded = 0
    try:
        for progress in download_file(request.model_id, request.download_url, destination):
            downloaded = progress["downloaded"]
    except Exception as error:
        raise HTTPException(status_code=502, detail=f"Model download failed: {error}")
    if request.sha256:
        actual = sha256_file(destination)
        if not actual.lower() == request.sha256.lower():
            destination.unlink(missing_ok=True)
            raise HTTPException(status_code=400, detail="SHA256 verification failed; downloaded file removed")
        verified = True
    else:
        verified = False
    with connect() as db:
        db.execute(
            "INSERT OR REPLACE INTO model_registry (model_id,name,category,download_url,sha256,installed,verified,install_path) "
            "VALUES (?,?,?,?,?,?,?,?)",
            (request.model_id, request.model_id, "unknown", request.download_url, request.sha256 or "", 1, int(verified), str(destination)),
        )
    return {"model_id": request.model_id, "installed": True, "verified": verified, "path": str(destination), "downloaded": downloaded}


@app.post("/api/models/verify", dependencies=[Depends(require_token)])
def model_verify(model_id: str, sha256: str):
    with connect() as db:
        row = db.execute("SELECT install_path FROM model_registry WHERE model_id=?", (model_id,)).fetchone()
    if not row or not row["install_path"]:
        raise HTTPException(status_code=404, detail="Model installation not found")
    path = Path(row["install_path"])
    if not path.is_file():
        raise HTTPException(status_code=404, detail="Model file is missing")
    actual = sha256_file(path)
    verified = actual.lower() == sha256.lower()
    with connect() as db:
        db.execute("UPDATE model_registry SET verified=? WHERE model_id=?", (int(verified), model_id))
    return {"model_id": model_id, "verified": verified, "sha256": actual}


@app.post("/api/models/uninstall", dependencies=[Depends(require_token)])
def model_uninstall(model_id: str):
    with connect() as db:
        row = db.execute("SELECT install_path FROM model_registry WHERE model_id=?", (model_id,)).fetchone()
    if not row:
        raise HTTPException(status_code=404, detail="Model installation not found")
    path = Path(row["install_path"]) if row["install_path"] else None
    if path and path.is_file():
        path.unlink()
    with connect() as db:
        db.execute("UPDATE model_registry SET installed=0,verified=0,install_path=NULL WHERE model_id=?", (model_id,))
    return {"model_id": model_id, "uninstalled": True}


@app.get("/api/providers", dependencies=[Depends(require_token)])
def providers():
    return [{
        "provider_id": "openai-compatible",
        "name": "OpenAI-compatible",
        "configured": (data_directory() / "provider-secrets.json").exists(),
        "capabilities": ["text_chat"],
    }]


@app.post("/api/providers/config", dependencies=[Depends(require_token)])
def configure_provider(config: ProviderConfig):
    provider = OpenAICompatibleProvider(config.base_url, config.api_key, config.model, config.timeout_seconds)
    provider.validate_config()
    secret_path = data_directory() / "provider-secrets.json"
    existing = json.loads(secret_path.read_text(encoding="utf-8")) if secret_path.exists() else {}
    existing[config.provider_id] = {
        "base_url": config.base_url,
        "api_key": config.api_key,
        "model": config.model,
        "timeout_seconds": config.timeout_seconds,
    }
    secret_path.write_text(json.dumps(existing, ensure_ascii=False, indent=2), encoding="utf-8")
    secret_path.chmod(0o600)
    with connect() as db:
        db.execute(
            "INSERT OR REPLACE INTO provider_configs(provider_id,base_url,model,timeout_seconds,enabled,updated_at)"
            " VALUES(?,?,?,?,1,datetime('now'))",
            (config.provider_id, config.base_url, config.model, config.timeout_seconds),
        )
    return {"provider_id": config.provider_id, "configured": True, "api_key": "***"}


@app.post("/api/providers/test", dependencies=[Depends(require_token)])
def test_provider(provider_id: str = "openai-compatible"):
    secret_path = data_directory() / "provider-secrets.json"
    if not secret_path.exists():
        raise HTTPException(status_code=400, detail="Provider is not configured")
    secrets = json.loads(secret_path.read_text(encoding="utf-8"))
    config = secrets.get(provider_id)
    if not config:
        raise HTTPException(status_code=404, detail="Provider is not configured")
    provider = OpenAICompatibleProvider(config["base_url"], config["api_key"], config["model"], config["timeout_seconds"])
    return provider.get_status()


@app.post("/api/workflows/plan", dependencies=[Depends(require_token)])
def plan(request: WorkflowRequest):
    validate_local_files(request.input_files)
    return plan_workflow(request.prompt, request.input_files)


@app.post("/api/tasks", dependencies=[Depends(require_token)])
def create_task(request: TaskCreate):
    validate_local_files(request.input_files)
    task = tasks.create(request.task_type, request.provider, request.engine, request.input_files, request.model_id)
    return task


@app.get("/api/tasks", dependencies=[Depends(require_token)])
def list_tasks():
    return tasks.list()


@app.get("/api/tasks/{task_id}", dependencies=[Depends(require_token)])
def get_task(task_id: str):
    try:
        return tasks.get(task_id)
    except KeyError:
        raise HTTPException(status_code=404, detail="Task not found")


@app.post("/api/tasks/{task_id}/cancel", dependencies=[Depends(require_token)])
def cancel_task(task_id: str):
    try:
        return tasks.cancel(task_id)
    except KeyError:
        raise HTTPException(status_code=404, detail="Task not found")


@app.post("/api/tasks/{task_id}/retry", dependencies=[Depends(require_token)])
def retry_task(task_id: str):
    try:
        return tasks.retry(task_id)
    except KeyError:
        raise HTTPException(status_code=404, detail="Task not found")


@app.get("/api/tasks/{task_id}/result", dependencies=[Depends(require_token)])
def task_result(task_id: str):
    try:
        task = tasks.get(task_id)
    except KeyError:
        raise HTTPException(status_code=404, detail="Task not found")
    if task["status"] != "completed":
        raise HTTPException(status_code=409, detail=f"Task is {task['status']}")
    return {"task": task, "output_files": task["output_files"]}


@app.websocket("/api/ws/tasks")
async def task_ws(websocket: WebSocket):
    await websocket.accept()
    token = websocket.query_params.get("token")
    from .security import ACCESS_TOKEN
    if token != ACCESS_TOKEN:
        await websocket.close(code=1008)
        return
    try:
        while True:
            await websocket.receive_text()
            await websocket.send_json({"tasks": tasks.list()})
    except WebSocketDisconnect:
        return
