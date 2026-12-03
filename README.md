# YL AI Studio

Windows local/optional-cloud AI photo and video workstation.

This repository contains the FastAPI backend, WPF/.NET 10 desktop shell, task and model management foundations,
configuration, tests, and Windows packaging scripts for Local AI Studio.

## Build and run

Backend (development):

```bash
python -m pip install -r backend/requirements/backend-requirements.txt
cd backend
python -m uvicorn app.main:app --host 127.0.0.1 --port 8765
```

Backend health:

```bash
curl http://127.0.0.1:8765/api/system/health
```

Desktop build:

```powershell
dotnet restore LocalAIStudio.slnx
dotnet build src/LocalAIStudio.GUI/LocalAIStudio.GUI.csproj -c Release -r win-x64 --self-contained true
```

Publish:

```powershell
powershell -ExecutionPolicy Bypass -File scripts/build.ps1
```

## Tests

```bash
cd backend
python -m pytest tests -q
```

```powershell
dotnet build src/LocalAIStudio.GUI/LocalAIStudio.GUI.csproj -c Release -r win-x64 --self-contained false
```

## Safety and licensing

- The backend listens only on `127.0.0.1`.
- API operations require a random local token.
- Cloud API keys are stored outside SQLite in a local protected secrets file.
- Face/video synthesis must only use user-owned or explicitly authorized source material.
- Model and engine weights are not bundled. Registries do not claim a license or RTX compatibility that has not been reviewed.
- Generative image editing, face swapping, LivePortrait animation, ComfyUI, and large model runtimes remain blocked until their official engines and licenses are separately validated and installed.
