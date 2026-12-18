---
name: mahabharat-shot-guard
description: Draft. Use before making any S1E01 (or later) shot asset: asks the four set-up questions, plans before making, caps cost per step.
---
# Shot guard (draft from study 136)

1. **Ask four questions first**, then repeat the answers back: which shot ids; format (16:9 with 9:16 safe band,
   24 fps); budget for this run in USD (default 0; the daily ceiling is 15 and any spend needs sai's yes);
   which voice / VO file sets the length.
2. **Plan in words before making anything.** For each shot write the first and last pose in one line each
   (from `sc01/shots.md`), the camera (`CAM_Sxx`), and what will be rendered. Wait for "go" if anything costs money.
3. **Cap every step.** Before a render or any paid call, state the estimate (minutes on the GTX 1650, or USD). If it
   is over the cap, do not run it; log the reason in the shot's notes and offer a cheaper option (lower res, EEVEE,
   fewer frames).
4. **Exact join vs reference lock.** Same place, continuous action: the next shot's first pose copies the previous
   shot's last pose (check the face is readable in that frame). New place or time jump: re-pose from the passport
   and hero set instead.
5. **Narration first.** Measure the VO; footage must outlast it. Assemble locally (`vo_first_cut.py`), never in a
   paid editor or service.
6. Report: files made, time and money spent, anything refused by the cap.
