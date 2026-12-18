# Long-run protocol for the Claude crew (draft from study 131, for L0 to adopt or change)

Source: a week-long Opus 5.5 run with a lead and nine helpers (youtube-study/studies/131_wC1fi3l0i7k.md). Its wins and
failures, turned into rules for our Blender/Unreal work.

## Before the run
1. One lead agent owns the job and the merge. Helpers each own one file or one asset (never two helpers on one file).
2. Write the stop rule up front: a round count, a time box, or "stop when the check image matches the bible key frame".
   Never "keep improving until I stop you" without a limit.
3. Budget: plan usage only. An API-billed run is paid work and needs sai's go with the expected cost.

## Every round leaves three things
1. A numbered snapshot (`round_snapshot.py`, or a git commit for scripts). The video's run saved one version in a week.
2. A check image from the shot camera (or a turntable for rigs).
3. A short report: what changed, what was checked and how, and what was NOT checked.

## Rigs and skins
- Any change to a rig, weights, or a skinned mesh gets a turntable plus two poses (rest and the shot's key pose) and
  sai's eye before a shot uses it. The video's agent fixed one rig bug and caused the next three.

## Integration
- The lead tests a helper's result on the check image before merging; a helper that broke the build is rolled back to
  the last snapshot, not patched live.
- If a helper runs out of context, start a fresh one with the last report and snapshot, not the whole history.

## Push-back
- Agents should refuse requests that break the budget or the house rules (paid steps, gore, real-actor likeness),
  with numbers, and offer the nearest safe option.
