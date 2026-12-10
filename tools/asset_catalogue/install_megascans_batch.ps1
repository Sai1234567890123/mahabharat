<#
.SYNOPSIS
  Installs one batch of free Quixel Megascans picks into the throwaway UE 5.8 project MegascansSample,
  measures each asset on disk, uploads it to the bucket (Nearline), checks the upload, then deletes the
  local copy. Run by sai from PowerShell; each run does one batch.

.EXAMPLE
  powershell -ExecutionPolicy Bypass -File C:\Users\dharm\MahabharatBuild\scratch\MegascansSample\install_megascans_batch.ps1
  powershell -ExecutionPolicy Bypass -File ...\install_megascans_batch.ps1 -Batch 3 -Size 50
  powershell -ExecutionPolicy Bypass -File ...\install_megascans_batch.ps1 -DryRun     # list the picks only

.NOTES
  v2 (2026-11-30). Changes after batch 1's first run:
  - waits for Fab's own "Fab workflow completed/cancelled for asset <id>" log line, then saves the
    imported assets, before measuring (v1 measured too early: 0.1 MB uasset for Sand)
  - one shader compile worker only (v1's editor crashed with ShaderCompileWorker out-of-memory on 8 GB)
  - checks the editor before each asset and restarts it if it has died
  - keeps Windows awake while running and turns off QuickEdit in this console (a click in the window
    no longer pauses the script)
  - keeps Fab's shared parent materials between assets instead of re-copying them every time
  - v1 entries are redone (only "uploaded-v2" counts as done)
  Uses Epic's own Fab plugin tools (FabToolset.InstallFabListing) through ToolsetRegistry in UE 5.8,
  at High (4K) quality. Never touches MahabharataWorld or the UE 5.9 project.
  State (batches_done.txt, sizes.csv, run log) lives in C:\Users\dharm\MahabharatBuild\megascans_state.
  Stops on the first failed upload without deleting anything. Keep the charger plugged in.
#>
param(
    [int]$Batch = 0,
    [int]$Size = 50,
    [switch]$DryRun,
    [string]$Picks = 'C:\Users\dharm\MahabharatBuild\asset_pages\repo\studio\refs\asset-catalogue\megascans_picks.csv',
    [string]$Bucket = 'gs://mahabharat-ue-render-07zg/asset-catalogue/megascans',
    [string]$ThumbDir = 'C:\Users\dharm\OneDrive\Desktop\claude projects\asset-thumbs\MS',
    [int]$MinFreeGB = 15,
    [int]$AssetTimeoutMin = 30,
    [double]$MinFreeCommitGB = 4.5,
    [switch]$TestStart      # start the editor, check Fab answers, close it; installs nothing
)
$ErrorActionPreference = 'Stop'
$Root    = 'C:\Users\dharm\MahabharatBuild\scratch'
$Proj    = Join-Path $Root 'MegascansSample'
$Uproj   = Join-Path $Proj 'MegascansSample.uproject'
$Content = Join-Path $Proj 'Content'
$EdLog   = Join-Path $Proj 'Saved\Logs\MegascansSample.log'
$Bridge  = Join-Path $Root 'bridge'
$Cache   = Join-Path $Root 'FabCache'
$Stage   = Join-Path $Root 'stage'
$State   = 'C:\Users\dharm\MahabharatBuild\megascans_state'
$DoneTxt = Join-Path $State 'batches_done.txt'
$SizesCsv= Join-Path $State 'sizes.csv'
$RunLog  = Join-Path $State 'run.log'
$Flag    = Join-Path $Bridge 'install_enabled.flag'
$Editor  = 'C:\Program Files\Epic Games\UE_5.8\Engine\Binaries\Win64\UnrealEditor.exe'
$DoneTag = 'uploaded-v2'
# Fab's shared parent materials/textures: kept between assets, not counted per asset
$Shared  = @('Python\', 'Fab\Materials\', 'Fab\MaterialFunctions\', 'Fab\Textures\Standard\', 'Fab\Textures\VT\', 'Fab\.version')

foreach ($d in @($State, $Bridge, (Join-Path $Bridge 'cmd'), (Join-Path $Bridge 'out'), $Cache, $Stage)) {
    if (-not (Test-Path $d)) { New-Item -ItemType Directory -Path $d | Out-Null }
}
function Write-Step($m) {
    $line = "[{0}] {1}" -f (Get-Date -Format 'HH:mm:ss'), $m
    Write-Host $line
    [void](Add-Line $RunLog ((Get-Date -Format 'yyyy-MM-dd ') + $line))
}
function Add-Line([string]$path, [string]$text) {
    # state files may be open in a reader (tail, an editor): append with ReadWrite sharing, retry,
    # and never let a failed write stop the run. Returns $true when written.
    $b = (New-Object Text.UTF8Encoding($false)).GetBytes($text + "`r`n")
    for ($k = 0; $k -lt 10; $k++) {
        try {
            $fs = [IO.File]::Open($path, 'Append', 'Write', 'ReadWrite,Delete')
            try { $fs.Write($b, 0, $b.Length) } finally { $fs.Dispose() }
            return $true
        } catch { Start-Sleep -Milliseconds 200 }
    }
    Write-Host "   warning: could not write to $path (file locked); continuing" -ForegroundColor Yellow
    return $false
}
function Get-FreeGB { [math]::Round((Get-PSDrive C).Free / 1GB, 1) }

# ---------- keep awake, no QuickEdit pause ----------
Add-Type -Namespace MS -Name Native -MemberDefinition @'
[DllImport("kernel32.dll")] public static extern uint SetThreadExecutionState(uint esFlags);
[DllImport("kernel32.dll")] public static extern System.IntPtr GetStdHandle(int nStdHandle);
[DllImport("kernel32.dll")] public static extern bool GetConsoleMode(System.IntPtr h, out uint mode);
[DllImport("kernel32.dll")] public static extern bool SetConsoleMode(System.IntPtr h, uint mode);
'@
$ES_CONTINUOUS = [uint32]'0x80000000'; $ES_SYSTEM_REQUIRED = [uint32]1
function Set-KeepAwake([bool]$on) {
    if ($on) { [void][MS.Native]::SetThreadExecutionState($ES_CONTINUOUS -bor $ES_SYSTEM_REQUIRED) }
    else { [void][MS.Native]::SetThreadExecutionState($ES_CONTINUOUS) }
}
function Disable-QuickEdit {
    $h = [MS.Native]::GetStdHandle(-10); $mode = [uint32]0
    if ([MS.Native]::GetConsoleMode($h, [ref]$mode)) {
        # clear ENABLE_QUICK_EDIT_MODE (0x40), keep ENABLE_EXTENDED_FLAGS (0x80)
        [void][MS.Native]::SetConsoleMode($h, (($mode -band (-bnot [uint32]0x40)) -bor [uint32]0x80))
    }
}

# ---------- picks and progress ----------
if (-not (Test-Path $Picks)) { throw "Pick list not found: $Picks" }
$all = @(Import-Csv $Picks)
$done = @{}
if (Test-Path $DoneTxt) {
    $nf = @{}
    foreach ($l in Get-Content $DoneTxt) {
        $p = $l -split "`t"
        # 'skipped-manual' sets a listing aside (e.g. an import that keeps hanging); delete that line to retry it
        if ($p.Count -ge 3 -and ($p[2] -eq $DoneTag -or $p[2] -eq 'skipped-manual')) { $done[$p[0]] = $true }
        # v2.5: a listing Fab answered "Not found" for twice can't be installed; skip it for good
        if ($p.Count -ge 4 -and $p[2] -eq 'install-failed' -and $p[3] -match 'Not found') { $nf[$p[0]] = 1 + [int]$nf[$p[0]] }
    }
    foreach ($k in $nf.Keys) { if ($nf[$k] -ge 2 -and -not $done[$k]) { $done[$k] = $true; $script:Unavailable += ,$k } }
}
$nBatches = [math]::Ceiling($all.Count / $Size)
if ($Batch -le 0) {
    for ($b = 1; $b -le $nBatches; $b++) {
        $slice = $all[(($b - 1) * $Size)..([math]::Min($b * $Size, $all.Count) - 1)]
        if (@($slice | Where-Object { -not $done[$_.listing_id] }).Count -gt 0) { $Batch = $b; break }
    }
    if ($Batch -le 0) { Write-Step "All $($all.Count) picks are done."; exit 0 }
}
$rows = @($all[(($Batch - 1) * $Size)..([math]::Min($Batch * $Size, $all.Count) - 1)])
$todo = @($rows | Where-Object { -not $done[$_.listing_id] })
Write-Step ("Batch {0} of {1}: {2} picks, {3} not done yet. Free disk {4} GB." -f $Batch, $nBatches, $rows.Count, $todo.Count, (Get-FreeGB))
if ($script:Unavailable) { Write-Step ("{0} listings skipped for good because Fab says Not found for them." -f @($script:Unavailable).Count) }

if ($DryRun) {
    $todo | Select-Object row, type, listing_id, title | Format-Table -AutoSize | Out-String -Width 200 | Write-Host
    $todo | Group-Object type | ForEach-Object { Write-Host ("  {0}: {1}" -f $_.Name, $_.Count) }
    Write-Step 'Dry run only: nothing installed, uploaded or deleted.'
    exit 0
}

# ---------- editor bridge ----------
function Invoke-Bridge($cmd, [int]$TimeoutSec = 200) {
    $id = 'b' + [guid]::NewGuid().ToString('N')
    $tmp = Join-Path $Bridge "cmd\$id.tmp"; $out = Join-Path $Bridge "out\$id.json"; $cf = Join-Path $Bridge "cmd\$id.json"
    [IO.File]::WriteAllText($tmp, ($cmd | ConvertTo-Json -Depth 6 -Compress))
    Move-Item $tmp $cf
    $t0 = Get-Date
    while (-not (Test-Path $out)) {
        if (((Get-Date) - $t0).TotalSeconds -gt $TimeoutSec) {
            if (Test-Path $cf) { Remove-Item $cf -Force }
            return @{ ok = $false; error = 'no reply from editor' }
        }
        Start-Sleep -Milliseconds 500
    }
    $r = Get-Content $out -Raw | ConvertFrom-Json; Remove-Item $out
    if ($r.ok -and $r.value -is [string] -and $r.value.Length -gt 0) {
        try { $r | Add-Member -Force -NotePropertyName data -NotePropertyValue ((($r.value | ConvertFrom-Json).returnValue) | ConvertFrom-Json) } catch {}
    }
    return $r
}
function Get-ScratchEditor {
    # the UE 5.8 editor is only ever the scratch one (MahabharataWorld runs on 5.9); by path, since
    # CommandLine can read empty across elevation levels
    Get-Process UnrealEditor -ErrorAction SilentlyContinue | Where-Object { $_.Path -like '*\UE_5.8\*' }
}
function Get-FreeCommitGB { [math]::Round((Get-CimInstance Win32_OperatingSystem).FreeVirtualMemory / 1MB, 1) }
$script:Restarts = 0
function Set-ShaderWorkersOne {
    # 8 GB RAM: one ShaderCompileWorker only (v1 crashed with out-of-memory)
    $ini = Join-Path $Proj 'Config\DefaultEngine.ini'
    $txt = if (Test-Path $ini) { Get-Content $ini -Raw } else { '' }
    if ($txt -notmatch 'NumUnusedShaderCompilingThreads') {
        $cores = [Environment]::ProcessorCount
        Add-Content $ini ("`r`n[DevOptions.Shaders]`r`nNumUnusedShaderCompilingThreads={0}`r`nNumUnusedShaderCompilingThreadsDuringGame={0}`r`n" -f ($cores - 1))
    }
}
function Start-ScratchEditor {
    if (Get-ScratchEditor) {
        $r = Invoke-Bridge @{ tool = 'SearchFabSellers'; args = @{ sellerName = 'Quixel Megascans'; count = 1 } } 60
        if ($r.ok) { return }
        throw 'The scratch editor is open but not answering. Close it and run again.'
    }
    $script:Restarts++
    if ($script:Restarts -gt 3) { throw 'The scratch editor has died 3 times; stopping. See its log in MegascansSample\Saved\Logs.' }
    $big = Get-Process UnrealEditor -ErrorAction SilentlyContinue | Where-Object { $_.Path -like '*\UE_5.9\*' }
    $fc = Get-FreeCommitGB
    if ($fc -lt $MinFreeCommitGB) {
        $msg = "Only $fc GB of memory (RAM + page file) is free; the editor needs about $MinFreeCommitGB GB."
        if ($big) { $msg += (' The UE 5.9 editor (MahabharataWorld) is using {0:N1} GB: save and close it, then run again.' -f (($big | Measure-Object PagedMemorySize64 -Sum).Sum / 1GB)) }
        else { $msg += ' Close other big programs (browsers, IDEs), then run again.' }
        throw $msg
    }
    Get-ChildItem (Join-Path $Bridge 'cmd') -File -ErrorAction SilentlyContinue | Remove-Item -Force
    $ready = Join-Path $Bridge 'out\ready.json'
    if (Test-Path $ready) { Remove-Item $ready }
    Set-ShaderWorkersOne
    Write-Step "Starting the scratch UE 5.8 editor, no rendering (about 1-2 minutes; $fc GB memory free)..."
    # -nullrhi: no GPU rendering and almost no shader compiling (the OOM cause); imports and saves still work
    $p = Start-Process -FilePath $Editor -ArgumentList "`"$Uproj`"", '-nullrhi', '-nosplash', '-NoLiveCoding', '-unattended', '-NoSound' -PassThru
    $t0 = Get-Date
    while (-not (Test-Path $ready)) {
        if ($p.HasExited) { throw "The scratch editor exited during startup (code $($p.ExitCode)). See MegascansSample\Saved\Logs\MegascansSample.log." }
        if (((Get-Date) - $t0).TotalMinutes -gt 15) { throw 'Editor did not become ready in 15 minutes.' }
        Start-Sleep 5
    }
    Start-Sleep 10
    $r = Invoke-Bridge @{ tool = 'SearchFabSellers'; args = @{ sellerName = 'Quixel Megascans'; count = 1 } } 90
    if (-not $r.ok) { throw "The scratch editor started but Fab did not answer: $($r.error)" }
}

# ---------- file snapshots ----------
function Get-Snapshot($dir, [string[]]$Skip = @()) {
    $h = @{}
    if (Test-Path $dir) {
        Get-ChildItem $dir -Recurse -File -Force -ErrorAction SilentlyContinue | ForEach-Object {
            $rel = $_.FullName.Substring($dir.Length).TrimStart('\')
            $skipIt = $false; foreach ($s in $Skip) { if ($rel -like "$s*") { $skipIt = $true } }
            if (-not $skipIt) { $h[$rel] = $_.Length }
        }
    }
    return $h
}
function Get-NewFiles($before, $after) { @($after.Keys | Where-Object { -not $before.ContainsKey($_) -or $before[$_] -ne $after[$_] }) }
function Get-Bytes($snap, $keys) { $s = [int64]0; foreach ($k in $keys) { $s += [int64]$snap[$k] }; return $s }

function Get-LogTail([int64]$fromByte) {
    if (-not (Test-Path $EdLog)) { return '' }
    $fs = [IO.File]::Open($EdLog, 'Open', 'Read', 'ReadWrite,Delete')
    try {
        if ($fromByte -gt $fs.Length) { $fromByte = 0 }
        [void]$fs.Seek($fromByte, 'Begin'); $sr = New-Object IO.StreamReader($fs); return $sr.ReadToEnd()
    } finally { $fs.Dispose() }
}
function Get-LogLength { if (Test-Path $EdLog) { (Get-Item $EdLog).Length } else { 0 } }

function Wait-Import($listingId, [int64]$logStart) {
    # done when Fab logs "Fab workflow completed|cancelled for asset <id>"
    $t0 = Get-Date
    while ($true) {
        Start-Sleep 5
        $tail = Get-LogTail $logStart
        if ($tail -match "Fab workflow completed for asset $listingId") { return 'completed' }
        if ($tail -match "Fab workflow cancelled for asset $listingId") { return 'cancelled' }
        if (-not (Get-ScratchEditor)) { return 'editor-died' }
        if (((Get-Date) - $t0).TotalMinutes -gt $AssetTimeoutMin) { return 'timeout' }
    }
}

function Install-One($pick) {
    $args0 = @{ listingId = $pick.listing_id; assetFormat = 'gltf'; title = $pick.title }
    $r = Invoke-Bridge @{ tool = 'InstallFabListing'; args = $args0 }
    $fileName = ''
    if ($r.ok -and $r.data.status -eq 'choose-file') {
        $files = @($r.data.files)
        $pickFile = $files | Where-Object { $_.fileName -match '(?i)high|4k' -and $_.fileName -notmatch '(?i)(^|_)(raw|8k)(_|\.)' } | Select-Object -First 1
        if (-not $pickFile) { $pickFile = $files | Where-Object { $_.fileName -notmatch '(?i)(^|_)(raw|8k)(_|\.)' } | Select-Object -Last 1 }
        if (-not $pickFile) { return @{ ok = $false; error = 'choose-file without a High/4K file: ' + (($files | ForEach-Object fileName) -join ', ') } }
        $args0.fileId = $pickFile.fileId; $fileName = $pickFile.fileName
        $r = Invoke-Bridge @{ tool = 'InstallFabListing'; args = $args0 }
    }
    if (-not $r.ok) { return @{ ok = $false; error = [string]$r.error } }
    if ($r.data.status -notin @('handed-to-editor', 'already-in-progress')) { return @{ ok = $false; error = 'status ' + $r.data.status } }
    return @{ ok = $true; file = $fileName }
}

function Copy-ToStage($srcRoot, $keys, $dest) {
    foreach ($k in $keys) {
        $to = Join-Path $dest $k
        $dir = Split-Path $to -Parent; if (-not (Test-Path $dir)) { New-Item -ItemType Directory -Path $dir -Force | Out-Null }
        Copy-Item -LiteralPath (Join-Path $srcRoot $k) -Destination $to -Force
    }
}
function Invoke-Gsutil([string[]]$GsArgs) {
    # native tool: keep its stderr from turning into a terminating error under PowerShell 5.1
    $old = $ErrorActionPreference; $ErrorActionPreference = 'Continue'
    try { $o = & gsutil @GsArgs 2>&1 | ForEach-Object { "$_" }; return @{ code = $LASTEXITCODE; out = $o } }
    finally { $ErrorActionPreference = $old }
}
function Get-GcsBytes($url) {
    $r = Invoke-Gsutil @('du', '-s', $url)
    if ($r.code -ne 0 -or -not $r.out) { return -1 }
    return [int64](($r.out | Select-Object -Last 1).Trim() -split '\s+')[0]
}
function Get-NewRoots($fullBefore, $newKeys) {
    # top-most folders that held no files before this install: safe to delete as a whole
    $oldDirs = @{}
    foreach ($k in $fullBefore.Keys) { $s = $k -split '\\'; for ($j = 1; $j -lt $s.Count; $j++) { $oldDirs[($s[0..($j - 1)] -join '\')] = $true } }
    $roots = @{}
    foreach ($k in $newKeys) {
        $s = $k -split '\\'
        for ($j = 1; $j -lt $s.Count; $j++) {
            $d = $s[0..($j - 1)] -join '\'
            if (@($Shared | Where-Object { $_ -like "$d\*" }).Count) { continue }   # never delete a folder that holds shared materials
            if (-not $oldDirs[$d]) { $roots[$d] = $true; break }
        }
    }
    return @($roots.Keys)
}

# ---------- main ----------
if (-not (Test-Path $SizesCsv)) { 'listing_id,row,type,title,file,raw_bytes,raw_files,uasset_bytes,uasset_files,gcs_path,batch,finished' | Set-Content $SizesCsv -Encoding UTF8 }
$batchBytes = [int64]0; $nOk = 0; $nFail = 0; $stopReason = ''
Disable-QuickEdit
if ($TestStart) {
    try { Start-ScratchEditor; Write-Step 'Test start OK: the editor answered and Fab responded. Nothing installed.' }
    finally { try { [void](Invoke-Bridge @{ kind = 'quit' } 30) } catch {} }
    exit 0
}
Set-KeepAwake $true
try {
    Start-ScratchEditor
    New-Item -ItemType File -Path $Flag -Force | Out-Null
    $i = 0
    foreach ($p in $todo) {
        $i++
        if ((Get-FreeGB) -lt $MinFreeGB) { $stopReason = "free disk below $MinFreeGB GB"; break }
        if (-not (Get-ScratchEditor)) { Write-Step 'The scratch editor is not running; restarting it.'; Start-ScratchEditor }
        Write-Step ("[{0}/{1}] {2} ({3}) {4}" -f $i, $todo.Count, $p.title, $p.type, $p.listing_id)
        for ($attempt = 1; $attempt -le 2; $attempt++) {
            $fullBefore = Get-Snapshot $Content
            $cBefore = Get-Snapshot $Content $Shared; $rBefore = Get-Snapshot $Cache
            $logStart = Get-LogLength
            $ins = Install-One $p
            if (-not $ins.ok) { break }
            $res = Wait-Import $p.listing_id $logStart
            if ($res -ne 'cancelled' -or $attempt -eq 2) { break }
            # a half-finished import left by an interrupted run (reboot, crash) makes Fab cancel the retry:
            # remove that asset's leftover imported folder and download cache, then try once more
            $tail = Get-LogTail $logStart
            $slug = if ($tail -match ('Failed to import Megascan asset: (\w+) \[' + [regex]::Escape($p.listing_id))) { $Matches[1] } else { '' }
            $left = @()
            if ($slug) { $left = @(Get-ChildItem (Join-Path $Content 'Fab\Megascans') -Directory -ErrorAction SilentlyContinue | ForEach-Object { Get-ChildItem $_.FullName -Directory -Filter "*_$slug" -ErrorAction SilentlyContinue }) }
            if (-not $left.Count -and -not (Test-Path (Join-Path $Cache $p.listing_id))) { break }
            Write-Step "   import cancelled; clearing leftovers of an earlier interrupted import and retrying once"
            foreach ($d in $left) {
                $rel = $d.FullName.Substring($Content.Length).TrimStart('\') -replace '\\', '/'
                $dr = Invoke-Bridge @{ kind = 'delete'; path = "/Game/$rel" } 180
                if (-not $dr.ok) { Write-Step "   delete warning for /Game/${rel}: $($dr.error)" }
            }
            Remove-Item -LiteralPath (Join-Path $Cache $p.listing_id) -Recurse -Force -ErrorAction SilentlyContinue
            Start-Sleep 3
        }
        if (-not $ins.ok) {
            Write-Step "   install did not start: $($ins.error)"; $nFail++
            [void](Add-Line $DoneTxt ("{0}`t{1}`tinstall-failed`t{2}" -f $p.listing_id, $Batch, ($ins.error -replace "[`r`n`t]", ' ')))
            continue
        }
        if ($res -ne 'completed') {
            Write-Step "   import $res; skipped (local files kept; it is retried on the next run)"; $nFail++
            [void](Add-Line $DoneTxt ("{0}`t{1}`t{2}" -f $p.listing_id, $Batch, $res))
            continue
        }
        $sv = Invoke-Bridge @{ kind = 'save' } 600
        if (-not $sv.ok) { Write-Step "   save warning: $($sv.error)" }
        Start-Sleep 3
        $cAfter = Get-Snapshot $Content $Shared; $rAfter = Get-Snapshot $Cache
        $newC = Get-NewFiles $cBefore $cAfter; $newR = Get-NewFiles $rBefore $rAfter
        $cB = Get-Bytes $cAfter $newC; $rB = Get-Bytes $rAfter $newR
        $dest = "$Bucket/$($p.type)/$($p.listing_id)"
        $stg = Join-Path $Stage $p.listing_id
        if (Test-Path $stg) { Remove-Item $stg -Recurse -Force }
        Copy-ToStage $Content $newC (Join-Path $stg 'uasset')
        if ($newR.Count) { Copy-ToStage $Cache $newR (Join-Path $stg 'raw') }
        $old = Invoke-Gsutil @('-m', '-q', 'rm', '-r', "$dest/")   # clear a v1 attempt, if any (ignore 'no URLs matched')
        $upCode = 0
        $subPaths = @(@('uasset', 'raw') | ForEach-Object { Join-Path $stg $_ } | Where-Object { Test-Path $_ })
        if ($subPaths.Count) {
            $u = Invoke-Gsutil (@('-m', '-q', 'cp', '-s', 'nearline', '-r') + $subPaths + @("$dest/"))
            if ($u.code -ne 0) { $upCode = $u.code }
        }
        $gcs = Get-GcsBytes $dest
        if ($upCode -ne 0 -or $gcs -ne ($cB + $rB)) {
            $stopReason = "upload check failed for $($p.listing_id): local $($cB + $rB) bytes, bucket $gcs bytes. Nothing deleted."
            break
        }
        # thumbnail for the asset sheet, from the colour texture of the raw download (the headless editor saves none).
        # Uploaded after the size check so the check is unchanged; a failure here never stops the batch.
        try {
            $thumb = Join-Path $stg 'thumb.jpg'
            $py = Join-Path $PSScriptRoot 'ms_thumb.py'
            if ((Test-Path $py) -and (Test-Path (Join-Path $stg 'raw'))) {
                & python $py (Join-Path $stg 'raw') $thumb *> $null
                if (Test-Path $thumb) {
                    [void](Invoke-Gsutil @('-q', 'cp', $thumb, "$dest/thumb.jpg"))
                    if (Test-Path $ThumbDir) {
                        Copy-Item $thumb (Join-Path $ThumbDir "$($p.listing_id).jpg") -Force
                        Remove-Item (Join-Path $ThumbDir "$($p.listing_id).swatch"), (Join-Path $ThumbDir "$($p.listing_id).miss") -Force -ErrorAction SilentlyContinue
                    }
                } else { Write-Step '   no thumbnail (no colour texture found)' }
            }
        } catch { Write-Step "   thumbnail warning: $($_.Exception.Message)" }
        # uploaded and checked: delete the local copy (imported folders via the editor, raw cache files, stage)
        foreach ($d in (Get-NewRoots $fullBefore $newC)) {
            $dr = Invoke-Bridge @{ kind = 'delete'; path = '/Game/' + ($d -replace '\\', '/') } 180
            if (-not $dr.ok) { Write-Step "   delete warning for /Game/$($d -replace '\\','/'): $($dr.error)" }
        }
        foreach ($k in $newR) { Remove-Item -LiteralPath (Join-Path $Cache $k) -Force -ErrorAction SilentlyContinue }
        Get-ChildItem $Cache -Directory -ErrorAction SilentlyContinue | Where-Object { -not (Get-ChildItem $_.FullName -Recurse -File -ErrorAction SilentlyContinue) } | Remove-Item -Recurse -Force -ErrorAction SilentlyContinue
        Remove-Item $stg -Recurse -Force
        $line = '{0},{1},{2},"{3}","{4}",{5},{6},{7},{8},{9},{10},{11}' -f $p.listing_id, $p.row, $p.type, ($p.title -replace '"', "'"), $ins.file, $rB, $newR.Count, $cB, $newC.Count, $dest, $Batch, (Get-Date -Format s)
        [void](Add-Line $SizesCsv $line)
        [void](Add-Line $DoneTxt ("{0}`t{1}`t{2}" -f $p.listing_id, $Batch, $DoneTag))
        $batchBytes += $cB + $rB; $nOk++
        Write-Step ("   raw {0:N1} MB, uasset {1:N1} MB, uploaded and deleted locally. Free disk {2} GB" -f ($rB / 1MB), ($cB / 1MB), (Get-FreeGB))
    }
}
finally {
    if (Test-Path $Flag) { Remove-Item $Flag -Force }
    try { [void](Invoke-Bridge @{ kind = 'quit' } 30) } catch {}
    Set-KeepAwake $false
    if (Test-Path $SizesCsv) { [void](Invoke-Gsutil @('-q', 'cp', $SizesCsv, "$Bucket/sizes.csv")) }
    # end-of-batch cleanup: only what this script creates. Never the shared Zen/DDC cache in
    # %LOCALAPPDATA%\UnrealEngine, never other projects, never Saved\Config (Fab quality/cache settings).
    try {
        for ($w = 0; $w -lt 24 -and (Get-ScratchEditor); $w++) { Start-Sleep 5 }   # let the scratch editor exit first
        if (-not (Get-ScratchEditor)) {
            $freeBefore = Get-FreeGB
            $up = @{}; foreach ($d in (Get-Content $DoneTxt -ErrorAction SilentlyContinue)) { $q = $d -split "`t"; if ($q.Count -ge 3 -and $q[2] -eq $DoneTag) { $up[$q[0]] = $true } }
            Get-ChildItem $Cache -Directory -ErrorAction SilentlyContinue | Where-Object { $up[$_.Name] } | Remove-Item -Recurse -Force -ErrorAction SilentlyContinue
            foreach ($sub in @('Intermediate', 'DerivedDataCache', 'Saved\Crashes', 'Saved\Autosaves', 'Saved\Temp')) {
                $pth = Join-Path $Proj $sub; if (Test-Path $pth) { Remove-Item $pth -Recurse -Force -ErrorAction SilentlyContinue }
            }
            Get-ChildItem (Join-Path $Proj 'Saved\Logs') -File -Filter '*-backup-*.log' -ErrorAction SilentlyContinue | Remove-Item -Force -ErrorAction SilentlyContinue
            if (Test-Path $Stage) { Get-ChildItem $Stage -Force -ErrorAction SilentlyContinue | Remove-Item -Recurse -Force -ErrorAction SilentlyContinue }
            $trk = Join-Path $env:USERPROFILE '.gsutil\tracker-files'
            if (Test-Path $trk) { Get-ChildItem $trk -Force -ErrorAction SilentlyContinue | Remove-Item -Recurse -Force -ErrorAction SilentlyContinue }
            Write-Step ("Cleanup: freed {0:N1} GB of script leftovers (scratch caches, uploaded Fab downloads)." -f ((Get-FreeGB) - $freeBefore))
        } else { Write-Step 'Cleanup skipped: the scratch editor is still running.' }
    } catch { Write-Step "Cleanup warning: $($_.Exception.Message)" }
}

# ---------- summary (v2 rows only; last row per asset wins) ----------
$v2 = @{}; foreach ($d in (Get-Content $DoneTxt)) { $q = $d -split "`t"; if ($q.Count -ge 3 -and $q[2] -eq $DoneTag) { $v2[$q[0]] = $true } }
$last = @{}; foreach ($s in (Import-Csv $SizesCsv)) { if ($v2[$s.listing_id]) { $last[$s.listing_id] = $s } }
$sz = @($last.Values)
$totBytes = [int64]0; foreach ($s in $sz) { $totBytes += [int64]$s.raw_bytes + [int64]$s.uasset_bytes }
$est = 0.0
foreach ($g in ($all | Group-Object type)) {
    $m = @($sz | Where-Object { $_.type -eq $g.Name })
    if ($m.Count) { $avg = ($m | ForEach-Object { [double]$_.raw_bytes + [double]$_.uasset_bytes } | Measure-Object -Average).Average }
    elseif ($sz.Count) { $avg = $totBytes / $sz.Count } else { $avg = 0 }
    $est += $avg * $g.Count
}
Write-Host ''
Write-Step ("Batch {0}: {1} assets done, {2} failed or skipped." -f $Batch, $nOk, $nFail)
Write-Host ("  GB this batch: {0:N2}" -f ($batchBytes / 1GB))
Write-Host ("  GB total so far ({0} assets): {1:N2}" -f $sz.Count, ($totBytes / 1GB))
Write-Host ("  Estimated GB for all {0} picks: {1:N0}" -f $all.Count, ($est / 1GB))
Write-Host ("  Free disk now: {0} GB" -f (Get-FreeGB))
if ($stopReason) { Write-Host "  STOPPED: $stopReason" -ForegroundColor Yellow; exit 1 }
