# AI Employee - Task Scheduler Setup Script
# This script creates a Windows Scheduled Task to run the orchestrator automatically

param(
    [Parameter(Mandatory=$false)]
    [string]$TaskName = "AI_Employee_Orchestrator",

    [Parameter(Mandatory=$false)]
    [string]$Schedule = "AtStartup",  # Options: AtStartup, Daily, Hourly

    [Parameter(Mandatory=$false)]
    [string]$Time = "09:00",  # For Daily schedule

    [Parameter(Mandatory=$false)]
    [switch]$Remove
)

# Get script directory
$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$BatchFile = Join-Path $ScriptDir "start_orchestrator.bat"
$LogDir = Join-Path $ScriptDir "AI_Employee_Vault\Logs"

# Check if running as Administrator
$isAdmin = ([Security.Principal.WindowsPrincipal] [Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)

if (-not $isAdmin) {
    Write-Host "ERROR: This script requires Administrator privileges!" -ForegroundColor Red
    Write-Host "Please run PowerShell as Administrator and try again." -ForegroundColor Yellow
    exit 1
}

# Remove existing task if requested
if ($Remove) {
    Write-Host "Removing scheduled task: $TaskName" -ForegroundColor Yellow
    try {
        Unregister-ScheduledTask -TaskName $TaskName -Confirm:$false -ErrorAction Stop
        Write-Host "✓ Task removed successfully" -ForegroundColor Green
    } catch {
        Write-Host "✗ Task not found or already removed" -ForegroundColor Yellow
    }
    exit 0
}

# Verify batch file exists
if (-not (Test-Path $BatchFile)) {
    Write-Host "ERROR: start_orchestrator.bat not found!" -ForegroundColor Red
    Write-Host "Expected location: $BatchFile" -ForegroundColor Yellow
    exit 1
}

# Create log directory if it doesn't exist
if (-not (Test-Path $LogDir)) {
    New-Item -ItemType Directory -Path $LogDir -Force | Out-Null
}

Write-Host "=== AI Employee Task Scheduler Setup ===" -ForegroundColor Cyan
Write-Host ""
Write-Host "Task Name: $TaskName" -ForegroundColor White
Write-Host "Schedule: $Schedule" -ForegroundColor White
Write-Host "Batch File: $BatchFile" -ForegroundColor White
Write-Host ""

# Remove existing task if it exists
try {
    $existingTask = Get-ScheduledTask -TaskName $TaskName -ErrorAction SilentlyContinue
    if ($existingTask) {
        Write-Host "Removing existing task..." -ForegroundColor Yellow
        Unregister-ScheduledTask -TaskName $TaskName -Confirm:$false
    }
} catch {
    # Task doesn't exist, continue
}

# Create scheduled task action
$action = New-ScheduledTaskAction -Execute $BatchFile -WorkingDirectory $ScriptDir

# Create trigger based on schedule type
switch ($Schedule) {
    "AtStartup" {
        $trigger = New-ScheduledTaskTrigger -AtStartup
        Write-Host "Schedule: Run at system startup" -ForegroundColor Green
    }
    "Daily" {
        $trigger = New-ScheduledTaskTrigger -Daily -At $Time
        Write-Host "Schedule: Run daily at $Time" -ForegroundColor Green
    }
    "Hourly" {
        $trigger = New-ScheduledTaskTrigger -Once -At (Get-Date) -RepetitionInterval (New-TimeSpan -Hours 1)
        Write-Host "Schedule: Run every hour" -ForegroundColor Green
    }
    default {
        Write-Host "ERROR: Invalid schedule type: $Schedule" -ForegroundColor Red
        Write-Host "Valid options: AtStartup, Daily, Hourly" -ForegroundColor Yellow
        exit 1
    }
}

# Create task settings
$settings = New-ScheduledTaskSettingsSet `
    -AllowStartIfOnBatteries `
    -DontStopIfGoingOnBatteries `
    -StartWhenAvailable `
    -RestartCount 3 `
    -RestartInterval (New-TimeSpan -Minutes 5) `
    -ExecutionTimeLimit (New-TimeSpan -Hours 0)  # No time limit

# Get current user
$principal = New-ScheduledTaskPrincipal -UserId $env:USERNAME -LogonType Interactive -RunLevel Highest

# Register the task
try {
    Register-ScheduledTask `
        -TaskName $TaskName `
        -Action $action `
        -Trigger $trigger `
        -Settings $settings `
        -Principal $principal `
        -Description "AI Employee Orchestrator - Monitors Gmail, LinkedIn, and file system" `
        -ErrorAction Stop | Out-Null

    Write-Host ""
    Write-Host "✓ Scheduled task created successfully!" -ForegroundColor Green
    Write-Host ""
    Write-Host "Task Details:" -ForegroundColor Cyan
    Write-Host "  - Name: $TaskName" -ForegroundColor White
    Write-Host "  - Status: Ready" -ForegroundColor White
    Write-Host "  - User: $env:USERNAME" -ForegroundColor White
    Write-Host "  - Auto-restart on failure: Yes (3 attempts)" -ForegroundColor White
    Write-Host ""
    Write-Host "Management Commands:" -ForegroundColor Cyan
    Write-Host "  Start now:    Start-ScheduledTask -TaskName '$TaskName'" -ForegroundColor White
    Write-Host "  Stop:         Stop-ScheduledTask -TaskName '$TaskName'" -ForegroundColor White
    Write-Host "  Disable:      Disable-ScheduledTask -TaskName '$TaskName'" -ForegroundColor White
    Write-Host "  Enable:       Enable-ScheduledTask -TaskName '$TaskName'" -ForegroundColor White
    Write-Host "  Remove:       .\setup_scheduler.ps1 -Remove" -ForegroundColor White
    Write-Host ""
    Write-Host "View in Task Scheduler: taskschd.msc" -ForegroundColor Yellow
    Write-Host ""

    # Ask if user wants to start now
    $response = Read-Host "Start the task now? (Y/N)"
    if ($response -eq "Y" -or $response -eq "y") {
        Start-ScheduledTask -TaskName $TaskName
        Write-Host "✓ Task started!" -ForegroundColor Green
        Write-Host "Check logs in: $LogDir" -ForegroundColor Yellow
    }

} catch {
    Write-Host ""
    Write-Host "✗ Failed to create scheduled task!" -ForegroundColor Red
    Write-Host "Error: $_" -ForegroundColor Red
    exit 1
}
