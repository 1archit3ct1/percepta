# wsl-launch.ps1 — Autonomous Video Intelligence WSL2 GPU launcher
# Registers and launches the WSL2 distro, runs setup.sh on first launch.
param(
    [string]$DistroName = "NextAura-AVI",
    [string]$InstallPath = "$env:USERPROFILE\WSL\NextAura-AVI"
)

$ErrorActionPreference = "Stop"

# Copy .wslconfig to user profile
$wslConfigSrc = Join-Path $PSScriptRoot ".wslconfig"
$wslConfigDst = Join-Path $env:USERPROFILE ".wslconfig"
if (-not (Test-Path $wslConfigDst)) {
    Copy-Item $wslConfigSrc $wslConfigDst
    Write-Host "[wsl-launch] .wslconfig installed to $wslConfigDst"
}

# Check if distro is already registered
$distros = wsl --list --quiet 2>$null
if ($distros -notcontains $DistroName) {
    Write-Host "[wsl-launch] Registering distro: $DistroName"
    if (-not (Test-Path $InstallPath)) { New-Item -ItemType Directory -Path $InstallPath | Out-Null }
    wsl --import $DistroName $InstallPath "$PSScriptRoot\ubuntu-base.tar.gz" --version 2
    Write-Host "[wsl-launch] Running first-time setup..."
    wsl -d $DistroName -- bash /mnt/host/setup.sh
} else {
    Write-Host "[wsl-launch] Distro $DistroName already registered. Starting..."
}

wsl -d $DistroName
