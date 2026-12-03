from __future__ import annotations

from typing import Any

import httpx


class BaseProvider:
    def get_capabilities(self) -> list[str]:
        raise NotImplementedError

    def validate_config(self) -> None:
        raise NotImplementedError

    def execute(self, request: dict) -> dict:
        raise NotImplementedError

    def get_status(self) -> dict:
        raise NotImplementedError

    def cancel(self, task_id: str) -> None:
        raise NotImplementedError


class OpenAICompatibleProvider(BaseProvider):
    def __init__(self, base_url: str, api_key: str, model: str, timeout_seconds: int = 60) -> None:
        self.base_url = base_url.rstrip("/")
        self.api_key = api_key
        self.model = model
        self.timeout_seconds = timeout_seconds

    def get_capabilities(self) -> list[str]:
        return ["text_chat"]

    def validate_config(self) -> None:
        if not self.base_url.startswith(("http://", "https://")):
            raise ValueError("base_url must be http:// or https://")
        if not self.api_key:
            raise ValueError("api_key is required")
        if not self.model:
            raise ValueError("model is required")

    def execute(self, request: dict) -> dict:
        prompt = request.get("prompt")
        if not isinstance(prompt, str) or not prompt.strip():
            raise ValueError("prompt is required")
        response = httpx.post(
            f"{self.base_url}/chat/completions",
            headers={"Authorization": f"Bearer {self.api_key}", "Content-Type": "application/json"},
            json={"model": self.model, "messages": [{"role": "user", "content": prompt}], "stream": False},
            timeout=self.timeout_seconds,
        )
        response.raise_for_status()
        data = response.json()
        content = data["choices"][0]["message"]["content"]
        return {"provider": "cloud", "adapter": "openai-compatible", "text": content}

    def get_status(self) -> dict:
        try:
            response = httpx.get(
                f"{self.base_url}/models",
                headers={"Authorization": f"Bearer {self.api_key}"},
                timeout=min(self.timeout_seconds, 10),
            )
            return {"available": response.status_code == 200, "status_code": response.status_code}
        except httpx.HTTPError as error:
            return {"available": False, "detail": type(error).__name__}

    def cancel(self, task_id: str) -> None:
        return None
