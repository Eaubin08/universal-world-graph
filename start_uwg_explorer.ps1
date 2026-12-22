param(
    [int]$Port = 8765
)

$ErrorActionPreference = "Stop"
$RepoRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $RepoRoot

# Check if port is already bound; if so, pick next free port cleanly
$inUse = Get-NetTCPConnection -LocalPort $Port -State Listen -ErrorAction SilentlyContinue
if ($inUse) {
    Write-Host "Le port $Port est deja utilise. Recherche d'un port libre..." -ForegroundColor Yellow
    while (Get-NetTCPConnection -LocalPort $Port -State Listen -ErrorAction SilentlyContinue) {
        $Port++
    }
}

$url = "http://127.0.0.1:$Port/"
Write-Host "Demarrage de l'explorateur Universal World Graph (lecture seule) sur $url" -ForegroundColor Cyan
Write-Host "Base canonique : data\canonical\worldgraph.sqlite3 (FREEZE=HOLD, KX108=UNCHANGED)" -ForegroundColor DarkGray

# Open browser after a short delay once listener is ready
Start-Job -ScriptBlock {
    param($targetUrl)
    for ($i = 0; $i -lt 30; $i++) {
        Start-Sleep -Milliseconds 300
        try {
            $resp = Invoke-WebRequest -Uri ($targetUrl + "v1/consumer/contract") -UseBasicParsing -TimeoutSec 2
            if ($resp.StatusCode -eq 200) {
                Start-Process $targetUrl
                break
            }
        } catch {}
    }
} -ArgumentList $url | Out-Null

& "$RepoRoot\.venv\Scripts\python.exe" -m worldgraph.cli serve --enable-http --read-only-consumer --host 127.0.0.1 --port $Port
