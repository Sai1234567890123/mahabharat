# Sets up a Windows 11 GPU workstation (first written for Naveen's RTX 5090) for the Mahabharat studio. Free tools only.
# No cloud account, key or login is touched: the paid cloud scripts (studio/tools/gen_*.py) stay with sai.
#
# Run in PowerShell (not as admin unless asked), with Blender and Unreal closed:
#   powershell -ExecutionPolicy Bypass -File install_workstation.ps1                 (clones the repo to C:\dev\mahabharat if missing)
#   powershell -ExecutionPolicy Bypass -File install_workstation.ps1 -RepoDir D:\dev\mahabharat
#   powershell -ExecutionPolicy Bypass -File install_workstation.ps1 -CheckOnly      (only prints what is installed)
#
# Safe to run again: each step skips what is already there. It never deletes anything.
# Still by hand afterwards: Unreal Engine 5.8 in the Epic Games Launcher, the MahabharataWorld project (copied from sai),
# ComfyUI and TRELLIS.2 (see the workstation guide, section 4).
param(
    [string]$RepoDir = "C:\dev\mahabharat",
    [switch]$CheckOnly
)
$ErrorActionPreference = "Stop"
$RepoUrl = "https://github.com/Sai1234567890123/mahabharat.git"

function Have($cmd) { [bool](Get-Command $cmd -ErrorAction SilentlyContinue) }
function Step($t) { Write-Host ""; Write-Host "== $t" -ForegroundColor Cyan }
function WingetInstall($id, $cmd) {
    if ($cmd -and (Have $cmd)) { Write-Host "   $id already installed"; return }
    winget install --id $id -e --accept-source-agreements --accept-package-agreements
}
function RefreshPath {
    $env:Path = [Environment]::GetEnvironmentVariable("Path", "Machine") + ";" + [Environment]::GetEnvironmentVariable("Path", "User")
}
function FindBlender {
    if (Have "blender") { return (Get-Command blender).Source }
    $c = Get-ChildItem "C:\Program Files\Blender Foundation" -Recurse -Filter blender.exe -ErrorAction SilentlyContinue |
         Sort-Object FullName -Descending | Select-Object -First 1
    if ($c) { return $c.FullName } else { return $null }
}

function Report {
    Step "What is installed"
    $smi = Get-Command nvidia-smi -ErrorAction SilentlyContinue
    if ($smi) { nvidia-smi --query-gpu=name,driver_version,memory.total --format=csv,noheader } else { Write-Host "   nvidia-smi MISSING (install the NVIDIA Studio driver)" }
    $lp = (Get-ItemProperty HKLM:\SYSTEM\CurrentControlSet\Control\FileSystem -Name LongPathsEnabled -ErrorAction SilentlyContinue).LongPathsEnabled
    Write-Host ("   Windows long paths: " + $(if ($lp -eq 1) { "on" } else { "OFF (see the note at the end)" }))
    foreach ($t in "git", "py", "node", "npm", "gh", "ffmpeg", "wsl") {
        Write-Host ("   {0,-8} {1}" -f $t, $(if (Have $t) { "ok" } else { "MISSING" }))
    }
    $b = FindBlender
    if ($b) { $v = & $b -b --factory-startup --python-expr "import bpy; print('BLENDER_VERSION', bpy.app.version_string)" 2>$null | Select-String BLENDER_VERSION
              Write-Host "   blender  $v  ($b)"; if ("$v" -notmatch " 5\.3") { Write-Host "   WARNING: the repo's .blend files are saved in Blender 5.3; use 5.3." -ForegroundColor Yellow } }
    else { Write-Host "   blender  MISSING" }
    $ue = Get-ChildItem "C:\Program Files\Epic Games" -Directory -Filter "UE_5.*" -ErrorAction SilentlyContinue | ForEach-Object Name
    Write-Host ("   Unreal   " + $(if ($ue) { $ue -join ", " } else { "not found (install UE 5.8 in the Epic Games Launcher)" }))
    $tools = Join-Path $env:USERPROFILE "studio-tools"
    $rh = Get-ChildItem $tools -Recurse -Filter rhubarb.exe -ErrorAction SilentlyContinue | Select-Object -First 1
    Write-Host ("   rhubarb  " + $(if ($rh) { "ok" } else { "MISSING" }))
    $py = Join-Path $RepoDir ".venv\Scripts\python.exe"
    if (Test-Path $py) { & $py -c "import importlib
for m in ['bpy','numpy','PIL','scipy','soundfile','opentimelineio']:
    try:
        x = importlib.import_module(m); print('   %-15s ok %s' % (m, getattr(x, '__version__', '')))
    except Exception as e:
        print('   %-15s MISSING (%s)' % (m, e.__class__.__name__))" }
    else { Write-Host "   repo venv not found at $py" }
}

if ($CheckOnly) { Report; exit 0 }

if ($RepoDir -match "OneDrive") { throw "Keep the repo out of OneDrive (syncing corrupts .blend and Unreal files). Pick e.g. C:\dev\mahabharat." }

Step "Tools from winget: Git, Python 3.13, Node.js LTS, GitHub CLI, Blender, Epic Games Launcher"
WingetInstall "Git.Git" "git"
WingetInstall "Python.Python.3.13" "py"
WingetInstall "OpenJS.NodeJS.LTS" "node"
WingetInstall "GitHub.cli" "gh"
if (-not (FindBlender)) { WingetInstall "BlenderFoundation.Blender" $null }
if (-not (Test-Path "C:\Program Files (x86)\Epic Games\Launcher")) { WingetInstall "EpicGames.EpicGamesLauncher" $null }
RefreshPath

Step "Git settings (long paths; no credentials are stored by this script)"
git config --global core.longpaths true

Step "Repo at $RepoDir"
if (Test-Path (Join-Path $RepoDir ".git")) {
    Write-Host "   already cloned; not pulling (your branch and changes are left as they are)"
} else {
    New-Item -ItemType Directory -Force -Path (Split-Path $RepoDir) | Out-Null
    Write-Host "   Git Credential Manager may open a browser to sign you in to GitHub with YOUR account."
    git clone --filter=blob:none $RepoUrl $RepoDir
}
Set-Location $RepoDir

Step "Python 3.13 venv and studio packages (bpy 5.3.0, numpy, Pillow, scipy, soundfile, OpenTimelineIO)"
if (-not (Test-Path ".venv\Scripts\python.exe")) { py -3.13 -m venv .venv }
& .venv\Scripts\python.exe -m pip install --upgrade pip
& .venv\Scripts\python.exe -m pip install -r studio\setup\requirements.txt

Step "Studio tools: Krita, FFmpeg, Java 21, Rhubarb (studio\setup\install_pc.ps1)"
$tools = Join-Path $env:USERPROFILE "studio-tools"
if ((Have "ffmpeg") -and (Get-ChildItem $tools -Recurse -Filter rhubarb.exe -ErrorAction SilentlyContinue)) {
    Write-Host "   already installed"
} else {
    powershell -ExecutionPolicy Bypass -File studio\setup\install_pc.ps1
    Write-Host "   (The SheepIt page it opens can be closed: the RTX 5090 replaces the render farm.)"
}
RefreshPath

Step "Playwright + Chromium (only for recording HTML animatics)"
if (-not (Test-Path "node_modules\playwright")) { npm install --no-save playwright; npx playwright install chromium }
else { Write-Host "   already installed" }

Step "GPU render benchmark (EEVEE, 960x540, 8 samples) -> $RepoDir\eevee_test.png"
$b = FindBlender
if ($b) { & $b -b --factory-startup --python studio\setup\eevee_test.py -- (Join-Path $RepoDir "eevee_test.png") 2>&1 | Select-String "EEVEE frame" }

Report

Write-Host ""
Write-Host "Next, by hand:" -ForegroundColor Green
Write-Host " 1. Long paths, if OFF above: in an ADMIN PowerShell run"
Write-Host "    New-ItemProperty -Path HKLM:\SYSTEM\CurrentControlSet\Control\FileSystem -Name LongPathsEnabled -Value 1 -PropertyType DWORD -Force"
Write-Host " 2. Epic Games Launcher: sign in with your own Epic account, install Unreal Engine 5.8, enable the Python Editor Script Plugin."
Write-Host " 3. Get MahabharataWorld from sai and put it in C:\UE\MahabharataWorld (not OneDrive)."
Write-Host " 4. Blender: Preferences > System > Cycles Render Devices > OptiX, tick the RTX 5090."
Write-Host " 5. Work on your own branch: git switch -c naveen/<task>; open a pull request for sai."
