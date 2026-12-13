# Born of Gods: scene shot cards

15 scenes, 200 shots, 1200 s (20 min 00 s); 170 shots 3d, 30 ai (decision A: ai only for establishing_wide, crowd, sky and water plates, each driven by our own layout render).

Each scene folder holds `shots.json` (the cards, the source of truth), `shots.md` (the readable table, made by `../_series_layout/shots_md.py`), `canon_check.md` (Ganguli lines, verdicts, look checklist, questions) and `layout_scNN.py` (the starter Blender scene: proxy set, staged proxies, one animated camera per shot; see `../_series_layout/README.md`). The episode-level `shots.json` and `sound_cues.md` are unchanged: the scene cards expand its anchor shots (each scene lists the anchors it covers) and replace them once sai approves.

| Sc | Title | Ganguli lines | Verdict | Shots | Time | 3d / ai | Grades | Sets | Files |
|---|---|---|---|---|---|---|---|---|---|
| 01 | Durvasa's Boon | 13314-13332 | canon | 12 | 75 s | 11 / 1 | S2 A3 B7 | MTH | [cards](sc01/shots.md) · [canon](sc01/canon_check.md) · [layout](sc01/layout_sc01.py) |
| 02 | The Sun Answers | 13331-13358; B03 32290-32298 | canon + dramatised | 13 | 85 s | 12 / 1 | S4 A5 B3 C1 | MTH | [cards](sc02/shots.md) · [canon](sc02/canon_check.md) · [layout](sc02/layout_sc02.py) |
| 03 | Born in Armour | 13358-13367; B03 32304-32321 | canon | 11 | 70 s | 11 / 0 | S2 A3 B5 C1 | MTH | [cards](sc03/shots.md) · [canon](sc03/canon_check.md) · [layout](sc03/layout_sc03.py) |
| 04 | The River Aswa | 13367-13368; B03 32322-32371 | canon | 14 | 90 s | 9 / 5 | S3 A2 B9 | GNG | [cards](sc04/shots.md) · [canon](sc04/canon_check.md) · [layout](sc04/layout_sc04.py) |
| 05 | The Charioteer's Son | 13368-13372; B03 32380-32405 | canon | 11 | 65 s | 9 / 2 | S1 A3 B7 | GNG | [cards](sc05/shots.md) · [canon](sc05/canon_check.md) · [layout](sc05/layout_sc05.py) |
| 06 | The Blindfold | 13282-13302 | canon | 13 | 80 s | 11 / 2 | S3 A4 B6 | HIL + HST | [cards](sc06/shots.md) · [canon](sc06/canon_check.md) · [layout](sc06/layout_sc06.py) |
| 07 | Two Brides for Pandu | 13404-13425; 13434-13484; 13553-13569 | dramatised | 13 | 75 s | 9 / 4 | S1 A3 B9 | MTH + HIL + HST + HIM | [cards](sc07/shots.md) · [canon](sc07/canon_check.md) · [layout](sc07/layout_sc07.py) |
| 08 | The Deer in the Glade | 13833-13920 | changed | 14 | 90 s | 13 / 1 | S3 A7 B4 | HIM | [cards](sc08/shots.md) · [canon](sc08/canon_check.md) · [layout](sc08/layout_sc08.py) |
| 09 | The King Gives Away His Crown | 13932-14051 | canon | 12 | 75 s | 9 / 3 | A4 B8 | HIM | [cards](sc09/shots.md) · [canon](sc09/canon_check.md) · [layout](sc09/layout_sc09.py) |
| 10 | The Mantra Spoken Again | 14141-14430 | canon | 13 | 80 s | 11 / 2 | S3 A7 B3 | HIM | [cards](sc10/shots.md) · [canon](sc10/canon_check.md) · [layout](sc10/layout_sc10.py) |
| 11 | The Mass of Flesh | 13618-13653; 13732-13758 | dramatised | 16 | 95 s | 15 / 1 | S4 A5 B6 C1 | HST | [cards](sc11/shots.md) · [canon](sc11/canon_check.md) · [layout](sc11/layout_sc11.py) |
| 12 | Two Births in One Day | 14434-14458; 13657-13690 | canon | 16 | 85 s | 14 / 2 | S1 A8 B7 | HIM + HST | [cards](sc12/shots.md) · [canon](sc12/canon_check.md) · [layout](sc12/layout_sc12.py) |
| 13 | Indra's Son | 14462-14579 | canon | 15 | 85 s | 12 / 3 | A5 B8 C2 | HIM | [cards](sc13/shots.md) · [canon](sc13/canon_check.md) · [layout](sc13/layout_sc13.py) |
| 14 | Madri's Twins | 14603-14695 | canon | 12 | 70 s | 11 / 1 | A4 B8 | HIM | [cards](sc14/shots.md) · [canon](sc14/canon_check.md) · [layout](sc14/layout_sc14.py) |
| 15 | Spring | 14707-14784; 14856-14859 | changed | 15 | 80 s | 13 / 2 | S4 A7 B4 | HIM | [cards](sc15/shots.md) · [canon](sc15/canon_check.md) · [layout](sc15/layout_sc15.py) |

Sets (blockout proxy worlds): GNG Ganga riverbank (Yamuna landing is a re-dress) (25 shots); HIM Himalaya: Ganga's source pool, Shatasringa forest, Meru slope (92 shots); HST Hastinapura palace in white marble (26 shots); MTH Mathura / Kuntibhoja's house: courtyard, roof terrace (42 shots); HIL Hill kingdoms: Gandhara hill court (15 shots).

## Questions for sai

Gathered from each scene's canon_check.md; answer there or here and the scene files follow.

- **sc01:** **Narrator VO in S01-S02** (13314-13316, 13319-13321): keep it (as in S1E02 sc01) or play the scene without words until Durvasa speaks? The cue sheet has no VO here yet.
- **sc01:** **S07 vision:** a stag and a drawn bow only, never the shot itself. Enough, or cut to the stag alone?
- **sc02:** **Where the light enters (S12):** at the brow (as drawn) or a point of light at the navel with no hand (closer to B03 32280-32281)?
- **sc02:** **Roof or chamber:** Vana places her "in her chamber on a rich bed" watching the sun rise (B03 32134-32136). Keep the roof terrace (the episode set) or move to her chamber with an east window?
- **sc03:** **Infant Karna's mail and earrings:** the locked `karna` passport has "bare earlobes with no earrings" (the adult, after Indra). The infant needs its own descriptor in a file beside the locked passport (episode question 5).
- **sc04:** **Kunti's prayer** is two short lines from a long lament (B03 32325-32355). Add a third (the lines about the woman who will adopt him, B03 32343-32353), or keep two for time?
- **sc05:** **Radha's spoken "Vasusena. Born with wealth." (S10)** is an added line (Ganguli narrates the naming). Keep it, or play the moment in silence with the narrator naming him in VO?
- **sc05:** **The instrument (S06):** the iron point of Adhiratha's goad, or a small bronze knife? (His passport gives him a coiled whip at the hip and no goad; if the goad stays, the passport needs it.)
- **sc06:** Keep the narrator VO in S02 (and add it to `../sound_cues.md`), or play the boon silently?
- **sc06:** S02 shows Gandhari worshipping at a fire altar with no image of Siva. OK, or should the shrine show a Siva emblem?
- **sc07:** `@shalya` is a locked hero whose passport is the war-era charioteer. S08 and S10 need a younger Shalya (the king of Madra at his sister's wedding); may we add a young variant beside the locked passport (as asked for Karna and Arjuna in episode question 5)?
- **sc08:** S10's curse line is the episode's trimmed paraphrase (episode open question 3); this scene follows that answer.
- **sc08:** S02 adds a beat where the doe rests her head on the stag's neck, to show they are a pair without showing mating. OK?
- **sc09:** S06: Ganguli has Pandu give away "the big jewel in his diadem" (14026), while his passport's hunter-king costume swaps the crown for a teal cloth band. Review fix: he keeps the teal band on his brow and takes the diadem out of a folded cloth (carried, not worn). OK, or should he wear the crown in this scene?
- **sc10:** Kunti's look on Shatashringa: her passport already has a forest row (ornaments given away, 14027-14028: plain coral cotton). Review fix: S02 now uses it, as sc12 and sc14 do. Undyed cloth is kept for the widow years.
- **sc11:** Is the dark iron-grey shape under cloth (S07) far enough from 'a ball of flesh' for the bible, or should we hold only on the cloth?
- **sc12:** The tiger: keep it to head and shoulders at the rock edge (S07), or show only its shadow?
- **sc13:** Kunti's refusal of a fourth invocation (14583-14591) follows straight after this scene in Ganguli. It stays out for time (episode canon_check); add it as a short tag to S15?
- **sc14:** The Ashvins have one tag and one rig, mirrored left and right (S08). OK, or two rigs with small differences?
- **sc15:** S14 shows Madri walking into the glow and out of frame (episode open question 1). Keep, or cut on Kunti's bow (S13) and leave the pyre to S1E05?
