# Nightly versioned backup of the MahabharatBuild working files (study 034: he lost two weeks of a 4-month film
# to a dead laptop because the last backup was two weeks old).
# Free: copies to a second local drive. Run by hand once, then register the scheduled task (see README).
#   powershell -ExecutionPolicy Bypass -File backup_versions.ps1 [-Dest D:\MB_backup] [-Keep 14]
param(
  [string]$Src  = "$env:USERPROFILE\MahabharatBuild",
  [string]$Dest = "D:\MB_backup",
  [int]$Keep    = 14
)
$stamp = Get-Date -Format "yyyy-MM-dd_HHmm"
$snap  = Join-Path $Dest $stamp
New-Item -ItemType Directory -Force -Path $snap | Out-Null

# Only source files that are expensive to redo: .blend, scripts, Unreal maps/assets, shot data. Renders are
# re-creatable and large, so they are excluded (they belong in the bucket per docs/PROJECT_MAP.md).
$include = @("*.blend", "*.py", "*.json", "*.md", "*.umap", "*.uasset", "*.kra", "*.wav")
$exclude = @("renders", "selects", "Intermediate", "DerivedDataCache", "Saved", "_versions")
robocopy $Src $snap $include /S /XD $exclude /R:1 /W:1 /NFL /NDL /NP /LOG+:"$Dest\backup.log" | Out-Null

# keep the newest $Keep snapshots
Get-ChildItem $Dest -Directory | Sort-Object Name -Descending | Select-Object -Skip $Keep | Remove-Item -Recurse -Force
$size = "{0:N1}" -f ((Get-ChildItem $snap -Recurse | Measure-Object Length -Sum).Sum / 1GB)
Write-Output "[034] snapshot $snap ($size GB); kept newest $Keep"
