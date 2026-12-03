from pathlib import Path

from fastapi.testclient import TestClient
from PIL import Image

from app.main import app
from app.security import ACCESS_TOKEN


client = TestClient(app)


def test_health_is_local():
    response = client.get("/api/system/health")
    assert response.status_code == 200
    assert response.json()["listen"] == "127.0.0.1"


def test_auth_rejects_missing_token():
    response = client.get("/api/system/hardware")
    assert response.status_code == 401


def test_hardware_report_works_with_token():
    response = client.get("/api/system/hardware", headers={"X-Local-AI-Token": ACCESS_TOKEN})
    assert response.status_code == 200
    body = response.json()
    assert "cpu_count" in body
    assert "memory_total_mb" in body


def test_model_registry_does_not_claim_verified_weights():
    response = client.get("/api/models", headers={"X-Local-AI-Token": ACCESS_TOKEN})
    assert response.status_code == 200
    assert all(model["commercial_use"] in {"unknown", "yes", "no"} for model in response.json())
    assert all(model["redistribution"] in {"unknown", "yes", "no"} for model in response.json())


def test_real_image_upscale(tmp_path: Path):
    source = tmp_path / "sample.png"
    Image.new("RGB", (16, 12), (40, 100, 180)).save(source)
    response = client.post(
        "/api/image/upscale",
        params={"input_file": str(source), "scale": 2},
        headers={"X-Local-AI-Token": ACCESS_TOKEN},
    )
    assert response.status_code == 200
    task = response.json()
    assert task["status"] == "completed"
    assert len(task["output_files"]) == 1
    with Image.open(task["output_files"][0]) as image:
        assert image.size == (32, 24)


def test_real_face_detection_returns_count_and_engine(tmp_path: Path):
    source = tmp_path / "plain.jpg"
    Image.new("RGB", (160, 120), (210, 210, 210)).save(source)
    with source.open("rb") as stream:
        response = client.post(
            "/api/face/detect",
            files={"file": ("plain.jpg", stream, "image/jpeg")},
            headers={"X-Local-AI-Token": ACCESS_TOKEN},
        )
    assert response.status_code == 200
    body = response.json()
    assert body["engine"] == "opencv-haar"
    assert isinstance(body["count"], int)
    assert isinstance(body["faces"], list)


def test_missing_face_recognition_engine_is_explicitly_blocked():
    response = client.post(
        "/api/face/recognize",
        files={"file": ("face.jpg", b"not-used", "image/jpeg")},
        headers={"X-Local-AI-Token": ACCESS_TOKEN},
    )
    assert response.status_code == 501
