$ErrorActionPreference = "Stop"
python -m pytest backend/tests -q
dotnet test LocalAIStudio.sln -c Release
