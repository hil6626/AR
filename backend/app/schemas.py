from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field


class TaskCreate(BaseModel):
    task_type: str = Field(min_length=1)
    provider: Literal["local", "cloud"] = "local"
    engine: str | None = None
    input_files: list[str] = Field(default_factory=list)
    model_id: str | None = None
    parameters: dict = Field(default_factory=dict)


class ProviderConfig(BaseModel):
    provider_id: str = "openai-compatible"
    base_url: str
    api_key: str
    model: str
    timeout_seconds: int = Field(default=60, ge=5, le=300)


class ProviderSelect(BaseModel):
    provider_id: str


class DownloadRequest(BaseModel):
    model_id: str
    download_url: str
    sha256: str | None = None


class WorkflowRequest(BaseModel):
    prompt: str = Field(min_length=1)
    input_files: list[str] = Field(default_factory=list)
