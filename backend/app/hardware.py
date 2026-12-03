from __future__ import annotations

import os
import platform
import shutil
import subprocess
from pathlib import Path


def read_memory_bytes() -> tuple[int, int]:
    try:
        info = {}
        for line in Path("/proc/meminfo").read_text(encoding="utf-8").splitlines():
            key, value = line.split(":", 1)
            info[key] = int(value.strip().split()[0]) * 1024
        return info.get("MemTotal", 0), info.get("MemAvailable", 0)
    except Exception:
        return 0, 0


def gpu_info() -> dict:
    if not shutil.which("nvidia-smi"):
        return {"available": False, "name": None, "total_vram_mb": None, "driver": None}
    try:
        output = subprocess.check_output(
            [
                "nvidia-smi",
                "--query-gpu=name,memory.total,driver_version",
                "--format=csv,noheader,nounits",
            ],
            text=True,
            timeout=5,
        ).strip()
        name, vram, driver = [part.strip() for part in output.split(",", 2)]
        return {
            "available": True,
            "name": name,
            "total_vram_mb": int(vram),
            "driver": driver,
        }
    except (subprocess.SubprocessError, ValueError):
        return {"available": False, "name": None, "total_vram_mb": None, "driver": None}


def hardware_report() -> dict:
    total_memory, available_memory = read_memory_bytes()
    disk = shutil.disk_usage(Path.cwd())
    return {
        "platform": platform.platform(),
        "processor": platform.processor(),
        "cpu_count": os.cpu_count() or 0,
        "memory_total_mb": round(total_memory / (1024 * 1024)),
        "memory_available_mb": round(available_memory / (1024 * 1024)),
        "disk_free_mb": round(disk.free / (1024 * 1024)),
        "gpu": gpu_info(),
    }
