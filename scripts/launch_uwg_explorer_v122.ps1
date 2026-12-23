# Single-command launcher for UWG Knowledge Explorer V1.22.3 (Rust / Tauri v2)
# Automatically verifies whether 127.0.0.1:8765 runs a compatible V1.22.3 server
# (supporting /v1/obsidia/v122/stack-scope); if an older server occupies 8765,
# the Rust binary automatically starts a compatible local read-only server on a free loopback port.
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
Remove-Item Env:UWG_API_URL -ErrorAction SilentlyContinue
Start-Process -FilePath $ExePath
Write-Host "UWG Knowledge Explorer V1.22.3 lancé (lecture seule · vérification automatique compatibilité serveur Stack Obsidia)." -ForegroundColor Green
