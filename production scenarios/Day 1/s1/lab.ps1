<#
.SYNOPSIS
  PRD-INC-101 harness - "Enterprise Orders Crashing After Midnight Hotfix" (Windows)
#>
param([Parameter(Position = 0)][ValidateSet('start', 'check', 'reset', 'help')][string]$Action = 'help')

. (Join-Path (Split-Path (Split-Path $PSScriptRoot -Parent) -Parent) 'common\lab-common.ps1')

if ($Action -eq 'help') { Write-Host "Usage: .\lab.ps1 [start|check|reset|help]" }
else { Invoke-LabEngine 'D1-1' $Action }
