# Restore the ORIGINAL frontend (saved before the government-style redesign).
# Usage:  powershell -ExecutionPolicy Bypass -File .\restore-original-frontend.ps1
# Or simply type "original" in the chat and the assistant will run this for you.
$ErrorActionPreference = "Stop"
$root   = $PSScriptRoot
$backup = Join-Path $root "original_frontend_backup"
$target = Join-Path $root "frontend"
if (-not (Test-Path -LiteralPath $backup)) { throw "Backup folder not found: $backup" }
New-Item -ItemType Directory -Force -Path $target | Out-Null
Write-Host "Restoring ORIGINAL frontend from $backup -> $target"
Copy-Item -Path (Join-Path $backup "*") -Destination $target -Recurse -Force
Write-Host "Done. Restart the server (python run.py / uvicorn) and hard-refresh the browser (Ctrl+F5)."
