# Project status

Target: YL AI Studio V1.0
Platform: Windows 10/11 x64

## Implemented and tested

- FastAPI backend listening on loopback with random local token and SQLite task/data storage.
- Hardware detection, engine status, model registry, provider metadata, workflow planning, task endpoints, and WebSocket task stream.
- Real Pillow 2x image upscale task with generated output file.
- Real local face detection using OpenCV Haar cascades.
- Real FFmpeg export adapter when FFmpeg is available.
- Real HTTP/HTTPS model download with resume support and optional SHA256 verification.
- OpenAI-compatible cloud text provider status and chat execution.
- WPF desktop shell and .NET process/API integration.
- Windows cross-target build and shared C# library builds.

## Blocked / not run

- RTX 4060 real CUDA inference: target Windows/GPU unavailable in the Linux build environment.
- WPF runtime UI: Windows runtime unavailable in the Linux build environment.
- EXE, Inno/MSI installer, signed package, Portable verification, and uninstall verification: no Windows signing or test host.
- FaceFusion, InsightFace pretrained weights, ComfyUI, LivePortrait, Real-ESRGAN, Qwen, SD and video model execution: official engines and weights not yet licensed, installed, or validated.
- Windows DPAPI key storage: implementation pending; current provider secrets use a local 0600-format file and must be integrated with DPAPI for Windows packaging.

## Verification

Latest backend test: `cd backend && python -m pytest tests -q` - 7 passed.
Latest WPF build: `dotnet build src/LocalAIStudio.GUI/LocalAIStudio.GUI.csproj -c Release -r win-x64 --self-contained false` - pass, 0 warnings, 0 errors.
Latest live smoke: loopback health endpoint returned 200; unauthenticated hardware endpoint returned 401.
