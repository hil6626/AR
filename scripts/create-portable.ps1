$ErrorActionPreference = "Stop"
$publish = "src/LocalAIStudio.GUI/bin/Release/net10.0-windows/win-x64/publish"
if (-not (Test-Path $publish)) {
  throw "Windows publish output not found: $publish"
}
New-Item -ItemType Directory -Force "release" | Out-Null
Compress-Archive -Path "$publish/*", "backend", "config", "workflows", "THIRD_PARTY_LICENSES.md", "README.md" `
  -DestinationPath "release/LocalAIStudio-Portable-x64.zip" -Force
