# Windows startup script for the L4 render VM (mahabharat-ue-l4).
# Runs on every boot; each step is skipped once done. Progress goes to the serial port.
$ErrorActionPreference = "Continue"
$work = "C:\render"
New-Item -ItemType Directory -Force $work | Out-Null
Start-Transcript -Append "$work\startup.log"
function Say($m) { Write-Host "RENDERSTATUS: $m" }

# 1. Hard stop: shut the VM down after 4 hours of uptime, whatever happens.
shutdown.exe /s /t 14400 /c "mahabharat render VM 4h safety stop"

# 2. NVIDIA driver.
if (-not (Test-Path "C:\Windows\System32\nvidia-smi.exe")) {
    $s = "$work\install_gpu_driver.ps1"
    Invoke-WebRequest "https://github.com/GoogleCloudPlatform/compute-gpu-installation/raw/main/windows/install_gpu_driver.ps1" -OutFile $s -UseBasicParsing
    & $s
}

# 3. Epic Games Launcher (sai installs UE 5.9 through it over Remote Desktop).
if (-not (Test-Path "C:\Program Files\Epic Games\Launcher\Portal\Binaries\Win64\EpicGamesLauncher.exe")) {
    $msi = "$work\EpicGamesLauncherInstaller.msi"
    Invoke-WebRequest "https://launcher-public-service-prod06.ol.epicgames.com/launcher/api/installer/download/EpicGamesLauncherInstaller.msi" -OutFile $msi -UseBasicParsing
    Start-Process msiexec.exe -ArgumentList "/i `"$msi`" /qn /norestart" -Wait
}

$ue = "C:\Program Files\Epic Games\UE_5.9\Engine\Binaries\Win64\UnrealEditor.exe"
# Wait (up to 3.5 h) until sai's launcher install of UE 5.9 has finished:
# the editor exe exists and the launcher has registered the install.
$dat = "C:\ProgramData\Epic\UnrealEngineLauncher\LauncherInstalled.dat"
for ($i = 0; $i -lt 420; $i++) {
    $reg = -not (Get-Process EpicGamesLauncher -ErrorAction SilentlyContinue) -or ((Get-ChildItem "C:\Program Files\Epic Games\UE_5.9" -Recurse -File -ErrorAction SilentlyContinue | Where-Object LastWriteTime -gt (Get-Date).AddMinutes(-10) | Measure-Object).Count -eq 0)
    if ((Test-Path $ue) -and $reg) { break }
    if ($i % 10 -eq 0) {
        $sz = 0
        if (Test-Path "C:\Program Files\Epic Games\UE_5.9") {
            $sz = [math]::Round(((Get-ChildItem "C:\Program Files\Epic Games\UE_5.9" -Recurse -File -ErrorAction SilentlyContinue | Measure-Object Length -Sum).Sum / 1GB), 1)
        }
        Say "UE59_WAITING size=${sz}GB"
    }
    Start-Sleep 30
}
if (-not (Test-Path $ue)) { Say "UE59_MISSING_GAVE_UP"; Stop-Transcript; exit 0 }
Say "UE59_PRESENT"

# 4. Forest project (always refresh from the bucket).
$proj = "C:\Users\Public\MahabharataWorld59"
& gcloud storage cp gs://mahabharat-ue-render-07zg/showcase.zip "$work\proj.zip"
Remove-Item $proj -Recurse -Force -ErrorAction SilentlyContinue
Expand-Archive "$work\proj.zip" -DestinationPath $proj -Force
& gcloud storage cp gs://mahabharat-ue-render-07zg/showcase_delta.zip "$work\delta.zip"
if (Test-Path "$work\delta.zip") { Expand-Archive "$work\delta.zip" -DestinationPath $proj -Force; Say "DELTA_APPLIED" }
Say "PROJECT_READY"

# 5. Render with Movie Render Queue (path tracer), headless.
$pre = "C:\Program Files\Epic Games\UE_5.9\Engine\Extras\Redist\en-us\vc_redist.x64.exe"
if ((Test-Path $pre) -and -not (Test-Path "$work\prereq_done.txt")) {
    Start-Process $pre -ArgumentList "/install /quiet /norestart" -Wait
    "ok" | Out-File "$work\prereq_done.txt"
    Say "PREREQS_INSTALLED"
}
if (-not (Test-Path "$work\render_showcase_v2_done.txt")) {
    New-Item -ItemType Directory -Force "$work\out_showcase" | Out-Null
    Say "RENDER_START $(Get-Date -Format s)"
    $uargs = @(
        "`"$proj\MahabharataWorld59.uproject`"", "/Game/Showcase/L_AssetShowcase", "-game",
        "-LevelSequence=/Game/Showcase/LS_AssetShowcase",
        "-MoviePipelineConfig=/Game/Showcase/MRQ_AssetShowcase_Lumen",
        "-windowed", "-resx=1280", "-resy=720", "-RenderOffscreen",
        "-unattended", "-nosplash", "-nosound", "-log", "-dx12", "-sm6"
    )
    $pr = Start-Process $ue -ArgumentList ($uargs -join " ") -Wait -PassThru
    Say "UE_EXIT code=$($pr.ExitCode)"
    $n = (Get-ChildItem "$work\out_showcase" -Filter *.png -ErrorAction SilentlyContinue | Measure-Object).Count
    Say "RENDER_END frames=$n $(Get-Date -Format s)"
    Copy-Item "$proj\Saved\Logs\*.log" "$work\out_showcase\" -ErrorAction SilentlyContinue
    Get-ChildItem "$proj\Saved\Logs\*.log" -ErrorAction SilentlyContinue | ForEach-Object { Get-Content $_.FullName -Tail 15 | ForEach-Object { Say "LOG $_" } }
    & gcloud storage cp -r "$work\out_showcase" gs://mahabharat-ue-render-07zg/render_out_showcase_v2/
    if ($n -gt 0) { "done" | Out-File "$work\render_showcase_v2_done.txt" }
    Say "UPLOADED frames=$n"
    if ($n -gt 0) { shutdown.exe /a; shutdown.exe /s /t 60 /c "render finished" }
}
Stop-Transcript
