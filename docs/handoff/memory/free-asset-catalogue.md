---
name: free-asset-catalogue
description: free-asset catalogue for all 18 parvas; sai chose Option B (mirror all Megascans) 2026-11-29 but bulk copy still needs exact size+cost and sai's go
metadata:
  type: project
  modified: 2026-11-29T06:24:47.438Z
---

sai asked (2026-11-29) for a list of all free/limited-free assets for the whole epic, stored on cloud (8 GB laptop too small); guessed 20,000. Catalogue built: about 6,100 unique assets (5,300 free, 770 we build), page https://claude.ai/artifact/6t9mQbizUN1CST2XPpNXDz, data and scripts in /mnt/project-files/asset-catalogue/ (needs.py = list, calc.py = sizes/costs, mine.py = term counts over all 18 Ganguli parvas).

Key facts: whole Megascans library free again since 5 Nov 2026 (23,000+; Fab Standard, film use OK, AI use allowed, no raw redistribution, keep bucket private). Fab limited-time free = 2-week batches, Tuesday to Tuesday.
Options offered: A = only what series needs (~470 GB, [cost details removed]) recommended; B = mirror all Megascans (0.9-2.9 TB, [cost details removed]).
Cloud box of these threads has no GCP creds and no access to polyhaven/ambientcg/fab APIs (proxy blocks), so fetching thumbnails/downloads must run on the GCP VM or sai's PC.

**Why:** nothing downloads in bulk until sai approves.
**How to apply:** next step after approval is the thumbnail script into gs://mahabharat-ue-render-07zg, then CC0 cloud-to-cloud, then Fab via the UE 5.9 VM (stop VM after). Related [[kurukshetra-world-build]], [[local-agents-pc]].

Update 2026-11-29 14:55Z: sai chose Option B (via coordinator). Link lists done for all 18 parvas (8,495 rows, 7,265 unique URLs; P16-18 are short so 312/170/184). Lists + polite saver (tools/asset_catalogue/fetch_pages.py, vm_job.sh) in PR #24, branch claude/project-thread-cp8fvx. Pages are saved by a small e2-small VM `asset-pages-cpu` (cs-project-07zg2j2c) to gs://mahabharat-ue-render-07zg/asset-catalogue/pages/; VM powers itself off (5 h cap); its 20 GB disk stays until sai says delete. Megascans exact size listing not done yet (needs Fab access from PC/VM). Three limited-time Fab packs: sai must claim by hand before 1 Dec 2026, 8:29 PM IST.
Done 2026-11-29 ~16:30Z: 4,670 of 7,265 pages saved, 1.08 GB, gs://mahabharat-ue-render-07zg/asset-catalogue/pages/ (P01..P18 folders + manifest.csv/summary.txt). Not saved: 1,451 http 403/404, 604 robots no, 379 robots unreachable, 325 Fab/Quixel listed only, 40 bad URL/encoding. VM asset-pages-cpu TERMINATED; its 20 GB disk ([cost details removed]) kept pending sai's call. Next: read pages + findings per parva (needs PC/VM, this cloud box can't reach the bucket), Megascans exact size.

Update 2026-11-29: findings for all 18 parvas written (research/findings/P02_P04, P05_P09, P10_P18 + research/P01_adi_findings.md); review page v2 published with findings table. sai chose Option B = full Megascans at 4K on Nearline (est 1.5-4 TB, [cost details removed]). Copy still needs sai's go on the measured size/cost.
Update 2026-11-29 16:55Z: full scripted Megascans copy dropped (PC auto-mode blocks Fab InstallFabListing; Epic ToS risk for bulk automation). sai chose: copy only the ~2,100 Megascans the catalogue needs (~0.3 TB Nearline). Pick list being built on PC via Fab plugin search; installs need sai to switch the PC session to ask-first mode and approve batches.
2026-11-29 18:20Z: pick list final (2,114 Megascans; 337 modern picks swapped; commit caeb389, studio/refs/asset-catalogue/megascans_picks.csv). sai runs installs himself (option A): powershell -ExecutionPolicy Bypass -File C:\Users\dharm\MahabharatBuild\scratch\MegascansSample\install_megascans_batch.ps1 (43 batches of 50, ~2-3 h each, uploads Nearline to gs://mahabharat-ue-render-07zg/asset-catalogue/megascans/, state in C:\Users\dharm\MahabharatBuild\megascans_state\). Pending: disk delete card; 9 eraka-reed plants short.
2026-11-30 10:32 IST: script v2.1 (commit 9fdfe72, -nullrhi, memory check) works; must close UE 5.9 editor (holds 6.8 GB) first. Sand 4K = 162 MB raw + 87 MB uasset, ~2.5 min/asset; batch 1 ETA ~12:30 IST. 8 GB laptop sleeps on critical battery: keep charger in.
2026-12-03: batch 1 done & verified (50 assets, 642 objects, 13.52 GB Nearline). Real estimate ~570 GB for 2,114 ([cost details removed]; models may push higher). Script v2.4 (6d178cd) cleans own leftovers. sai runs batches 2-43 himself; before each: close UE 5.9, Epic Launcher, heavy Chrome; keep charger; don't run while other threads use Unreal.
Note (2026-12-13, from the index): Megascans uploads now go to the new-account bucket mahabharat-af5-archive.
