<#
.SYNOPSIS
    Opt-in launcher for Ollama with Intel iGPU Vulkan acceleration (OBSIDIA GPU COMPUTE V1.23).
.DESCRIPTION
    Does NOT modify Windows system environment variables or interrupt any existing Ollama instance
    unless explicitly pointed to port 11434 by the user. By default starts an isolated Vulkan GPU
    Ollama endpoint on 127.0.0.1:11435 with BOTH required flags discovered in Ollama 0.40.21:
      - OLLAMA_VULKAN=1
      - OLLAMA_IGPU_ENABLE=1
#>
param(
    [int]$Port = 11435,
    [string]$BindHost = "127.0.0.1"
)

$ErrorActionPreference = "Stop"

$env:OLLAMA_HOST = "${BindHost}:${Port}"
$env:OLLAMA_VULKAN = "1"
$env:OLLAMA_IGPU_ENABLE = "1"

Write-Host "[OBSIDIA GPU COMPUTE] Lancement Ollama Vulkan iGPU (Intel UHD Graphics)" -ForegroundColor Cyan
Write-Host "  OLLAMA_HOST        = $env:OLLAMA_HOST"
Write-Host "  OLLAMA_VULKAN      = $env:OLLAMA_VULKAN"
Write-Host "  OLLAMA_IGPU_ENABLE = $env:OLLAMA_IGPU_ENABLE"
Write-Host "  Pour verifier le placement GPU : `$env:OLLAMA_HOST='$($env:OLLAMA_HOST)'; ollama ps" -ForegroundColor Green

& ollama serve
