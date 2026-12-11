<#
.SYNOPSIS
    One overnight render run on this PC: build the queue, show what would run, run until 07:00, check the renders,
    write the report. Guide: docs\NAVEEN_5090_RUNBOOK.md (part 3).

.DESCRIPTION
    Steps, each logged to <output folder>\overnight\<date_time>\:
      0  lock-check  refuses to start if another dispatcher run is going (its lock file is held by a live process)
      1  build       writes the queue to <output folder>\render_queue_overnight.json (your git checkout is not changed)
      2  dry run     prints every command it would start, and what waits on filmed moves
      3  run         works through the queue until -Until (07:00); no new job starts after that time
      4  verify      checks every finished job's frames and videos (verify.md)
      5  report      writes report.md (with the checks in it) to send to sai
    It finds Blender (BLENDER_EXE, then blender on PATH, then C:\Program Files\Blender Foundation\Blender 5.3) and
    Python (the repo's .venv, then py -3, then python). It uploads nothing, deletes nothing and changes no Windows
    setting. To stop after the job that is running: make an empty file named STOP in the output folder.
    Ctrl-C stops at once (the job that was running starts again next time); then run report by hand.

.EXAMPLE
    powershell -NoProfile -ExecutionPolicy Bypass -File .\studio\tools\moves_automation\run_overnight.ps1

.EXAMPLE
    .\studio\tools\moves_automation\run_overnight.ps1 -Until 06:30 -Only A06 -Aspect both

.EXAMPLE
    .\studio\tools\moves_automation\run_overnight.ps1 -PrintScheduledTask
    Prints the commands that would register a nightly Windows Scheduled Task. It registers nothing itself.
#>
[CmdletBinding()]
param(
    [string]$Until = "07:00",
    [ValidateSet("eevee", "cycles")][string]$Engine = "eevee",
    [ValidateSet("16:9", "9:16", "both")][string]$Aspect = "16:9",
    [string]$Only = "",
    [string]$OutRoot = "",
    [string]$CapturesDir = "",
    [string]$Settings = "",
    [string]$Python = "",
    [string]$Blender = "",
    [switch]$NoBuild,
    [switch]$DryRunOnly,
    [switch]$PrintScheduledTask,
    [string]$TaskTime = "23:30"
)

Set-StrictMode -Version 2.0
$ErrorActionPreference = "Stop"

if ($Until -notmatch '^\d{1,2}:\d{2}$') { throw "-Until wants HH:MM, for example 07:00 (got '$Until')" }

$Here = Split-Path -Parent $MyInvocation.MyCommand.Path
$Repo = (Resolve-Path (Join-Path $Here "..\..\..")).Path
$Dispatcher = Join-Path $Here "render_queue_dispatcher.py"
$ScriptPath = $MyInvocation.MyCommand.Path

# ------------------------------------------------------------------------------------------- scheduled task (print only)
if ($PrintScheduledTask) {
    $taskArgs = "-NoProfile -ExecutionPolicy Bypass -File `"$ScriptPath`" -Until $Until -Engine $Engine -Aspect $Aspect"
    if ($OutRoot) { $taskArgs += " -OutRoot `"$OutRoot`"" }
    if ($Settings) { $taskArgs += " -Settings `"$Settings`"" }
    $quotedArgs = $taskArgs.Replace("'", "''")
    Write-Host "Nothing was registered. To run this every night at $TaskTime, paste these lines into PowerShell"
    Write-Host "(as yourself, not as Administrator; the task then runs only while you are logged on, so Blender sees the GPU):"
    Write-Host ""
    Write-Host "`$action   = New-ScheduledTaskAction -Execute 'powershell.exe' -Argument '$quotedArgs' -WorkingDirectory '$Repo'"
    Write-Host "`$trigger  = New-ScheduledTaskTrigger -Daily -At $TaskTime"
    Write-Host "`$settings = New-ScheduledTaskSettingsSet -WakeToRun -StartWhenAvailable -DontStopIfGoingOnBatteries -ExecutionTimeLimit (New-TimeSpan -Hours 10)"
    Write-Host "Register-ScheduledTask -TaskName 'Mahabharat overnight renders' -Action `$action -Trigger `$trigger -Settings `$settings -Description 'run_overnight.ps1: render queue until $Until'"
    Write-Host ""
    Write-Host "To check it:   Get-ScheduledTask -TaskName 'Mahabharat overnight renders'"
    Write-Host "To run it now: Start-ScheduledTask -TaskName 'Mahabharat overnight renders'"
    Write-Host "To remove it:  Unregister-ScheduledTask -TaskName 'Mahabharat overnight renders' -Confirm:`$false"
    exit 0
}

# ------------------------------------------------------------------------------------------------------- find Python
function Test-Python([string]$exe) {
    if (-not $exe) { return $false }
    try {
        $out = & $exe -c "import sys; print(sys.version_info >= (3, 10))" 2>$null
        return ($LASTEXITCODE -eq 0 -and "$out".Trim() -eq "True")
    } catch { return $false }
}

function Find-Python {
    if ($Python) {
        if (Test-Python $Python) { return $Python }
        throw "-Python '$Python' does not run Python 3.10 or newer"
    }
    $venv = Join-Path $Repo ".venv\Scripts\python.exe"
    if ((Test-Path -LiteralPath $venv) -and (Test-Python $venv)) { return $venv }
    $py = Get-Command py -ErrorAction SilentlyContinue
    if ($py) {
        try {
            $exe = (& $py.Source -3 -c "import sys; print(sys.executable)" 2>$null | Select-Object -First 1)
            if ($exe -and (Test-Python "$exe".Trim())) { return "$exe".Trim() }
        } catch { }
    }
    foreach ($name in @("python", "python3")) {
        $c = Get-Command $name -ErrorAction SilentlyContinue
        if ($c -and $c.Source -notmatch "WindowsApps" -and (Test-Python $c.Source)) { return $c.Source }
    }
    throw "Python 3.10 or newer not found. Install Python 3.13 from python.org, or pass -Python C:\path\to\python.exe"
}

# ------------------------------------------------------------------------------------------------------ find Blender
function Find-Blender {
    if ($Blender) {
        if (Test-Path -LiteralPath $Blender) { return (Resolve-Path -LiteralPath $Blender).Path }
        throw "-Blender '$Blender' not found"
    }
    if ($env:BLENDER_EXE -and (Test-Path -LiteralPath $env:BLENDER_EXE)) { return $env:BLENDER_EXE }
    $c = Get-Command blender -ErrorAction SilentlyContinue
    if ($c) { return $c.Source }
    $roots = @()
    if ($env:ProgramFiles) { $roots += (Join-Path $env:ProgramFiles "Blender Foundation") }
    $roots += "C:\Program Files\Blender Foundation"
    $found = @()
    foreach ($r in ($roots | Select-Object -Unique)) {
        if (Test-Path -LiteralPath $r) {
            $found += @(Get-ChildItem -LiteralPath $r -Filter "blender.exe" -Recurse -ErrorAction SilentlyContinue |
                        Select-Object -ExpandProperty FullName)
        }
    }
    $want = @($found | Where-Object { $_ -match "5\.3" } | Sort-Object -Descending)
    if ($want.Count -gt 0) { return $want[0] }
    $any = @($found | Sort-Object -Descending)
    if ($any.Count -gt 0) { return $any[0] }
    return ""
}

$Py = Find-Python
$BlenderExe = Find-Blender
if ($BlenderExe) {
    $env:BLENDER_EXE = $BlenderExe
} else {
    Write-Warning "Blender not found. Blender jobs will show as blocked; set BLENDER_EXE or pass -Blender."
}
$env:PYTHONUTF8 = "1"
$env:PYTHONIOENCODING = "utf-8"
try { [Console]::OutputEncoding = [System.Text.Encoding]::UTF8 } catch { }

# global arguments for every dispatcher command
$CommonArgs = @()
if ($OutRoot) { $CommonArgs += @("--out-root", $OutRoot) }
if ($Settings) { $CommonArgs += @("--settings", $Settings) }
if ($CapturesDir) { $CommonArgs += @("--captures-dir", $CapturesDir) }

# ------------------------------------------------------------------------------------------------------ 0 lock check
$ErrorActionPreference = "Continue"
$lockOut = @(& $Py $Dispatcher @CommonArgs "lock-check" 2>&1 | ForEach-Object { "$_" })
$lockCode = $LASTEXITCODE
$ErrorActionPreference = "Stop"
$lockOut | ForEach-Object { Write-Host $_ }
if ($lockCode -eq 3) {
    Write-Host "Not starting: another render run is going. Wait for it, or stop it (make a STOP file in the output folder)."
    exit 3
}
if ($lockCode -ne 0) { throw "lock-check failed (exit code $lockCode); see the lines above" }
$rootLine = @($lockOut | Where-Object { $_ -like "OUT_ROOT=*" })
if ($rootLine.Count -eq 0) { throw "lock-check did not print the output folder" }
$Root = $rootLine[0].Substring("OUT_ROOT=".Length).Trim()

$Stamp = Get-Date -Format "yyyy-MM-dd_HHmmss"
$LogDir = Join-Path $Root (Join-Path "overnight" $Stamp)
New-Item -ItemType Directory -Force -Path $LogDir | Out-Null
$MainLog = Join-Path $LogDir "overnight.log"
$Queue = Join-Path $Root "render_queue_overnight.json"

function Write-Log([string]$msg) {
    $line = "[{0}] {1}" -f (Get-Date -Format "yyyy-MM-dd HH:mm:ss"), $msg
    Add-Content -LiteralPath $MainLog -Value $line -Encoding UTF8
    Write-Host $line
}

function Invoke-Step([string]$Name, [string[]]$StepArgs) {
    $log = Join-Path $LogDir "$Name.log"
    $shown = ($StepArgs | ForEach-Object { if ($_ -match '\s') { '"' + $_ + '"' } else { $_ } }) -join " "
    Write-Log "== $Name : `"$Py`" $shown"
    $old = $ErrorActionPreference
    $ErrorActionPreference = "Continue"            # Python writing to stderr is not a PowerShell error
    $code = 0
    try {
        & $Py @StepArgs 2>&1 | ForEach-Object {
            if ($_ -is [System.Management.Automation.ErrorRecord]) { $line = $_.Exception.Message } else { $line = "$_" }
            Add-Content -LiteralPath $log -Value $line -Encoding UTF8
            Write-Host $line
        }
        $code = $LASTEXITCODE
    } finally {
        $ErrorActionPreference = $old
    }
    Write-Log "== $Name ended with exit code $code (log: $log)"
    return $code
}

Write-Log "overnight run: repo $Repo"
Write-Log "python $Py"
Write-Log "blender $(if ($BlenderExe) { $BlenderExe } else { 'NOT FOUND' })"
Write-Log "output folder $Root, logs $LogDir"
Write-Log "to stop after the running job: New-Item -ItemType File `"$(Join-Path $Root 'STOP')`""

$onlyArgs = @()
if ($Only) { $onlyArgs = @("--only", $Only) }

# ----------------------------------------------------------------------------------------------------------- 1 build
if ($NoBuild -and (Test-Path -LiteralPath $Queue)) {
    Write-Log "== 1_build skipped (-NoBuild): using $Queue"
} else {
    $code = Invoke-Step "1_build" (@($Dispatcher, "--queue", $Queue) + $CommonArgs +
                                   @("build", "--engine", $Engine, "--aspect", $Aspect))
    if ($code -ne 0) { Write-Log "build failed: stopping."; exit $code }
}

# ------------------------------------------------------------------------------------------------------- 2 dry run
$code = Invoke-Step "2_dry_run" (@($Dispatcher, "--queue", $Queue) + $CommonArgs + @("run", "--dry-run", "--until", $Until) + $onlyArgs)
if ($code -ne 0) { Write-Log "dry run failed: stopping."; exit $code }
if ($DryRunOnly) { Write-Log "-DryRunOnly: nothing was started."; exit 0 }

# ----------------------------------------------------------------------------------------------------------- 3 run
$runCode = Invoke-Step "3_run" (@($Dispatcher, "--queue", $Queue) + $CommonArgs + @("run", "--until", $Until) + $onlyArgs)

# -------------------------------------------------------------------------------------------- 4 verify, 5 report
$verifyCode = Invoke-Step "4_verify" (@($Dispatcher, "--queue", $Queue) + $CommonArgs + @("verify"))
$reportCode = Invoke-Step "5_report" (@($Dispatcher, "--queue", $Queue) + $CommonArgs + @("report", "--reuse-verify"))

$verdict = "finished"
if ($runCode -ne 0) { $verdict = "run ended with exit code $runCode" }
if ($verifyCode -ne 0) { $verdict += "; some renders FAILED the checks (verify.md)" }
if ($reportCode -ne 0) { $verdict += "; the report could not be written" }
Write-Log "overnight run $verdict."
Write-Log "send sai: $(Join-Path $Root 'report.md'), $(Join-Path $Root 'verify.md') and the folder $LogDir"
if ($runCode -ne 0) { exit $runCode }
if ($verifyCode -ne 0) { exit $verifyCode }
exit $reportCode
