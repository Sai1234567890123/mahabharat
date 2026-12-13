# Import the clean NB3 props in short -nullrhi sessions (the 8 GB PC runs out of memory after ~50 imports in one editor)
param([int]$PerSession = 25, [switch]$Dress)
$e = 'C:\Program Files\Epic Games\UE_5.8\Engine\Binaries\Win64\UnrealEditor.exe'
$u = 'C:\Users\dharm\Documents\Unreal Projects\MahabharataWorld\MahabharataWorld.uproject'
$s = 'C:/Users/dharm/MahabharatBuild/set_dressing/ue_dress_nb3.py'
$log = 'C:\Users\dharm\MahabharatBuild\set_dressing\logs\ue_dress.log'
for ($i = 0; $i -lt 10; $i++) {
    $env:NB3_MAX_IMPORTS = "$PerSession"; $env:NB3_IMPORT_ONLY = '1'
    if ($Dress) { $env:NB3_MAX_IMPORTS = '0'; Remove-Item Env:NB3_IMPORT_ONLY }
    $p = Start-Process $e -ArgumentList "`"$u`"", '-nullrhi', '-unattended', '-nosplash', '-NoLiveCoding', '-NoSound', "-ExecCmds=`"py $s`"" -PassThru
    $p.WaitForExit()
    $last = (Get-Content $log | Select-String 'importing (\d+) props' | Select-Object -Last 1).Matches.Groups[1].Value
    "session $i exit $($p.ExitCode), left before it: $last"
    if ($Dress -or [int]$last -le $PerSession) { break }
}
