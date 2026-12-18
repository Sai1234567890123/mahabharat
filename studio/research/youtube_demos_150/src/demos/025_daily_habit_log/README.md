Demonstrates the "goal as a daily activity" habit method: a tiny daily log with streaks per pipeline track and a weekly review stub, plus weekly side-quest prompts built from subject + niche + constraint, all aimed at finishing S1E01 sc01 (12 shots) and the teaser.

Source: study 025 (Smeaf, "How To Actually Learn Blender In 2026"). His strongest points for us: pick one niche and stop restarting in new domains (the "valley of despair" loop); turn outcome goals into daily activities that are tracked yes or no; review goals monthly; do weekly side projects with a constraint; show work for specific feedback.

## Files
- `daily_log.py`: plain Python 3, no installs. `add <track> "<note>"`, `status` (streak and 7-day grid per track), `week` (markdown review stub). Tested here with 4 sample entries; output looked as expected.
- `quests.md`: 8 weekly side quests for sc01, each a subject + our niche + one constraint.

## Run (sai's PC or any machine with Python 3)
```powershell
cd C:\Users\dharm\MahabharatBuild
python youtube-study\demos\025_daily_habit_log\daily_log.py add anim "S09 tusk snap key poses"
python youtube-study\demos\025_daily_habit_log\daily_log.py status
python youtube-study\demos\025_daily_habit_log\daily_log.py week > renders\notes\weekly_review.md
```
The CSV is personal working data: keep it on the PC (or give `--log` a path outside git). No accounts, no paid apps; the video suggests Habitica, which is optional and not needed.
