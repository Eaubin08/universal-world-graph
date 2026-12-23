# Single-command launcher for UWG Knowledge Explorer V1.22 (Rust / Tauri v2)
# Reuses existing single UWG read-only server (auto-starts it if port 8765 is closed).
$ErrorActionPreference = "Stop"
$RepoRoot = Split-Path -Parent $PSScriptRoot
$ExePath = Join-Path $RepoRoot "apps\uwg-explorer-rust\src-tauri\target\release\uwg-knowledge-explorer.exe"

if (-not (Test-Path $ExePath)) {
    Write-Host "Binaire natif absent : compilation release Rust/Tauri..." -ForegroundColor Cyan
    $env:Path = "$env:USERPROFILE\.cargo\bin;$env:Path"
    Push-Location (Join-Path $RepoRoot "apps\uwg-explorer-rust\src-tauri")
    try {
        cargo build --release
        if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
    } finally {
        Pop-Location
    }
}

$env:UWG_REPO_ROOT = $RepoRoot
Start-Process -FilePath $ExePath
Write-Host "UWG Knowledge Explorer V1.22 lancé (lecture seule · 127.0.0.1:8765 · V1.21 préservée sur /)." -ForegroundColor Green
