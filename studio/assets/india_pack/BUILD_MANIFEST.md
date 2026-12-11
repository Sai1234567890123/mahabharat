# India pack: build manifest (Task 2, 11 Dec 2026)

What this branch builds, and why. The gaps come from `docs/STATUS.md` (5 Dec snapshot),
`studio/refs/asset-catalogue/master_register/` (36 "planned asset (we build)" rows, 767 pieces)
and `studio/bible.md` (look and palette). Free libraries already cover ground, rock, plants, sky,
sound and generic furniture (about 1,200 Megascans, 143 Sketchfab, 235 ambientCG, 177 Poly Haven),
so everything here is period Indian or Mahabharata-specific and has no free source.

## Gaps named in docs/STATUS.md

| Gap | Built here |
|---|---|
| No usable palanquin on Sketchfab | `props/` palki (royal and bridal variants) |
| Brass kalash and matka pots are thin | `vessels_ritual/` kalash, matka, lota, ghada, thali sets in brass, copper and terracotta |
| Water FX for Dwaraka sinking is missing | `studio/fx/dwaraka_water/` |
| Worlds not built: Hastinapur (full city), Mathura, Panchala, hill kingdoms, exile camps, Vishvarupa | `world/unbuilt_worlds/<world>/` blockouts with beauty renders |

## Master-register "we build" rows served (by priority)

Priority 1 is needed by S1 to S3 episodes or named in STATUS; 2 is mid-series; 3 later.

| P | Register row (qty planned) | Kit |
|---|---|---|
| 1 | Hastinapura palace (white marble) kit (40) | architecture: pillars, plinths, torana, throne dais, jali screens, steps, chhatri |
| 1 | Weapons: bows, arrows, quivers, maces, swords, shields, spears, discus (60) | props |
| 1 | Drupada's swayamvara hall, revolving fish target, bow (25) | architecture (pavilion) + props (fish target) |
| 1 | Conches, 6 named (6) | props |
| 1 | Maces, Bhima's and Duryodhana's (2) | props |
| 1 | Vishvarupa effect elements (10) | world: vishvarupa chamber |
| 1 | Dwaraka city kit, sinking (30, FX part) | dwaraka water FX |
| 2 | Dice hall: dice, board, cushions, courtiers' seats (20) | vessels_ritual (dice set, board) + architecture (seats) |
| 2 | Dhritarashtra's court and assembly (30) | world: hastinapur sabha |
| 2 | Tournament arena, stands, targets, wooden bird (20) | props (targets, bird) |
| 2 | Army standards, umbrellas (40, prop part) | props (chhatra umbrellas, dhvaja standards) |
| 2 | Uttara's chariot (8) | props (ratha variants) |
| 3 | Yudhishthira's coronation (20, prop part) | vessels_ritual (abhisheka kalash, throne items) |
| 3 | Sacrificial horse route (30, altar part) | vessels_ritual (havan kund, yajna items) |

## Kit list (targets; PROGRESS_SHEET.md records what was actually built)

**Architecture (`architecture/`)**: Kuru sandstone pillars (several capital and shaft styles), marble pillars,
torana gateways, palace sabha throne dais, Panchala swayamvara pavilion, stone ghat steps, gurukul / ashram
thatched hut, carved wooden jali screens, plinths and stairs, chhatri kiosk, wall and parapet modules, courtiers'
seats.

**Props and vehicles (`props/`)**: war ratha (separate wheels, yoke and banner on an armature so wheels can spin),
royal palki, shankha conches (six named), Gandiva and Vijaya bows, quivers and arrows, gadas, Sudarshana chakra,
trishul, swords (khadga), shields, spears, umbrellas and standards, swayamvara fish target.

**Vessels and ritual (`vessels_ritual/`)**: brass kalash (plain, coconut-and-mango-leaf), matka clay and copper
pots, lota, thali with diyas, havan kund with sruk/sruva spoons, brass oil deepam stands, palm-leaf manuscripts and
stylus, dice and board, cushions.

**Worlds (`world/unbuilt_worlds/`)**: Hastinapur city and sabha, Mathura, Panchala, hill kingdoms, exile camps,
Vishvarupa cosmic chamber. Each is a modular `bpy` assembly script plus a beauty test render.

**FX (`studio/fx/dwaraka_water/`)**: ocean surge and flooding over Dwaraka with a foam shader, with a preview
contact sheet.

## Rules this work keeps

- Blender 5.3 (`pip install bpy==5.3.1 pillow` or `blender -b --factory-startup -P`), CPU only, $0 cloud spend.
- No `.blend` files and nothing over 50 MB committed (each folder has a `.gitignore`).
- Only these folders are touched: `studio/assets/india_pack/`, `studio/fx/dwaraka_water/`, `world/unbuilt_worlds/`.
- Metres, Z up, base on Z=0, front toward -Y, `SM_` mesh names, `M_` material names (repo conventions).
