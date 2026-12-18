Demonstrates two lessons from study 034 (a 7-minute Blender short made by three people in six months): never lose work (nightly versioned backups plus numbered safety copies inside Blender, for every S1E01 and teaser file) and a measured mood arc (each location colder and moodier as the story darkens), checked on the S1E01 sc01 hermitage check stills and the teaser colour script (dawn gold, battle haze, darkening sun, cold aftermath).

# 034 backups and mood curve (from study 034, Odin Lee "I Animated Zack D. Films First Short Film!")

## Files
- `backup_versions.ps1`: robocopy of `.blend`, scripts, Unreal maps/assets, Krita and audio from
  `C:\Users\dharm\MahabharatBuild` into a dated folder on a second drive; keeps 14 snapshots; renders excluded.
- `blender_autoversion.py`: Blender startup script; every 20 minutes writes `//_versions/<file>_v###.blend` if the file
  has unsaved changes, keeps 10. The working file is never overwritten.
- `mood_curve.py`: Blender-Python (no extra packages). Reads a folder of stills, writes `mood_curve.csv` (luminance,
  saturation, warmth R-B) and `mood_curve.svg`, and flags steps that break the planned arc (`--arc colder`).

## Run on sai's PC
```
powershell -ExecutionPolicy Bypass -File youtube-study\demos\034_backups_and_mood_curve\backup_versions.ps1 -Dest D:\MB_backup
rem schedule nightly at 02:00 (one-time, sai's own decision):
schtasks /Create /SC DAILY /ST 02:00 /TN MB_backup /TR "powershell -ExecutionPolicy Bypass -File C:\Users\dharm\MahabharatBuild\youtube-study\demos\034_backups_and_mood_curve\backup_versions.ps1"

copy youtube-study\demos\034_backups_and_mood_curve\blender_autoversion.py "%APPDATA%\Blender Foundation\Blender\5.2\scripts\startup\"

"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b -P youtube-study\demos\034_backups_and_mood_curve\mood_curve.py -- --stills world\hermitage\checks --out checks\sc01_mood
```
All free and local. Pick a drive that is not the system drive (a USB disk is fine). Bucket upload is deliberately left
out: storage costs money, so it needs sai's go.

## What the result should look like
- `D:\MB_backup\2026-12-13_0200\...` folders, newest 14 kept, `backup.log` growing by one block a night.
- `_versions` folders next to working .blend files with `_v001`, `_v002`... copies.
- `sc01_mood.svg`: S01 to S12 lines. sc01 is one dawn, so warmth should stay high and roughly flat, rising at S11/S12
  (lamp glow). For the teaser colour script stills run `--arc colder`: warmth should fall from dawn gold to the cold
  aftermath; any flag names the frame that breaks the arc.
