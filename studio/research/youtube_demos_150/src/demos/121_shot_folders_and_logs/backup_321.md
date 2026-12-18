# 3-2-1 backup for MahabharatBuild (from study 121)

Three copies, two kinds of storage, one off-site. Atlas ended at 8.2 TB; ours is far smaller, so this is cheap.

| Copy | Where | What | How often |
|---|---|---|---|
| 1 | C:\Users\dharm\MahabharatBuild (working) | everything | live |
| 2 | external USB drive | MahabharatBuild mirror (`robocopy C:\Users\dharm\MahabharatBuild E:\MBBackup /MIR /XD cache`) | end of each work day |
| 3 | the project bucket (see docs/PROJECT_MAP.md) | renders, meshes, .blend finals | after each shot is approved |

Code and text already live in git (the repo). Large renders and meshes never go in git; they go to the bucket.
Check once a month that a restore from copy 2 opens in Blender.
