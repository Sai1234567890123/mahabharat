# The River and the Vow: scene shot cards

15 scenes, 190 shots, 1200 s (20 min 00 s); 168 shots 3d, 22 ai (decision A: ai only for establishing_wide, crowd, sky and water plates, each driven by our own layout render).

Each scene folder holds `shots.json` (the cards, the source of truth), `shots.md` (the readable table, made by `../_series_layout/shots_md.py`), `canon_check.md` (Ganguli lines, verdicts, look checklist, questions) and `layout_scNN.py` (the starter Blender scene: proxy set, staged proxies, one animated camera per shot; see `../_series_layout/README.md`). The episode-level `shots.json` and `sound_cues.md` are unchanged: the scene cards expand its anchor shots (each scene lists the anchors it covers) and replace them once sai approves.

| Sc | Title | Ganguli lines | Verdict | Shots | Time | 3d / ai | Grades | Sets | Files |
|---|---|---|---|---|---|---|---|---|---|
| 01 | The Court of the Grandsire | 11808-11834 | canon + dramatised | 12 | 70 s | 10 / 2 | S1 A5 B5 C1 | CSM | [cards](sc01/shots.md) · [canon](sc01/canon_check.md) · [layout](sc01/layout_sc01.py) |
| 02 | The Vasus on the Road | 11834-11871 | canon + dramatised | 13 | 65 s | 11 / 2 | S1 A7 B4 C1 | CSM | [cards](sc02/shots.md) · [canon](sc02/canon_check.md) · [layout](sc02/layout_sc02.py) |
| 03 | The Right Thigh | 11883-11925 | canon | 13 | 75 s | 11 / 2 | S1 A5 B6 C1 | HIM | [cards](sc03/shots.md) · [canon](sc03/canon_check.md) · [layout](sc03/layout_sc03.py) |
| 04 | A Son Called Santanu | 11929-11946 | canon | 10 | 55 s | 9 / 1 | A2 B7 C1 | HST | [cards](sc04/shots.md) · [canon](sc04/canon_check.md) · [layout](sc04/layout_sc04.py) |
| 05 | The Hunter by the Ganges | 11943-11961 | canon | 13 | 80 s | 12 / 1 | S1 A5 B5 C2 | GNG | [cards](sc05/shots.md) · [canon](sc05/canon_check.md) · [layout](sc05/layout_sc05.py) |
| 06 | Never Ask, Never Judge | 11973-11997 | canon (montage dramatised) | 12 | 75 s | 11 / 1 | S1 A4 B6 C1 | GNG | [cards](sc06/shots.md) · [canon](sc06/canon_check.md) · [layout](sc06/layout_sc06.py) |
| 07 | Seven Sons to the River | 11997-12003 | canon + dramatised | 14 | 95 s | 12 / 2 | S3 A7 B4 | GNG + HST | [cards](sc07/shots.md) · [canon](sc07/canon_check.md) · [layout](sc07/layout_sc07.py) |
| 08 | Kill It Not | 12003-12025 | canon | 13 | 90 s | 12 / 1 | S4 A8 B1 | GNG | [cards](sc08/shots.md) · [canon](sc08/canon_check.md) · [layout](sc08/layout_sc08.py) |
| 09 | Why the Vasus Fell | 12037-12146 | canon | 15 | 90 s | 14 / 1 | S1 A5 B9 | GNG + HIM | [cards](sc09/shots.md) · [canon](sc09/canon_check.md) · [layout](sc09/layout_sc09.py) |
| 10 | The River Runs Shallow | 12161-12232 | dramatised | 13 | 85 s | 11 / 2 | S1 A7 B3 C2 | HST + GNG | [cards](sc10/shots.md) · [canon](sc10/canon_check.md) · [layout](sc10/layout_sc10.py) |
| 11 | The Son Returned | 12236-12264 | canon (montage dramatised) | 14 | 90 s | 12 / 2 | S3 A6 B5 | GNG + HIM + HST | [cards](sc11/shots.md) · [canon](sc11/canon_check.md) · [layout](sc11/layout_sc11.py) |
| 12 | Scent on the Yamuna | 12268-12305 | canon | 13 | 80 s | 12 / 1 | S1 A5 B6 C1 | GNG | [cards](sc12/shots.md) · [canon](sc12/canon_check.md) · [layout](sc12/layout_sc12.py) |
| 13 | One Son Is No Son | 12305-12344 | canon | 11 | 70 s | 10 / 1 | S1 A4 B3 C3 | HST | [cards](sc13/shots.md) · [canon](sc13/canon_check.md) · [layout](sc13/layout_sc13.py) |
| 14 | The Terrible Vow | 12344-12406 | canon | 14 | 105 s | 13 / 1 | S3 A5 B4 C2 | GNG | [cards](sc14/shots.md) · [canon](sc14/canon_check.md) · [layout](sc14/layout_sc14.py) |
| 15 | Death at His Command | 12407-12440 | canon | 10 | 75 s | 8 / 2 | S2 A3 B5 | GNG + HST | [cards](sc15/shots.md) · [canon](sc15/canon_check.md) · [layout](sc15/layout_sc15.py) |

Sets (blockout proxy worlds): GNG Ganga riverbank (Yamuna landing is a re-dress) (104 shots); HIM Himalaya: Ganga's source pool, Shatasringa forest, Meru slope (26 shots); CSM Cosmic: Brahma's court and the sky road (painted cloud terraces) (25 shots); HST Hastinapura palace in white marble (35 shots).

## Questions for sai

Gathered from each scene's canon_check.md; answer there or here and the scene files follow.

- **sc01:** **Who speaks the VO in M02:** `@vyasa` (the series narrator) or a neutral narrator? Ganguli's narrator here is Vaisampayana.
- **sc01:** **Brahma's voice in M09:** the front face speaks alone (as in S1E01 sc01, `dialogue_cues.md`), or all four in unison?
