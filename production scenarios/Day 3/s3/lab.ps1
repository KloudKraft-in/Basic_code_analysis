<#
.SYNOPSIS
  PRD-INC-303 harness - "Multi-Tier Outage - Distributed Trace & Developer Escalation" (Windows)
#>
param([Parameter(Position = 0)][ValidateSet('start', 'check', 'reset', 'help')][string]$Action = 'help')

. (Join-Path (Split-Path (Split-Path $PSScriptRoot -Parent) -Parent) 'common\lab-common.ps1')

if ($Action -eq 'help') { Write-Host "Usage: .\lab.ps1 [start|check|reset|help]" }
else { Invoke-LabEngine 'D3-3' $Action }
