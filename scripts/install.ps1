<#
.SYNOPSIS
    Install or uninstall DevKit-OpenCode v2.0 skills, slash commands, and multi-agent rules/config.

.DESCRIPTION
    Supports Global or Project installation across OpenCode, Claude Code, Cursor, Antigravity,
    Windsurf, and Codex CLI, with skill profiles (all, core, web, student), --symlink, --dry-run,
    --uninstall, and non-destructive config merging.
#>
[CmdletBinding()]
param(
    [ValidateSet("opencode", "claude", "cursor", "antigravity", "windsurf", "codex", "all")]
    [string]$Agent = "opencode",

    [ValidateSet("all", "core", "web", "student")]
    [string]$SkillProfile = "all",

    [ValidateSet("Global", "Project")]
    [string]$Scope = "Global",

    [string]$ProjectDir = (Get-Location).Path,

    [string]$TargetDir = "",

    [switch]$CoreOnly,

    [switch]$Symlink,

    [switch]$DryRun,

    [switch]$Uninstall,

    [switch]$SkipConfig,

    [switch]$NoCommands
)

$ErrorActionPreference = "Stop"

$RepoRoot = Split-Path -Parent $PSScriptRoot
$EffectiveProfile = if ($CoreOnly) { "core" } else { $SkillProfile }

$PythonCmd = $null
if (Get-Command python -ErrorAction SilentlyContinue) {
    $PythonCmd = "python"
} elseif (Get-Command python3 -ErrorAction SilentlyContinue) {
    $PythonCmd = "python3"
}

if ($null -ne $PythonCmd -and (Test-Path (Join-Path $RepoRoot "devkit_cli"))) {
    $ScopeLower = $Scope.ToLowerInvariant()
    $PyArgs = @("-m", "devkit_cli")
    if ($Uninstall) {
        $PyArgs += @("uninstall", "--agent", $Agent, "--scope", $ScopeLower)
    } else {
        $PyArgs += @("install", "--agent", $Agent, "--scope", $ScopeLower, "--profile", $EffectiveProfile)
        if ($Symlink) { $PyArgs += "--symlink" }
        if ($SkipConfig) { $PyArgs += "--skip-config" }
        if ($NoCommands) { $PyArgs += "--no-commands" }
    }
    if ($ScopeLower -eq "project") {
        $PyArgs += @("--project-dir", $ProjectDir)
    }
    if (-not [string]::IsNullOrWhiteSpace($TargetDir)) {
        $PyArgs += @("--target", $TargetDir)
    }
    if ($DryRun) {
        $PyArgs += "--dry-run"
    }

    $PreviousPythonPath = $env:PYTHONPATH
    try {
        if ([string]::IsNullOrWhiteSpace($PreviousPythonPath)) {
            $env:PYTHONPATH = $RepoRoot
        } else {
            $env:PYTHONPATH = "$RepoRoot;$PreviousPythonPath"
        }
        & $PythonCmd @PyArgs
        if ($LASTEXITCODE -ne 0) {
            exit $LASTEXITCODE
        }
        return
    } finally {
        $env:PYTHONPATH = $PreviousPythonPath
    }
}

# Standalone PowerShell fallback when Python is unavailable (OpenCode only)
if ($Agent -ne "opencode" -or $Uninstall) {
    throw "Python 3.10+ is required for multi-agent ($Agent) or -Uninstall mode."
}

$CoreSkills = @(
    "grill-me",
    "project-planner",
    "systematic-debugging",
    "verification-before-done",
    "tdd-workflow",
    "code-review",
    "security-review",
    "git-commit",
    "readme-generator"
)

if (-not [string]::IsNullOrWhiteSpace($TargetDir)) {
    $SkillsDest = Join-Path $TargetDir "skills"
    $CommandsDest = Join-Path $TargetDir "commands"
    $ConfigRoot = $TargetDir
} elseif ($Scope -eq "Project") {
    $SkillsDest = Join-Path $ProjectDir ".opencode\skills"
    $CommandsDest = Join-Path $ProjectDir ".opencode\commands"
    $ConfigRoot = $ProjectDir
} else {
    $BaseGlobal = Join-Path $env:USERPROFILE ".config\opencode"
    $SkillsDest = Join-Path $BaseGlobal "skills"
    $CommandsDest = Join-Path $BaseGlobal "commands"
    $ConfigRoot = $BaseGlobal
}

function Copy-WithBackup {
    param(
        [Parameter(Mandatory = $true)][string]$Source,
        [Parameter(Mandatory = $true)][string]$Destination
    )
    if ($DryRun) {
        Write-Output "[dry-run] copy $Source -> $Destination"
        return
    }
    if (Test-Path $Destination) {
        $Stamp = Get-Date -Format "yyyyMMdd-HHmmss"
        $BackupPath = "$Destination.bak.$Stamp"
        Copy-Item -Force $Destination $BackupPath
        Write-Output "[backup] $Destination -> $BackupPath"
    }
    Copy-Item -Force $Source $Destination
    Write-Output "[copy]   $Destination"
}

if (-not $DryRun) {
    New-Item -ItemType Directory -Force $SkillsDest | Out-Null
}

$SkillCount = 0
if ($EffectiveProfile -eq "core") {
    foreach ($Skill in $CoreSkills) {
        $Src = Join-Path $RepoRoot "skills\$Skill"
        $Dst = Join-Path $SkillsDest $Skill
        if (-not $DryRun) {
            if (Test-Path $Dst) { Remove-Item -Recurse -Force $Dst }
            Copy-Item -Recurse -Force $Src $Dst
        }
        $SkillCount++
    }
} else {
    Get-ChildItem -Directory (Join-Path $RepoRoot "skills") | ForEach-Object {
        $Dst = Join-Path $SkillsDest $_.Name
        if (-not $DryRun) {
            if (Test-Path $Dst) { Remove-Item -Recurse -Force $Dst }
            Copy-Item -Recurse -Force $_.FullName $Dst
        }
        $SkillCount++
    }
}
Write-Output "[skills] Installed $SkillCount skill(s) into $SkillsDest"

$CmdCount = 0
$CommandsSource = Join-Path $RepoRoot "commands"
if (-not $NoCommands -and (Test-Path $CommandsSource)) {
    if (-not $DryRun) {
        New-Item -ItemType Directory -Force $CommandsDest | Out-Null
    }
    Get-ChildItem -File -Filter "*.md" $CommandsSource | ForEach-Object {
        if (-not $DryRun) {
            Copy-Item -Force $_.FullName (Join-Path $CommandsDest $_.Name)
        }
        $CmdCount++
    }
    Write-Output "[cmds]   Installed $CmdCount slash command(s) into $CommandsDest"
}

if (-not $SkipConfig) {
    if (-not $DryRun) {
        New-Item -ItemType Directory -Force $ConfigRoot | Out-Null
    }
    Copy-WithBackup -Source (Join-Path $RepoRoot "AGENTS.md") -Destination (Join-Path $ConfigRoot "AGENTS.md")
    Copy-WithBackup -Source (Join-Path $RepoRoot "config\opencode.jsonc.example") -Destination (Join-Path $ConfigRoot "opencode.jsonc")
}

Write-Output "Done! Launch OpenCode and verify with /verify or ask which skills are loaded."
