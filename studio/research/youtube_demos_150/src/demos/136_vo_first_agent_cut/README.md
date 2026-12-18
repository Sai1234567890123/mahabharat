Demonstrates the video's "narration first, cut locally with FFmpeg, cap every step" agent loop on our S1E01 sc01 animatic (shots S01 to S12), with no AI video and no paid call.

# 136 VO-first agent cut (from study 136, Claude Code automating Google Flow)

## Files
- `vo_first_cut.py` plain Python 3 + FFmpeg. Reads `sc01/shots.json` (order and `dur`), finds one clip or still per
  shot in a folder (`S01.mp4` or `S01.png`), measures the VO file with ffprobe, and builds the cut so the footage
  lasts at least as long as the VO: if it is short, the last shot is held (tpad clone) instead of freezing
  mid-line. Writes `cut_plan.txt` (what it will do, durations, padding) and, with `--run`, `animatic_vo.mp4`.
- `agent_shot_guard.md` draft Claude skill: the four set-up questions, plan-before-make, a per-step cost cap that
  refuses with a reason, and the exact-join vs reference-lock rule rewritten for Blender shots.

## Run on sai's PC
```
cd C:\Users\dharm\MahabharatBuild
python youtube-study\demos\136_vo_first_agent_cut\vo_first_cut.py ^
  --shots studio\episodes\s1e01_the_scribe\sc01\shots.json --media renders\s1e01_layout ^
  --vo studio\episodes\s1e01_the_scribe\audio\temp_vo.wav --out renders\s1e01_vo_cut --run
```
Without `--run` it only writes the plan. Needs ffmpeg/ffprobe on PATH. Stills are shown for the shot's `dur`.

## What the result should look like
A 1280x720, 24 fps `animatic_vo.mp4` with the twelve shots in card order and the VO underneath; `cut_plan.txt`
lists each shot, its length, missing media (shown as black with the shot id logged), total footage vs VO length
and how many seconds the last hold was extended.
