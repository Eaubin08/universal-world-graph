<#
.SYNOPSIS
    UWG V1.35 — Commande locale PowerShell du service autonome Universal World Graph (independant d'AGY).

.DESCRIPTION
    Lance, inspecte, met en pause, reprend, arrete ou alimente le service local autonome UWG V1.35
    sans aucun agent externe, sans cle API cloud, sans modification des parametres Windows / Registre /
    Taches planifiees, et sans mutation de la base canonique (FREEZE=HOLD, KX108=UNCHANGED).

.EXAMPLE
    .\scripts\uwg_autonomous_service.ps1 -Action start
    .\scripts\uwg_autonomous_service.ps1 -Action status
    .\scripts\uwg_autonomous_service.ps1 -Action ingest -Target ".\mon_dossier_local"
    .\scripts\uwg_autonomous_service.ps1 -Action search -Target "graphene supercapacitor"
    .\scripts\uwg_autonomous_service.ps1 -Action journal -Limit 20
    .\scripts\uwg_autonomous_service.ps1 -Action pause
    .\scripts\uwg_autonomous_service.ps1 -Action resume
    .\scripts\uwg_autonomous_service.ps1 -Action stop
#>
[CmdletBinding()]
param(
    [Parameter(Mandatory = $true, Position = 0)]
    [ValidateSet("start", "run", "status", "pause", "resume", "stop", "ingest", "journal", "search", "pilot-cycle", "progress", "campaign", "report")]
    [string]$Action,

    [Parameter(Position = 1)]
    [string]$Target = "",

    [string]$StateDir = "",

    [string]$BudgetConfig = "",

    [int]$MaxItems = 0,

    [string]$StopMode = "MAX_ITEMS",

    [int]$MaxDurationSeconds = 0,

    [int]$BatchSize = 20,

    [double]$MinFreeDiskGb = 10.0,

    [int]$MaxCpuThreads = 2,

    [double]$PollInterval = 1.5,

    [int]$Limit = 25,

    [switch]$Once
)

$ErrorActionPreference = "Stop"
$RepoRoot = Split-Path -Parent $PSScriptRoot
$PyVenv = Join-Path $RepoRoot ".venv\Scripts\python.exe"
$PythonExe = if (Test-Path $PyVenv) { $PyVenv } else { "python" }

# Isolation stricte : aucune connectivite IA externe ni reseau externe dans le service autonome
$env:UWG_EXTERNAL_AI_DISABLED = "1"
$env:UWG_BLOCK_EXTERNAL_NETWORK = "1"
$env:OMP_NUM_THREADS = "$MaxCpuThreads"
$env:OPENBLAS_NUM_THREADS = "$MaxCpuThreads"
$env:MKL_NUM_THREADS = "$MaxCpuThreads"
$env:NUMEXPR_NUM_THREADS = "$MaxCpuThreads"

$ArgsList = @(
    "-m", "worldgraph.autonomous_daemon_v135",
    $Action
)

if ($Target -and ($Action -eq "ingest" -or $Action -eq "search" -or $Action -eq "report")) {
    $ArgsList += $Target
}
if ($StateDir) {
    $ArgsList += @("--state-dir", $StateDir)
}
if ($Action -eq "start" -or $Action -eq "run") {
    $ArgsList += @(
        "--min-free-disk-gb", "$MinFreeDiskGb",
        "--max-cpu-threads", "$MaxCpuThreads",
        "--poll-interval", "$PollInterval"
    )
    if ($Once -and $Action -eq "run") {
        $ArgsList += "--once"
    }
}
if ($Action -eq "journal" -or $Action -eq "search") {
    $ArgsList += @("--limit", "$Limit")
}
if ($Action -eq "pilot-cycle") {
    if ($BudgetConfig) { $ArgsList += @("--budget-config", $BudgetConfig) }
    if ($MaxItems -gt 0) { $ArgsList += @("--max-items", "$MaxItems") }
}
if ($Action -eq "campaign") {
    $ArgsList += @("--stop-mode", $StopMode, "--max-items", "$MaxItems", "--max-duration-seconds", "$MaxDurationSeconds", "--batch-size", "$BatchSize", "--min-free-disk-gb", "$MinFreeDiskGb")
}

Push-Location $RepoRoot
try {
    & $PythonExe @ArgsList
    exit $LASTEXITCODE
}
finally {
    Pop-Location
}
