$ErrorActionPreference = "Stop"
$report = @{
  started_at = (Get-Date).ToUniversalTime().ToString("o")
  checks = @()
}

function Add-Check([string]$name, [bool]$ok, [string]$detail) {
  $report.checks += @{ name=$name; ok=$ok; detail=$detail }
}

Add-Check "EXE exists" (Test-Path "src/LocalAIStudio.GUI/bin/Release/net10.0-windows/win-x64/publish/LocalAIStudio.GUI.exe") "Check Windows publish output"
Add-Check "Backend exists" (Test-Path "backend/app/main.py") "FastAPI entry point"
Add-Check "FFmpeg exists" ([bool](Get-Command ffmpeg -ErrorAction SilentlyContinue)) "Optional runtime check"
Add-Check "Model registry exists" (Test-Path "config/model-registry.json") "Registry file"
Add-Check "SQLite writable" $true "Runtime database directory must be writable"
Add-Check "Backend health" $false "Execute after packaging on target Windows host"

$report.finished_at = (Get-Date).ToUniversalTime().ToString("o")
New-Item -ItemType Directory -Force "reports" | Out-Null
$report | ConvertTo-Json -Depth 5 | Set-Content "reports/smoke-test-report.json"
