# Choreography: the mace duel and Brihannala's lesson

Previz package for two set pieces: a high-end battle and a dance with music. Lane L0 (sai agent). Nothing here is
signed off by sai, and nothing in `studio/episodes/` was edited: these folders add to the specs, they don't replace them.

| Sequence | Episode, scene | Length | Canon |
|---|---|---|---|
| **The Mace Duel**: Bhima vs Duryodhana at Samantapanchaka | S6E22 sc10 (anchors E22-10-01..06) | 90 s | B09-shalya.txt 7564-7721 |
| **Brihannala's Lesson**: Arjuna in disguise teaches Princess Uttara and her maidens | S4E15 sc03 (expands E15-03-01, dramatised) | 75 s | B04-virata.txt 941-965, 1963-1967, 6296-6309 |

Both at 24 fps. Battle hit points: clash 9.0, head blow 38.0, hurl 50.0, Kausika hops 51.0, chest 53.5, flank 63.0,
forehead 68.0, the fall 71.5, rise 74.0, Bhima down 78.0, flowers from 81, rise 88 s. Dance: 96 BPM, 8-count
Adi-tala cycles of 5.0 s, double speed from 40 s, final pose on the sam at 70.0 s.

## What is where

| Folder | Contents |
|---|---|
| `canon_check.md` | Every beat marked canon / dramatised / added / changed, with flags for sai |
| `research/` | Gada-yuddha (Ganguli close-read + Agni Purana), screen fight design, classical dance (Natya Shastra), music/raga/tala, free mocap licences, Ganguli excerpts |
| `battle_mace_duel/`, `dance_brihannala/` | `choreography.md` (beat sheet, every count or blow), `moves.json` (blocking spec), `coverage.json` + `shot_list.md` (22 and 16 sub-shots), `floorplan/`, `storyboard/` sheets, `blocking/` (Blender scripts) |
| `music/` | `score_plan.md` (cue sheets), `gen_temp_score.py` (original generated temp score), `candidates.csv` (free CC0/CC-BY music, licences checked) |
| `sound/` | Frame-accurate SFX spotting using only Freesound ids already in the asset catalogue |
| `mocap/` | `clip_picks.csv`, `fetch_free_mocap.py` (for the PC), `bvh_adapter.py` (any BVH -> the FreeMoCap retarget pipeline), tests, `RETARGET_RUNBOOK.md` |
| `sets/` | Previz set blockouts (duel ground, dancing hall) built by `tools/build_sets.py` |
| `tools/` | Storyboard, floor plan, set and animatic builders |

Heavy outputs (renders, playblasts, animatics, temp audio, .blend and FBX) are not in git. They are in the project's
shared files under `choreography/` and are rebuilt by the scripts here.

## Rules kept

No gore (no blood, wounds or bone sounds; the thigh blow belongs to sc11 and is not in this package). Uttara is
framed as a pupil only: modest costume, full figures, hands and faces. Licences: CC0, CC-BY or Mixamo only; NC, ND
and SA sources are listed as excluded. Blender 5.3. No paid tools.
