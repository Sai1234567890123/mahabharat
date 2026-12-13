# Megaworlds: 20 large-scale Mahabharata worlds (Blender 5.3)

Twenty sets that the episode specs list under "Worlds needed" and that no earlier build covers. Each folder holds one
procedural `bpy` script that builds the whole world (kilometre-scale terrain, a small shared kit, thousands of linked
duplicates), a research note with sources, a short README, `world_index.json` and two preview renders.
All research is merged in [RESEARCH_SHEET.md](RESEARCH_SHEET.md).

Rules followed: metres, Z up, Y north, kit fronts -Y; material slots from `../ASSEMBLY_METHOD.md`; `../cities/worldlib.py`
imported read-only; no external assets; no people, figures or bodies; stone temples and shrines left out where
`studio/episodes/CANON_WARNINGS.md` flags them.

| World | Folder | Episodes | Instances | Terrain |
|---|---|---|---|---|
| L_Ganga riverbank (+ Yamuna dressing) | `ganga/` | S1E02-05, S4E13, S7E23-24 | 6,016 | 4 km |
| L_Himalaya: Indrakila and Shatashringa | `himalaya_indrakila/` | S1E04, S4E11 | 8,447 | 4 km + 40 km ranges |
| L_Himalaya: Gandhamadana and Badari | `gandhamadana_badari/` | S4E13 | 9,825 | 4 km |
| L_Arena: the tournament ground | `arena/` | S1E05 | 5,120 | 3.2 km |
| L_Varanavata: the house of lac (`--state burnt`) | `varanavata/` | S2E06 | 6,712 | 3.2 km |
| Hidimba's sal forest and Ekachakra | `ekachakra_hidimba/` | S2E06-07 | 80,786 | 4 km |
| L_Khandava (`--state living/ash`) | `khandava/` | S2E08, S3E09 | 25,045 | 4 km + 14 km haze |
| L_MayaSabha: the hall of illusions | `maya_sabha/` | S3E09-10 | 17,396 | 7 km |
| L_Nishadha: Nala's kingdom | `nishadha/` | S4E12 | 7,028 | 3.2 km |
| L_Virata: the Matsya capital | `virata/` | S4E15 | 10,869 | 6 km |
| Upaplavya and Vrikasthala | `upaplavya/` | S5E16, S7E23 | 9,582 | 3.2 km |
| L_Cosmic: Amaravati and the road of star-worlds | `amaravati/` | S4E11 | 8,306 | 3.4 km city, 60 km cloud sea |
| CMP: the Kurukshetra war camps | `war_camps/` | S5E18, S6E19, S6E21, S7E23 | 23,460 | 7 km |
| DVL: Dvaipayana lake and Samantapanchaka | `dvaipayana_lake/` | S6E22 | 7,698 | 6 km |
| The Chakravyuha array | `chakravyuha/` | S6E19-20 | 11,175 | 4.4 km |
| SAV: Savitri's forest and Yama's road | `savitri_forest/` | S4E14 | 34,739 | 4 km |
| KSH: Kashi and its swayamvara hall | `kashi/` | S1E03 | 10,397 | 5 km |
| KNV: Kanva's hermitage on the Malini | `kanva_hermitage/` | Adi Parva (Shakuntala) | 23,382 | 3.2 km |
| Raivataka hill and the Sudharma hall | `raivataka/` | S2E08 | 6,250 | 4 km |
| Naimisha forest: the twelve-year sacrifice | `naimisharanya/` | Frame story | 7,613 | 4 km |

## Rebuild

`python build_<slug>.py -- <out_dir> [--no-render] [--samples N]` with Blender 5.3 `bpy` (pip `bpy==5.3.1`) or
`blender -b --factory-startup -P build_<slug>.py -- <out_dir> ...`. The `.blend` files are kept out of git, in the
project files folder `megaworlds/<slug>/<slug>.blend`.
