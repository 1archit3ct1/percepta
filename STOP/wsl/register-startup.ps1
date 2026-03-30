# register-startup.ps1 — Registers wsl-launch.ps1 as a Windows startup task
param([string]$RepoName = "NextAura-AVI")

$taskName   = "NextAura-WSL-$RepoName"
$scriptPath = Join-Path $PSScriptRoot "wsl-launch.ps1"
$action     = New-ScheduledTaskAction -Execute "powershell.exe" `
                -Argument "-NonInteractive -WindowStyle Hidden -File `"$scriptPath`""
$trigger    = New-ScheduledTaskTrigger -AtLogOn
$settings   = New-ScheduledTaskSettingsSet -ExecutionTimeLimit (New-TimeSpan -Minutes 5)

Register-ScheduledTask -TaskName $taskName -Action $action `
    -Trigger $trigger -Settings $settings -RunLevel Highest -Force

Write-Host "[startup] Task '$taskName' registered — WSL2 GPU env will launch at login."
