<#
.SYNOPSIS
  Installiert den Skill Trüffelschwein und seine vier Rollen in ein Obsidian-Vault.
.EXAMPLE
  .\installieren.ps1 -Vault "C:\Users\name\OneDrive\Obsidian\MeinVault"
#>
param([Parameter(Mandatory = $true)][string]$Vault)

$ErrorActionPreference = 'Stop'
$quelle = $PSScriptRoot
if (-not (Test-Path $Vault -PathType Container)) { throw "Vault-Ordner nicht gefunden: $Vault" }

$skillZiel = Join-Path $Vault '.claude\skills\trueffelschwein'
$agentZiel = Join-Path $Vault '.claude\agents'
New-Item -ItemType Directory -Force $skillZiel, $agentZiel | Out-Null

# Skill und Skripte kopieren (eine vorhandene interne-begriffe.txt bleibt unberührt)
Copy-Item (Join-Path $quelle 'skills\trueffelschwein\*') $skillZiel -Recurse -Force
Copy-Item (Join-Path $quelle 'agents\*.md') $agentZiel -Force
Write-Host "Skill und Rollen nach $Vault\.claude kopiert."

$liste = Join-Path $skillZiel 'interne-begriffe.txt'
if (-not (Test-Path $liste)) {
    Copy-Item (Join-Path $skillZiel 'interne-begriffe.beispiel.txt') $liste
    Write-Host "interne-begriffe.txt aus der Vorlage angelegt. Bitte mit eigenen Firmen, Kunden, Projekten und Personen füllen."
}

$env:CLAUDE_PROJECT_DIR = (Resolve-Path $Vault).Path
python -I (Join-Path $skillZiel 'scripts\pruefe_vertrauen.py')
Write-Host "Fertig. Neue Claude-Code-Sitzung im Vault starten, damit die Rollen geladen werden."
