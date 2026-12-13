# Three Princesses, Three Sons: scene shot cards

15 scenes, 201 shots, 1200 s (20 min 00 s); 178 shots 3d, 23 ai (decision A: ai only for establishing_wide, crowd, sky and water plates, each driven by our own layout render).

Each scene folder holds `shots.json` (the cards, the source of truth), `shots.md` (the readable table, made by `../_series_layout/shots_md.py`), `canon_check.md` (Ganguli lines, verdicts, look checklist, questions) and `layout_scNN.py` (the starter Blender scene: proxy set, staged proxies, one animated camera per shot; see `../_series_layout/README.md`). The episode-level `shots.json` and `sound_cues.md` are unchanged: the scene cards expand its anchor shots (each scene lists the anchors it covers) and replace them once sai approves.

| Sc | Title | Ganguli lines | Verdict | Shots | Time | 3d / ai | Grades | Sets | Files |
|---|---|---|---|---|---|---|---|---|---|
| 01 | One Chariot to Varanasi | 12432-12459, 12471-12480 | canon + dramatised | 12 | 70 s | 11 / 1 | A3 B7 C2 | HST | [cards](sc01/shots.md) · [canon](sc01/canon_check.md) · [layout](sc01/layout_sc01.py) |
| 02 | The Self-Choice at Kashi | 12476-12485 | canon + dramatised | 14 | 80 s | 11 / 3 | S1 A8 B4 C1 | KSH | [cards](sc02/shots.md) · [canon](sc02/canon_check.md) · [layout](sc02/layout_sc02.py) |
| 03 | I Stand Here Resolved to Fight | 12485-12518 | canon + dramatised | 12 | 75 s | 9 / 3 | S1 A5 B5 C1 | KSH | [cards](sc03/shots.md) · [canon](sc03/canon_check.md) · [layout](sc03/layout_sc03.py) |
| 04 | One Against All Kings | 12509-12540 | dramatised | 14 | 90 s | 10 / 4 | S1 A8 B5 | GNG | [cards](sc04/shots.md) · [canon](sc04/canon_check.md) · [layout](sc04/layout_sc04.py) |
| 05 | Stay, Stay | 12544-12576 | canon + dramatised | 14 | 85 s | 13 / 1 | S3 A9 B2 | GNG | [cards](sc05/shots.md) · [canon](sc05/canon_check.md) · [layout](sc05/layout_sc05.py) |
| 06 | Amba's Truth | 12580-12606 | canon | 14 | 90 s | 12 / 2 | S1 A7 B3 C3 | GNG + HST | [cards](sc06/shots.md) · [canon](sc06/canon_check.md) · [layout](sc06/layout_sc06.py) |
| 07 | Amba's Road (flash-forward) | B05 20718-20828, B05 22153-22274 | dramatised | 13 | 70 s | 11 / 2 | S4 A3 B5 C1 | GNG + HRM | [cards](sc07/shots.md) · [canon](sc07/canon_check.md) · [layout](sc07/layout_sc07.py) |
| 08 | Seven Years and a Sunset | 12605-12624 | canon | 12 | 75 s | 10 / 2 | S1 A6 B5 | HST | [cards](sc08/shots.md) · [canon](sc08/canon_check.md) · [layout](sc08/layout_sc08.py) |
| 09 | I Cannot Renounce Truth | 12636-12694 | canon | 13 | 85 s | 13 / 0 | S4 A6 B2 C1 | HST | [cards](sc09/shots.md) · [canon](sc09/canon_check.md) · [layout](sc09/layout_sc09.py) |
| 10 | The Island-Born Son | 12847-12911 | canon | 14 | 90 s | 12 / 2 | S1 A10 B3 | HST + GNG | [cards](sc10/shots.md) · [canon](sc10/canon_check.md) · [layout](sc10/layout_sc10.py) |
| 11 | His Condition | 12912-12989 | canon | 12 | 75 s | 12 / 0 | S1 A6 B4 C1 | HST | [cards](sc11/shots.md) · [canon](sc11/canon_check.md) · [layout](sc11/layout_sc11.py) |
| 12 | The Lamp and the Closed Eyes | 13001-13026 | canon | 15 | 85 s | 15 / 0 | S4 A5 B4 C2 | HST | [cards](sc12/shots.md) · [canon](sc12/canon_check.md) · [layout](sc12/layout_sc12.py) |
| 13 | Pale With Fear | 13030-13046 | canon | 13 | 70 s | 13 / 0 | S1 A7 B4 C1 | HST | [cards](sc13/shots.md) · [canon](sc13/canon_check.md) · [layout](sc13/layout_sc13.py) |
| 14 | The Maid Who Rose | 13050-13076 | canon | 13 | 70 s | 13 / 0 | S3 A5 B5 | HST | [cards](sc14/shots.md) · [canon](sc14/canon_check.md) · [layout](sc14/layout_sc14.py) |
| 15 | The Stake and the Three Sons | 13088-13186, 13198-13248 | dramatised | 16 | 90 s | 13 / 3 | S2 A7 B7 | HRM + CSM + HST | [cards](sc15/shots.md) · [canon](sc15/canon_check.md) · [layout](sc15/layout_sc15.py) |

Sets (blockout proxy worlds): GNG Ganga riverbank (Yamuna landing is a re-dress) (48 shots); CSM Cosmic: Brahma's court and the sky road (painted cloud terraces) (4 shots); HST Hastinapura palace in white marble (116 shots); KSH Kashi self-choice court (re-dress of the Panchala kit) (26 shots); HRM Vedic hermitage (built set) (7 shots).

## Questions for sai

Gathered from each scene's canon_check.md; answer there or here and the scene files follow.

- **sc01:** **Satyavati's dress: settled in review (2026-12-13).** Passport turmeric-yellow silk with the dark-maroon and gold border (S06, S12 now say so). The episode checklist puts her in white only from sc09, so the passport holds here; the anchor's cream-and-blue is dropped.
- **sc01:** **Narrator VO** in S01 and S05: keep, or let the pictures carry the recap?
- **sc02:** **The king of Kasi** is present (Bhishma addresses him, 12503) but has no tag or passport; he stays an untagged figure in the background of the wides. Add a passport?
- **sc03:** **Order of chariot and speech.** Ganguli puts the maidens on the chariot first (12484-12485), then the speech, then "took upon his car those maidens" again as he leaves (12503). We stage the speech from the chariot platform with them already aboard. OK?
- **sc04:** **S03 sky route.** The arrow cloud is a `sky` plate (ai) with 2D streaks on top. OK, or keep it fully 3D since it is part of the action?
- **sc05:** **S11 reins insert:** enough to tell the charioteer's death, or cut it and let S12 carry both?
- **sc06:** S01 and S05 are the only `ai` shots. Keep the Hastinapura establishing plate (S05), or open straight in the hall (S06) and give S05's 5 s to Amba's close-up?
- **sc07:** The pyre (S12-S13) stays as fire and silhouette with the cut before she reaches it. Keep it here or hold it for the Udyoga season (episode open question 3)?
- **sc08:** S03 shows the sisters' smile ('considered themselves to be wedded to a husband who was every way worthy', 12612-12614). Ganguli's body description at 12608-12612 is not staged beyond their passports. OK?
- **sc09:** Satyavati's mourning dress: settled in review (2026-12-13) for the episode checklist (white, forehead chain off), applied to sc09-sc14. The passport row 'Queen-mother' still says turmeric; its owner should align it, or sai reverses the episode rule.
- **sc10:** S08 tags the child as `@vyasa`, but the Vyasa passport has no child variant. Add one, or play the boy as an unnamed silhouette with no tag?
- **sc10:** Satyavati is in white mourning here (episode checklist); settled in review, see the sc09 note.
- **sc11:** Satyavati's mourning dress: settled in review (2026-12-13) for the episode checklist; S01 now says plain white mourning cloth, forehead chain off (see the sc09 note).
- **sc15:** The god of justice is tagged `@yama` as the episode file has it, but a `@dharma` passport now exists in `studio/cast/dharma/`. Switch S07-S08 to `@dharma`?
- **sc15:** The three boys of about twelve in S14-S16: the brief's children rule says cloth, light and water only. We read that as newborns and never harmed; confirm the boys can be shown plainly.
