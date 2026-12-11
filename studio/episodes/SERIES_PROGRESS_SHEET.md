# Series progress sheet

Generated 2026-12-11 (UTC) by `studio/episodes/_series_spec/build_progress_sheet.py`. Do not edit by hand. Regenerate from the repo root with:

```
python3 studio/episodes/_series_spec/build_progress_sheet.py
```

**Route rule (Decision A, sai, 9 Dec 2026):** `route: "ai"` only when `shot_type` is `establishing_wide`, `crowd`, `sky`, `water`; every other shot (hero close-up, dialogue, action, combat, astra, sacred, emotional) is `3d` (Blender 5.3 + Unreal 5.8). Every `ai` shot needs a `route_note`.

Sources: `studio/episodes/s[1-7]eNN_*/shots.json` (S1E01 from its per-scene `sc0*/shots.json`), `canon_check.md`, `sound_cues.md`, `studio/series_plan.md`, `studio/cast/*/passport.md`. Runtime is the sum of shot `dur`. Spoken seconds are estimated at 2.3 words/s from the English subtitle text in each shot's `dialogue[].line`. The teaser (`ep01_arjuna_vs_karna`) is kept out of the series totals and listed on its own.

## Series totals

| Measure | Value |
|---|---|
| Episodes specced | 24 of 24 in series_plan.md |
| Scenes | 360 |
| Anchor shots | 1816 |
| 3d shots | 1538 (84.7%) |
| ai shots | 266 (14.6%) |
| Unrouted shots (no `route` field) | 12 (0.7%) |
| Runtime (sum of shot dur) | 27985 s = 466.4 min (targets: 27985 s = 466.4 min) |
| Dialogue / VO | 19845 words in 936 shots, about 143.8 min spoken |
| Distinct speaking characters (@tags) | 120 |
| Untagged speaker labels (crowd, VO, chorus) | 25 |
| Distinct on-screen character tags | 163 (incl. teaser) |
| Passports existing | 162 (`studio/cast/*/passport.md`; 162 of them used by a tag) |
| Tags with no passport | 4 |
| Shot canon verdicts | canon 1608 / dramatised 182 / added 9 / changed 17 |
| sai sign-off boxes ticked | 3 of 116 |
| Period/look checklist boxes ticked | 0 of 285 |

## Per episode

| S/E | Title | Scenes | Shots | 3d | ai | ai % | Runtime s | Dlg words | Est. spoken s | Shots w/ dlg | canon | dram. | added | changed | Sign-off ticked | Worlds |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| S1E01 | The Scribe | 15 | 60 | 40 (+12 unrouted) | 8 | 13.3% | 385 | 538 | 234 | 26 | 51 | 8 | 1 | 0 | 3/3 | L_ForestRuins, L_Hastinapur, L_Hermitage |
| S1E02 | The River and the Vow | 15 | 79 | 64 | 15 | 19.0% | 1200 | 722 | 314 | 38 | 68 | 11 | 0 | 0 | 0/6 | L_Ganga, L_Hastinapur, L_Himalaya, L_Vishvarupa |
| S1E03 | Three Princesses, Three Sons | 15 | 70 | 60 | 10 | 14.3% | 1200 | 482 | 210 | 29 | 49 | 21 | 0 | 0 | 0/5 | L_Ganga, L_Hastinapur, L_Hermitage, L_Panchala, L_Vishvarupa |
| S1E04 | Born of Gods | 15 | 71 | 56 | 15 | 21.1% | 1200 | 499 | 217 | 23 | 58 | 9 | 0 | 4 | 0/4 | L_Ganga, L_Hastinapur, L_HillKingdoms, L_Himalaya, L_Mathura |
| S1E05 | The Tournament | 15 | 75 | 64 | 11 | 14.7% | 1200 | 721 | 313 | 31 | 69 | 6 | 0 | 0 | 0/4 | L_Arena, L_ForestRuins, L_Ganga, L_Hastinapur, L_Hermitage, L_Panchala |
| S2E06 | The House of Lac | 15 | 69 | 53 | 16 | 23.2% | 1200 | 648 | 282 | 35 | 66 | 3 | 0 | 0 | 0/4 | L_Ganga, L_Hastinapur, L_Himalaya, L_Varanavata |
| S2E07 | The Swayamvara | 15 | 76 | 63 | 13 | 17.1% | 1200 | 824 | 358 | 35 | 74 | 2 | 0 | 0 | 0/5 | L_Panchala, L_Varanavata |
| S2E08 | Khandava | 15 | 78 | 58 | 20 | 25.6% | 1200 | 563 | 245 | 30 | 70 | 8 | 0 | 0 | 0/5 | L_Dwaraka, L_Ganga, L_Hastinapur, L_HillKingdoms, L_Indraprastha, L_Khandava |
| S3E09 | The Hall of Illusions | 15 | 75 | 60 | 15 | 20.0% | 1200 | 610 | 265 | 32 | 68 | 7 | 0 | 0 | 0/5 | L_Hastinapur, L_HillKingdoms, L_Himalaya, L_Indraprastha, L_Khandava, L_MayaSabha |
| S3E10 | The Dice | 15 | 78 | 71 | 7 | 9.0% | 1200 | 1038 | 451 | 60 | 74 | 4 | 0 | 0 | 0/4 | L_Dwaraka, L_Hastinapur, L_MayaSabha |
| S4E11 | The Hunter | 15 | 82 | 68 | 14 | 17.1% | 1200 | 681 | 296 | 36 | 79 | 3 | 0 | 0 | 0/5 | L_Cosmic, L_ForestRuins, L_Himalaya |
| S4E12 | Nala and Damayanti | 15 | 77 | 62 | 15 | 19.5% | 1200 | 1147 | 499 | 50 | 73 | 4 | 0 | 0 | 0/4 | L_ForestRuins, L_Hastinapur, L_Khandava, L_Nishadha |
| S4E13 | Bhima and Hanuman | 15 | 75 | 64 | 11 | 14.7% | 1200 | 826 | 359 | 42 | 71 | 4 | 0 | 0 | 0/5 | L_ForestRuins, L_Ganga, L_Himalaya |
| S4E14 | Savitri | 15 | 78 | 70 | 8 | 10.3% | 1200 | 1378 | 599 | 53 | 69 | 8 | 0 | 1 | 0/6 | L_ForestRuins, L_Hastinapur, L_Hermitage |
| S4E15 | The Year in Disguise | 15 | 76 | 71 | 5 | 6.6% | 1200 | 1269 | 552 | 49 | 70 | 6 | 0 | 0 | 0/6 | L_Hastinapur, L_Virata |
| S5E16 | The Embassy | 15 | 79 | 67 | 12 | 15.2% | 1200 | 1108 | 482 | 46 | 74 | 5 | 0 | 0 | 0/5 | L_Ganga, L_Hastinapur, L_Virata, L_Vishvarupa |
| S5E17 | The Gita | 15 | 76 | 69 | 7 | 9.2% | 1200 | 1227 | 533 | 52 | 63 | 13 | 0 | 0 | 0/5 | L_Hastinapur, L_Kurukshetra, L_Vishvarupa |
| S5E18 | Bed of Arrows | 15 | 75 | 65 | 10 | 13.3% | 1200 | 816 | 355 | 40 | 66 | 9 | 0 | 0 | 0/7 | L_Hastinapur, L_Kurukshetra |
| S6E19 | The Wheel Formation | 15 | 75 | 67 | 8 | 10.7% | 1200 | 661 | 287 | 33 | 63 | 12 | 0 | 0 | 0/5 | L_Kurukshetra |
| S6E20 | Night Battle | 15 | 84 | 71 | 13 | 15.5% | 1200 | 570 | 248 | 32 | 78 | 6 | 0 | 0 | 0/4 | L_Hermitage, L_Kurukshetra |
| S6E21 | The Anjalika | 15 | 77 | 69 | 8 | 10.4% | 1200 | 861 | 374 | 45 | 58 | 14 | 4 | 1 | 0/5 | L_Kurukshetra |
| S6E22 | The Mace | 15 | 78 | 69 | 9 | 11.5% | 1200 | 1028 | 447 | 46 | 74 | 4 | 0 | 0 | 0/5 | L_Kurukshetra |
| S7E23 | The Night Raid | 15 | 77 | 70 | 7 | 9.1% | 1200 | 742 | 323 | 32 | 59 | 7 | 0 | 11 | 0/5 | L_Ganga, L_Kurukshetra, L_Virata |
| S7E24 | Gandhari's Curse | 15 | 76 | 67 | 9 | 11.8% | 1200 | 886 | 385 | 41 | 64 | 8 | 4 | 0 | 0/4 | L_Ganga, L_Hastinapur, L_Hermitage, L_Kurukshetra |
| **Total** |  | 360 | 1816 | 1538 | 266 | 14.6% | 27985 | 19845 | 8628 | 936 | 1608 | 182 | 9 | 17 | 3/116 |  |

Sign-off counts only the boxes under `## Sign-off` in `canon_check.md` (sai's decisions); the period and look checklist boxes are counted separately below.

Notes on episode data:

- S1E01: `sc01/shots.json` (12 shots) has no route, shot_type, matched_ue5_world, dialogue, scenes list.
- S1E01: split into 3 per-scene files (sc01, sc02, sc03); scene count taken from the canon_check.md scene table (15 rows).

### Cross-checks

| S/E | validate_specs (shots/3d/ai/s) | Match | Look boxes ticked | Cue-sheet VO rows | Cue-sheet VO s | Shot dlg lines | FS ids in cues |
|---|---|---|---|---|---|---|---|
| S1E01 | not run (no top-level shots.json) | - | 0/6 | no sound_cues.md | - | 31 | - |
| S1E02 | 79/64/15/1200 | yes | 0/10 | 53 | 319 | 53 | 26 |
| S1E03 | 70/60/10/1200 | yes | 0/10 | 34 | 209 | 34 | 37 |
| S1E04 | 71/56/15/1200 | yes | 0/11 | 37 | 218 | 37 | 36 |
| S1E05 | 75/64/11/1200 | yes | 0/12 | 57 | 292 | 56 | 41 |
| S2E06 | 69/53/16/1200 | yes | 0/10 | 47 | 248 | 47 | 51 |
| S2E07 | 76/63/13/1200 | yes | 0/11 | 57 | 333 | 57 | 37 |
| S2E08 | 78/58/20/1200 | yes | 0/17 | 42 | 241 | 42 | 46 |
| S3E09 | 75/60/15/1200 | yes | 0/12 | 40 | 268 | 40 | 43 |
| S3E10 | 78/71/7/1200 | yes | 0/11 | 68 | 455 | 68 | 30 |
| S4E11 | 82/68/14/1200 | yes | 0/12 | 51 | 273 | 51 | 36 |
| S4E12 | 77/62/15/1200 | yes | 0/13 | 79 | 443 | 79 | 51 |
| S4E13 | 75/64/11/1200 | yes | 0/12 | 51 | 365 | 50 | 34 |
| S4E14 | 78/70/8/1200 | yes | 0/17 | 101 | 610 | 101 | 52 |
| S4E15 | 76/71/5/1200 | yes | 0/11 | 81 | 492 | 81 | 58 |
| S5E16 | 79/67/12/1200 | yes | 0/13 | 55 | 454 | 55 | 51 |
| S5E17 | 76/69/7/1200 | yes | 0/12 | 65 | 541 | 65 | 31 |
| S5E18 | 75/65/10/1200 | yes | 0/13 | 48 | 340 | 48 | 38 |
| S6E19 | 75/67/8/1200 | yes | 0/13 | 44 | 263 | 44 | 32 |
| S6E20 | 84/71/13/1200 | yes | 0/13 | 37 | 249 | 37 | 45 |
| S6E21 | 77/69/8/1200 | yes | 0/12 | 71 | 365 | 71 | 30 |
| S6E22 | 78/69/9/1200 | yes | 0/10 | 58 | 423 | 58 | 60 |
| S7E23 | 77/70/7/1200 | yes | 0/14 | 57 | 327 | 57 | 55 |
| S7E24 | 76/67/9/1200 | yes | 0/10 | 46 | 406 | 46 | 38 |

Cue-sheet VO rows/seconds are read from the `| Shot | Who | Line | ... s |` tables in each `sound_cues.md` (seconds as the writer estimated them, mostly at about 2.5 words/s); they are a cross-check on the shot dialogue, not the source of the dialogue columns above.

## Teaser (reused in S6E21)

| Folder | Title | Shots | 3d | ai | ai % | Runtime s | Characters |
|---|---|---|---|---|---|---|---|
| ep01_arjuna_vs_karna (teaser, reused in S6E21) | The Anjalika | 22 | 19 | 3 | 13.6% | 90 | @arjuna, @arjuna_bare, @karna, @krishna |

Teaser shots carry `route` but no `shot_type`, `scene` or `matched_ue5_world`, so they are not in the shot-type or worlds tables.

## Cast appearances

One row per `@tag` used in a shot's `chars` or as a dialogue speaker. Shots = series shots with the tag on screen (teaser counted separately); Eps counts episodes where the tag is on screen or speaks. Passport status: **locked**, **v2 text lock candidate**, **missing**, or other (summarised).

| Tag | Shots | Eps | Episodes | Dlg lines | Teaser shots | Passport |
|---|---|---|---|---|---|---|
| `@arjuna` | 349 | 20 | S1E04, S1E05, S2E06, S2E07, S2E08, S3E09, S3E10, S4E11, S4E13, S4E14, S4E15, S5E16, S5E17, S5E18, S6E19, S6E20, S6E21, S6E22, S7E23, S7E24 | 111 | 5 | locked |
| `@bhima` | 236 | 21 | S1E04, S1E05, S2E06, S2E07, S2E08, S3E09, S3E10, S4E11, S4E12, S4E13, S4E14, S4E15, S5E16, S5E17, S5E18, S6E19, S6E20, S6E21, S6E22, S7E23, S7E24 | 58 |  | v2 text lock candidate |
| `@yudhishthira` | 230 | 21 | S1E04, S1E05, S2E06, S2E07, S2E08, S3E09, S3E10, S4E11, S4E12, S4E13, S4E14, S4E15, S5E16, S5E17, S5E18, S6E19, S6E20, S6E21, S6E22, S7E23, S7E24 | 113 |  | v2 text lock candidate |
| `@krishna` | 216 | 14 | S2E07, S2E08, S3E09, S3E10, S4E15, S5E16, S5E17, S5E18, S6E19, S6E20, S6E21, S6E22, S7E23, S7E24 | 125 | 6 | locked |
| `@karna` | 125 | 14 | S1E04, S1E05, S2E06, S2E07, S3E10, S4E14, S4E15, S5E16, S5E17, S5E18, S6E19, S6E20, S6E21, S7E24 | 53 | 9 | locked |
| `@duryodhana` | 122 | 16 | S1E04, S1E05, S2E06, S2E07, S3E09, S3E10, S4E15, S5E16, S5E17, S5E18, S6E19, S6E20, S6E21, S6E22, S7E23, S7E24 | 53 |  | v2 text lock candidate |
| `@bhishma` | 92 | 11 | S1E03, S1E04, S1E05, S2E06, S2E08, S3E09, S3E10, S4E15, S5E16, S5E17, S5E18 | 38 |  | v2 text lock candidate |
| `@draupadi` | 90 | 12 | S2E07, S2E08, S3E10, S4E11, S4E12, S4E13, S4E14, S4E15, S5E16, S6E19, S7E23, S7E24 | 49 |  | v2 text lock candidate |
| `@kunti` | 88 | 8 | S1E04, S1E05, S2E06, S2E07, S2E08, S5E16, S6E21, S7E24 | 24 |  | v2 text lock candidate |
| `@nakula` | 80 | 18 | S1E04, S1E05, S2E06, S2E07, S2E08, S3E09, S3E10, S4E11, S4E12, S4E13, S4E14, S4E15, S5E17, S5E18, S6E19, S6E22, S7E23, S7E24 | 2 |  | v2 text lock candidate |
| `@drona` | 79 | 9 | S1E05, S2E06, S3E10, S4E15, S5E16, S5E17, S5E18, S6E19, S6E20 | 32 |  | v2 text lock candidate |
| `@sahadeva` | 78 | 18 | S1E04, S1E05, S2E06, S2E07, S2E08, S3E09, S3E10, S4E11, S4E12, S4E13, S4E14, S4E15, S5E17, S5E18, S6E19, S6E22, S7E23, S7E24 | 2 |  | v2 text lock candidate |
| `@ashvatthama` | 60 | 7 | S1E05, S4E15, S6E19, S6E20, S6E22, S7E23, S7E24 | 25 |  | v2 text lock candidate |
| `@dhritarashtra` | 55 | 11 | S1E03, S1E04, S1E05, S2E06, S2E08, S3E09, S3E10, S5E16, S5E17, S5E18, S7E24 | 21 |  | v2 text lock candidate |
| `@vyasa` | 52 | 12 | S1E01, S1E03, S1E04, S2E06, S2E07, S2E08, S3E09, S4E11, S5E17, S7E23, S7E24, voice only: S1E02 | 36 |  | v2 text lock candidate |
| `@kripa` | 39 | 10 | S1E05, S2E06, S3E10, S4E15, S5E16, S6E19, S6E20, S6E22, S7E23, S7E24 | 11 |  | v2 text lock candidate |
| `@gandhari` | 36 | 5 | S1E04, S1E05, S3E10, S5E16, S7E24 | 20 |  | v2 text lock candidate |
| `@abhimanyu` | 32 | 3 | S2E08, S4E15, S6E19 | 8 |  | v2 text lock candidate |
| `@shantanu` | 32 | 1 | S1E02 | 11 |  | v2 text lock candidate |
| `@nala` | 31 | 1 | S4E12 | 14 |  | v2 text lock candidate |
| `@vidura` | 31 | 7 | S1E03, S1E04, S1E05, S2E06, S3E10, S5E16, S7E24 | 14 |  | v2 text lock candidate |
| `@savitri` | 30 | 1 | S4E14 | 23 |  | v2 text lock candidate |
| `@damayanti` | 28 | 1 | S4E12 | 20 |  | v2 text lock candidate |
| `@indra` | 28 | 7 | S1E04, S2E07, S2E08, S4E11, S4E12, S4E14, voice only: S6E21 | 18 |  | v2 text lock candidate |
| `@shakuni` | 28 | 7 | S1E04, S2E06, S2E07, S3E09, S3E10, S5E16, S6E22 | 18 |  | v2 text lock candidate |
| `@kirata_shiva` | 26 | 1 | S4E11 | 15 |  | v2 text lock candidate |
| `@pandu` | 26 | 3 | S1E03, S1E04, S3E09 | 5 |  | v2 text lock candidate |
| `@ganga` | 25 | 1 | S1E02 | 13 |  | v2 text lock candidate |
| `@jayadratha` | 23 | 3 | S4E13, S6E19, S6E20 | 6 |  | v2 text lock candidate |
| `@kritavarma` | 23 | 5 | S5E16, S6E19, S6E22, S7E23, S7E24 | 1 |  | v2 text lock candidate |
| `@balarama` | 22 | 5 | S2E07, S2E08, S3E09, S5E16, S6E22 | 6 |  | v2 text lock candidate |
| `@hanuman` | 22 | 1 | S4E13 | 17 |  | v2 text lock candidate |
| `@devavrata` | 21 | 1 | S1E02 | 6 |  | v2 text lock candidate |
| `@dushmanta` | 21 | 1 | S1E01 | 13 |  | v2 text lock candidate |
| `@satyavati` | 21 | 2 | S1E02, S1E03 | 10 |  | v2 text lock candidate |
| `@duhshasana` | 20 | 6 | S2E06, S3E10, S5E16, S5E18, S6E19, S6E21 | 3 |  | v2 text lock candidate |
| `@shalya` | 20 | 4 | S1E04, S2E07, S6E21, S6E22 | 12 |  | locked (per AGENT_BRIEF) (file has no lock line; header: 'Shalya: passport (v1, 2026-11-26)') |
| `@yama` | 20 | 4 | S1E03, S4E11, S4E12, S4E14 | 9 |  | v2 text lock candidate |
| `@agni` | 19 | 2 | S2E08, S4E12 | 4 |  | v2 text lock candidate |
| `@drupada` | 19 | 2 | S1E05, S2E07 | 8 |  | v2 text lock candidate |
| `@narada` | 19 | 5 | S2E08, S3E09, S4E14, S5E16, S7E23 | 12 |  | v2 text lock candidate |
| `@shakuntala` | 19 | 1 | S1E01 | 12 |  | v2 text lock candidate |
| `@madri` | 16 | 1 | S1E04 | 3 |  | v2 text lock candidate |
| `@uttara_kumara` | 15 | 1 | S4E15 | 8 |  | v2 text lock candidate |
| `@virata` | 14 | 1 | S4E15 | 4 |  | v2 text lock candidate |
| `@nala_bahuka` | 13 | 1 | S4E12 | 7 |  | v2 text lock candidate |
| `@sanjaya` | 13 | 6 | S5E16, S5E17, S5E18, S6E22, S7E24, voice only: S6E21 | 9 |  | v2 text lock candidate |
| `@ambika` | 12 | 1 | S1E03 | 0 |  | v2 text lock candidate |
| `@dhrishtadyumna` | 12 | 4 | S2E07, S6E19, S6E20, S7E23 | 6 |  | v2 text lock candidate |
| `@satyavan` | 12 | 1 | S4E14 | 4 |  | v2 text lock candidate |
| `@amba` | 11 | 1 | S1E03 | 3 |  | v2 text lock candidate |
| `@ambalika` | 11 | 1 | S1E03 | 0 |  | v2 text lock candidate |
| `@ekalavya` | 11 | 1 | S1E05 | 2 |  | v2 text lock candidate |
| `@ganesha` | 11 | 2 | S1E01, S7E24 | 0 |  | v2 text lock candidate |
| `@varuna` | 11 | 3 | S2E08, S4E11, S4E12 | 2 |  | v2 text lock candidate |
| `@arjuna_bare` | 10 | 1 | S6E21 | 1 | 4 | locked |
| `@ashwapati` | 10 | 1 | S4E14 | 8 |  | v2 text lock candidate |
| `@ghatotkacha` | 10 | 2 | S2E06, S6E20 | 3 |  | v2 text lock candidate |
| `@jarasandha` | 10 | 2 | S2E07, S3E09 | 2 |  | v2 text lock candidate |
| `@satyaki` | 10 | 4 | S5E16, S6E19, S6E20, S7E23 | 2 |  | v2 text lock candidate |
| `@subhadra` | 10 | 2 | S2E08, S6E19 | 4 |  | v2 text lock candidate |
| `@uttara` | 10 | 4 | S4E15, S6E19, S7E23, S7E24 | 3 |  | v2 text lock candidate |
| `@bharata_boy` | 9 | 1 | S1E01 | 0 |  | v2 text lock candidate |
| `@kichaka` | 9 | 1 | S4E15 | 5 |  | v2 text lock candidate |
| `@shishupala` | 9 | 2 | S2E07, S3E09 | 4 |  | v2 text lock candidate |
| `@hidimbi` | 8 | 1 | S2E06 | 3 |  | v2 text lock candidate |
| `@maya` | 8 | 2 | S2E08, S3E09 | 3 |  | v2 text lock candidate |
| `@dyumatsena` | 7 | 1 | S4E14 | 4 |  | v2 text lock candidate |
| `@kanwa` | 7 | 2 | S1E01, S5E16 | 3 |  | v2 text lock candidate |
| `@pratipa` | 7 | 1 | S1E02 | 3 |  | v2 text lock candidate |
| `@purochana` | 7 | 1 | S2E06 | 0 |  | v2 text lock candidate |
| `@shikhandi` | 7 | 2 | S5E18, S7E23 | 0 |  | v2 text lock candidate |
| `@brahma` | 6 | 3 | S1E01, S1E02, S2E08 | 3 |  | v2 text lock candidate |
| `@dhaumya` | 6 | 5 | S2E07, S3E10, S4E11, S4E13, S7E24 | 1 |  | v2 text lock candidate |
| `@surya` | 6 | 4 | S1E04, S4E14, voice only: S5E16, S6E21 | 9 |  | v2 text lock candidate |
| `@uma` | 6 | 2 | S4E11, S4E13 | 0 |  | v2 text lock candidate |
| `@dyu` | 5 | 1 | S1E02 | 3 |  | v2 text lock candidate |
| `@kali` | 5 | 1 | S4E12 | 5 |  | v2 text lock candidate |
| `@rituparna` | 5 | 1 | S4E12 | 3 |  | v2 text lock candidate |
| `@salwa` | 5 | 1 | S1E03 | 2 |  | v2 text lock candidate |
| `@sudeshna` | 5 | 1 | S4E15 | 3 |  | v2 text lock candidate |
| `@yaksha` | 5 | 1 | S4E14 | 10 |  | v2 text lock candidate |
| `@ambika_maid` | 4 | 1 | S1E03 | 0 |  | v2 text lock candidate |
| `@fisher_chief` | 4 | 1 | S1E02 | 5 |  | v2 text lock candidate |
| `@indrasena_boy` | 4 | 1 | S4E12 | 0 |  | v2 text lock candidate |
| `@indrasena_girl` | 4 | 1 | S4E12 | 0 |  | v2 text lock candidate |
| `@kunti_nurse` | 4 | 1 | S1E04 | 0 |  | v2 text lock candidate |
| `@parashurama` | 4 | 2 | S5E16, S6E21 | 3 |  | v2 text lock candidate |
| `@pushkara` | 4 | 1 | S4E12 | 1 |  | v2 text lock candidate |
| `@saivya` | 4 | 1 | S4E14 | 0 |  | v2 text lock candidate |
| `@sumitra` | 4 | 1 | S6E19 | 1 |  | v2 text lock candidate |
| `@vichitravirya` | 4 | 1 | S1E03 | 0 |  | v2 text lock candidate |
| `@vidura_miner` | 4 | 1 | S2E06 | 1 |  | v2 text lock candidate |
| `@vriddhakshatra` | 4 | 1 | S6E20 | 0 |  | v2 text lock candidate |
| `@adhiratha` | 3 | 2 | S1E04, S1E05 | 1 |  | v2 text lock candidate |
| `@brihadashwa` | 3 | 1 | S4E12 | 3 |  | v2 text lock candidate |
| `@daruka` | 3 | 1 | S5E16 | 0 |  | v2 text lock candidate |
| `@dharma` | 3 | 2 | S1E04, S4E14 | 4 |  | v2 text lock candidate |
| `@duhshasana_son` | 3 | 1 | S6E19 | 1 |  | v2 text lock candidate |
| `@durvasa` | 3 | 1 | S1E04 | 1 |  | v2 text lock candidate |
| `@ekachakra_brahmana` | 3 | 2 | S2E06, voice only: S2E07 | 7 |  | v2 text lock candidate |
| `@hidimba` | 3 | 1 | S2E06 | 1 |  | v2 text lock candidate |
| `@karkotaka` | 3 | 1 | S4E12 | 6 |  | v2 text lock candidate |
| `@kesini` | 3 | 1 | S4E12 | 2 |  | v2 text lock candidate |
| `@kripi` | 3 | 2 | S1E05, S7E24 | 0 |  | v2 text lock candidate |
| `@mahabhisha` | 3 | 1 | S1E02 | 0 |  | v2 text lock candidate |
| `@mandavya` | 3 | 1 | S1E03 | 2 |  | v2 text lock candidate |
| `@markandeya` | 3 | 1 | S4E14 | 2 |  | v2 text lock candidate |
| `@radha_suta` | 3 | 1 | S1E04 | 1 |  | v2 text lock candidate |
| `@shiva` | 3 | 3 | S4E13, S7E23, voice only: S6E19 | 5 |  | v2 text lock candidate |
| `@sudeva` | 3 | 1 | S4E12 | 1 |  | v2 text lock candidate |
| `@susarman` | 3 | 2 | S4E15, S6E19 | 2 |  | v2 text lock candidate |
| `@vaka` | 3 | 1 | S2E06 | 1 |  | v2 text lock candidate |
| `@vasishtha` | 3 | 1 | S1E02 | 2 |  | v2 text lock candidate |
| `@vidura_boatman` | 3 | 1 | S2E06 | 3 |  | v2 text lock candidate |
| `@viswamitra` | 3 | 1 | S1E01 | 0 |  | v2 text lock candidate |
| `@aswasena` | 2 | 2 | S2E08, voice only: S6E21 | 1 |  | v2 text lock candidate |
| `@brihadbala` | 2 | 1 | S6E19 | 0 |  | v2 text lock candidate |
| `@chedi_queen` | 2 | 1 | S3E09 | 1 |  | v2 text lock candidate |
| `@chedi_queen_mother` | 2 | 1 | S4E12 | 1 |  | v2 text lock candidate |
| `@dvapara` | 2 | 1 | S4E12 | 0 |  | v2 text lock candidate |
| `@gate_guardian` | 2 | 1 | S7E23 | 0 |  | v2 text lock candidate |
| `@kubera` | 2 | 2 | S4E11, S4E13 | 2 |  | v2 text lock candidate |
| `@lakshmana_kumara` | 2 | 1 | S6E19 | 0 |  | v2 text lock candidate |
| `@matali` | 2 | 1 | S4E11 | 2 |  | v2 text lock candidate |
| `@menaka` | 2 | 1 | S1E01 | 0 |  | v2 text lock candidate |
| `@pratikamin` | 2 | 1 | S3E10 | 2 |  | v2 text lock candidate |
| `@prishati` | 2 | 1 | S2E07 | 2 |  | v2 text lock candidate |
| `@sunanda` | 2 | 1 | S4E12 | 0 |  | v2 text lock candidate |
| `@ulupi` | 2 | 1 | S2E08 | 2 |  | v2 text lock candidate |
| `@varshneya` | 2 | 1 | S4E12 | 0 |  | v2 text lock candidate |
| `@vikarna` | 2 | 1 | S3E10 | 2 |  | v2 text lock candidate |
| `@yaja` | 2 | 1 | S2E07 | 2 |  | v2 text lock candidate |
| `@arjuna_boy` | 1 | 1 | S5E18 | 0 |  | missing |
| `@ashvins` | 1 | 1 | S1E04 | 0 |  | v2 text lock candidate |
| `@brahmana_daughter` | 1 | 1 | S2E06 | 0 |  | v2 text lock candidate |
| `@brahmana_son` | 1 | 1 | S2E06 | 0 |  | v2 text lock candidate |
| `@brahmana_wife` | 1 | 1 | S2E06 | 0 |  | v2 text lock candidate |
| `@chitrangada` | 1 | 1 | S2E08 | 0 |  | v2 text lock candidate |
| `@chitravahana` | 1 | 1 | S2E08 | 1 |  | v2 text lock candidate |
| `@dhatreyika` | 1 | 1 | S4E13 | 1 |  | v2 text lock candidate |
| `@duhshala` | 1 | 1 | S7E24 | 0 |  | v2 text lock candidate |
| `@dwaitavana_brahmana` | 1 | 1 | S4E14 | 1 |  | v2 text lock candidate |
| `@dyu_wife` | 1 | 1 | S1E02 | 1 |  | v2 text lock candidate |
| `@forest_hunter` | 1 | 1 | S4E12 | 0 |  | v2 text lock candidate |
| `@jara` | 1 | 1 | S3E09 | 0 |  | v2 text lock candidate |
| `@jimuta` | 1 | 1 | S4E15 | 0 |  | v2 text lock candidate |
| `@jivala` | 1 | 1 | S4E12 | 0 |  | v2 text lock candidate |
| `@kindama` | 1 | 1 | S1E04 | 3 |  | v2 text lock candidate |
| `@kotika` | 1 | 1 | S4E13 | 0 |  | v2 text lock candidate |
| `@kuru_minister` | 1 | 1 | S1E02 | 0 |  | v2 text lock candidate |
| `@malavi` | 1 | 1 | S4E14 | 0 |  | v2 text lock candidate |
| `@nishada_woman` | 1 | 1 | S2E06 | 0 |  | v2 text lock candidate |
| `@panchala_charioteer` | 1 | 1 | S7E23 | 2 |  | v2 text lock candidate |
| `@parashara` | 1 | 1 | S1E03 | 0 |  | v2 text lock candidate |
| `@parnada` | 1 | 1 | S4E12 | 2 |  | v2 text lock candidate |
| `@savitri_devi` | 1 | 1 | S4E14 | 2 |  | v2 text lock candidate |
| `@sri` | 1 | 1 | S2E07 | 0 |  | v2 text lock candidate |
| `@suvala` | 1 | 1 | S1E04 | 0 |  | v2 text lock candidate |
| `@varga` | 1 | 1 | S2E08 | 0 |  | v2 text lock candidate |
| `@vayu` | 1 | 1 | S1E04 | 1 |  | v2 text lock candidate |
| `@vidarbha_queen` | 1 | 1 | S4E12 | 0 |  | v2 text lock candidate |
| `@yuyutsu` | 1 | 1 | S5E17 | 0 |  | v2 text lock candidate |
| `@kala` | 0 | 1 | voice only: S6E21 | 1 |  | missing |
| `@rishis` | 0 | 1 | voice only: S6E21 | 1 |  | missing |
| `@sky_voices` | 0 | 1 | voice only: S6E19 | 1 |  | missing |

Passport status of used tags: locked 4, locked (per AGENT_BRIEF) 1, missing 4, v2 text lock candidate 157.

## Worlds needed

| World | Path | Status | Shots | 3d | ai | Eps | Episodes |
|---|---|---|---|---|---|---|---|
| L_Kurukshetra | `/Game/Kurukshetra/L_Kurukshetra` | built | 529 | 468 | 61 | 8 | S5E17, S5E18, S6E19, S6E20, S6E21, S6E22, S7E23, S7E24 |
| L_Hastinapur | `/Game/Hastinapur/L_Hastinapur` | built | 299 | 264 | 35 | 16 | S1E01, S1E02, S1E03, S1E04, S1E05, S2E06, S2E08, S3E09, S3E10, S4E12, S4E14, S4E15, S5E16, S5E17, S5E18, S7E24 |
| L_Ganga | `/Game/Unbuilt/L_Ganga` | **unbuilt** | 150 | 120 | 30 | 10 | S1E02, S1E03, S1E04, S1E05, S2E06, S2E08, S4E13, S5E16, S7E23, S7E24 |
| L_Himalaya | `/Game/Unbuilt/L_Himalaya` | **unbuilt** | 150 | 125 | 25 | 6 | S1E02, S1E04, S2E06, S3E09, S4E11, S4E13 |
| L_Panchala | `/Game/Unbuilt/L_Panchala` | **unbuilt** | 91 | 74 | 17 | 3 | S1E03, S1E05, S2E07 |
| L_Virata | `/Game/Unbuilt/L_Virata` | **unbuilt** | 86 | 79 | 7 | 3 | S4E15, S5E16, S7E23 |
| L_ForestRuins | `/Game/ForestRuins/L_ForestRuins` | built | 82 | 67 | 15 | 6 | S1E01, S1E05, S4E11, S4E12, S4E13, S4E14 |
| L_Hermitage | `/Game/Unbuilt/L_Hermitage` | **unbuilt** | 77 | 71 | 6 | 6 | S1E01, S1E03, S1E05, S4E14, S6E20, S7E24 |
| L_Nishadha | `/Game/Unbuilt/L_Nishadha` | **unbuilt** | 63 | 51 | 12 | 1 | S4E12 |
| L_Varanavata | `/Game/Unbuilt/L_Varanavata` | **unbuilt** | 52 | 41 | 11 | 2 | S2E06, S2E07 |
| L_Indraprastha | `/Game/Cities/Indraprastha/L_Indraprastha` | built | 50 | 40 | 10 | 2 | S2E08, S3E09 |
| L_Khandava | `/Game/Unbuilt/L_Khandava` | **unbuilt** | 42 | 30 | 12 | 3 | S2E08, S3E09, S4E12 |
| L_Arena | `/Game/Unbuilt/L_Arena` | **unbuilt** | 30 | 26 | 4 | 1 | S1E05 |
| L_MayaSabha | `/Game/Unbuilt/L_MayaSabha` | **unbuilt** | 28 | 25 | 3 | 2 | S3E09, S3E10 |
| L_HillKingdoms | `/Game/Unbuilt/L_HillKingdoms` | **unbuilt** | 21 | 15 | 6 | 3 | S1E04, S2E08, S3E09 |
| L_Vishvarupa | `/Game/Unbuilt/L_Vishvarupa` | **unbuilt** | 21 | 18 | 3 | 4 | S1E02, S1E03, S5E16, S5E17 |
| L_Mathura | `/Game/Unbuilt/L_Mathura` | **unbuilt** | 16 | 13 | 3 | 1 | S1E04 |
| (none) | (none) | no world field | 12 | 0 | 0 | 1 | S1E01 |
| L_Dwaraka | `/Game/Cities/Dwaraka/L_Dwaraka` | built | 11 | 8 | 3 | 2 | S2E08, S3E10 |
| L_Cosmic | `/Game/Unbuilt/L_Cosmic` | **unbuilt** | 6 | 3 | 3 | 1 | S4E11 |

14 unbuilt worlds carry 833 of 1816 shots. "built" only means the path is not under `/Game/Unbuilt/`; it is not checked against the Unreal project.

## Shot types by route

| Shot type | ai allowed | 3d | ai | Unrouted | Total | Share |
|---|---|---|---|---|---|---|
| `crowd` | yes | 2 | 66 |  | 68 | 3.7% |
| `establishing_wide` | yes | 5 | 110 |  | 115 | 6.3% |
| `sky` | yes | 9 | 57 |  | 66 | 3.6% |
| `water` | yes | 4 | 33 |  | 37 | 2.0% |
| `action` | no | 139 | 0 |  | 139 | 7.7% |
| `hero_closeup` | no | 315 | 0 |  | 315 | 17.3% |
| `insert` | no | 77 | 0 |  | 77 | 4.2% |
| `medium` | no | 378 | 0 |  | 378 | 20.8% |
| `over_shoulder` | no | 66 | 0 |  | 66 | 3.6% |
| `sacred` | no | 143 | 0 |  | 143 | 7.9% |
| `two_shot` | no | 280 | 0 |  | 280 | 15.4% |
| `wide` | no | 23 | 0 |  | 23 | 1.3% |
| `wide_action` | no | 97 | 0 |  | 97 | 5.3% |
| (unset) | no | 0 | 0 | 12 | 12 | 0.7% |
| **Total** |  | 1538 | 266 | 12 | 1816 | 100.0% |

Decision A breaches (ai on a non-allowed type): none.

## Missing passports

| Tag | Shots on screen | Dlg lines | Episodes | Possible alias |
|---|---|---|---|---|
| `@arjuna_boy` | 1 | 0 | S5E18 |  |
| `@kala` | 0 | 1 | S6E21 |  |
| `@rishis` | 0 | 1 | S6E21 |  |
| `@sky_voices` | 0 | 1 | S6E19 |  |

## Untagged speaker labels

Dialogue `who` values that are not `@tags` (crowds, choruses, voices). They are counted in the dialogue word totals but not as speaking characters, and need no passport unless one is made a tag.

| Label | Lines | Episodes |
|---|---|---|
| Brahmanas (crowd VO) | 1 | S4E11 |
| VO (voice from the sky) | 3 | S1E04 |
| VO Brahmanas (crowd) | 1 | S2E07 |
| VO Vaisampayana (narrator) | 1 | S2E07 |
| VO elder Brahmana (crowd) | 1 | S2E07 |
| VO kings (crowd) | 3 | S2E07 |
| VO second Brahmana (crowd) | 1 | S2E07 |
| VO young Brahmachari (crowd) | 1 | S2E07 |
| VO_bhishma | 1 | S3E09 |
| Vayu, the Wind (VO from the sky) | 1 | S4E12 |
| ascetics | 1 | S1E01 |
| brahmana (extra) | 1 | S2E08 |
| citizens (VO) | 1 | S4E12 |
| crowd | 1 | S2E06 |
| dice-birds (VO) | 1 | S4E12 |
| gods (chorus) | 1 | S2E08 |
| hunter | 1 | S6E22 |
| rishis_chorus | 1 | S6E20 |
| swan (VO) | 2 | S4E12 |
| voice from the sky | 2 | S2E08 |
| voice_from_sky | 1 | S1E01 |
| voices (Rishis and Vasus) | 1 | S5E18 |
| voices (in the sky) | 1 | S5E18 |
| walla_kaurava | 2 | S6E20 |
| women (group VO) | 1 | S7E24 |

