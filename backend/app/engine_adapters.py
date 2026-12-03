from __future__ import annotations

import subprocess
from pathlib import Path
from typing import Any

from PIL import Image


class BaseEngine:
    def initialize(self, config: dict) -> None:
        raise NotImplementedError

    def health_check(self) -> dict:
        raise NotImplementedError

    def get_capabilities(self) -> list[str]:
        raise NotImplementedError

    def validate_input(self, request: dict) -> None:
        raise NotImplementedError

    def execute(self, task: dict) -> dict:
        raise NotImplementedError

    def cancel(self, task_id: str) -> None:
        raise NotImplementedError

    def unload(self) -> None:
        raise NotImplementedError


class PillowImageEngine(BaseEngine):
    def initialize(self, config: dict) -> None:
        self.initialized = True

    def health_check(self) -> dict:
        return {"available": True, "engine": "pillow", "detail": "Basic local image operations"}

    def get_capabilities(self) -> list[str]:
        return ["image_upscale", "image_grayscale_preview", "image_format_convert"]

    def validate_input(self, request: dict) -> None:
        source = request.get("input_file")
        if not source or not Path(source).is_file():
            raise ValueError("A valid input_file is required")

    def execute(self, task: dict) -> dict:
        source = Path(task["input_file"])
        output_dir = source.parent / "studio-output"
        output_dir.mkdir(parents=True, exist_ok=True)
        with Image.open(source) as image:
            scale = max(1, min(4, int(task.get("scale", 2))))
            output = image.convert("RGB").resize(
                (image.width * scale, image.height * scale),
                Image.Resampling.LANCZOS,
            )
            output_path = output_dir / f"{source.stem}_upscaled_{scale}x.png"
            output.save(output_path)
        return {"output_files": [str(output_path)], "engine": "pillow"}

    def cancel(self, task_id: str) -> None:
        return None

    def unload(self) -> None:
        return None


class FFmpegEngine(BaseEngine):
    def __init__(self) -> None:
        import shutil
        self.ffmpeg = shutil.which("ffmpeg")

    def initialize(self, config: dict) -> None:
        self.initialized = True

    def health_check(self) -> dict:
        return {"available": self.ffmpeg is not None, "engine": "ffmpeg", "detail": self.ffmpeg or "ffmpeg not installed"}

    def get_capabilities(self) -> list[str]:
        return ["video_probe", "video_extract_frames", "video_export"]

    def validate_input(self, request: dict) -> None:
        source = request.get("input_file")
        if not source or not Path(source).is_file():
            raise ValueError("A valid input_file is required")
        if not self.ffmpeg:
            raise RuntimeError("FFmpeg is not installed")

    def execute(self, task: dict) -> dict:
        source = Path(task["input_file"])
        output_dir = source.parent / "studio-output"
        output_dir.mkdir(parents=True, exist_ok=True)
        output = output_dir / f"{source.stem}_export.mp4"
        subprocess.run(
            [self.ffmpeg, "-y", "-i", str(source), "-map", "0:v:0", "-map", "0:a?", "-c:v", "libx264", "-c:a", "aac", str(output)],
            check=True,
            timeout=task.get("timeout_seconds", 3600),
        )
        return {"output_files": [str(output)], "engine": "ffmpeg"}

    def cancel(self, task_id: str) -> None:
        return None

    def unload(self) -> None:
        return None
