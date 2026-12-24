<#
.SYNOPSIS
    Lance le binaire natif Rust/Tauri Universal World Graph V1.38 (Univers, Stack Obsidia & Apprentissage continu).
.DESCRIPTION
    Verifie automatiquement la compatibilite V1.38 du serveur sur 127.0.0.1:8765 (/v1/obsidia/v138/comprehension-log).
    Si un ancien serveur tourne deja ou si aucun serveur n'est lance, Rust demarre automatiquement son propre
    serveur local lecture seule + gestion des campagnes derivees (FREEZE=HOLD, KX108=UNCHANGED, sans AGY).
#>
param(
    [switch]$Rebuild
)
$ErrorActionPreference = "Stop"
$RepoRoot = Split-Path -Parent $PSScriptRoot
$ExePath = Join-Path $RepoRoot "apps\uwg-explorer-rust\src-tauri\target\release\uwg-knowledge-explorer.exe"

if ($Rebuild -or (-not (Test-Path $ExePath))) {
    Write-Host "Compilation release Rust/Tauri V1.38..." -ForegroundColor Cyan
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
Write-Host "UWG Knowledge Explorer V1.38 lance (onglets Univers de la connaissance, Stack Obsidia & Apprentissage autonome · boucle retroactive · FREEZE=HOLD · KX108=UNCHANGED)." -ForegroundColor Green
