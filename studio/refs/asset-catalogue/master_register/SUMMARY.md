# Master asset register: summary

Built by `tools/asset_register/build_register.py`. **4,892 rows, 11,393 assets** (a pack row counts its files; a planned row counts its planned pieces).

Unreal pack rows count `.uasset` files (meshes, textures, materials and blueprints together), so they read higher than the number of distinct objects in each pack. Every other row is one asset.

## By kind

| | Rows | Assets |
|---|---:|---:|
| Unreal content pack [qty = .uasset files] | 22 | 2,602 |
| animation set (Unreal) [qty = .uasset files] | 2 | 2,007 |
| SFX sound | 1,639 | 1,639 |
| 3D scan | 1,559 | 1,559 |
| VFX pack (Unreal) [qty = .uasset files] | 8 | 1,131 |
| planned asset (we build) | 36 | 767 |
| material | 450 | 450 |
| animation clip | 434 | 434 |
| plant | 416 | 416 |
| HDRI sky | 130 | 130 |
| decal | 120 | 120 |
| 3D animated animal pack | 1 | 63 |
| 3D model (built) | 41 | 41 |
| character | 20 | 20 |
| 2D FX (code) | 9 | 9 |
| world set (built) | 5 | 5 |

## By source

| | Rows | Assets |
|---|---:|---:|
| Unreal project (MahabharataWorld59) | 32 | 5,740 |
| Megascans (Fab) | 2,116 | 2,116 |
| Freesound | 1,639 | 1,639 |
| Our build (planned) | 36 | 767 |
| Mixamo | 434 | 434 |
| ambientCG | 235 | 235 |
| Poly Haven | 177 | 177 |
| Sketchfab | 143 | 143 |
| Quaternius | 1 | 63 |
| Our build (Blender script) | 25 | 25 |
| Our cast | 20 | 20 |
| Our build (TRELLIS.2 / Blender) | 16 | 16 |
| Our FX library (studio/fx/fxlib.py) | 9 | 9 |
| Smithsonian 3D | 4 | 4 |
| Our build (world/cities) | 3 | 3 |
| Our build (world/hermitage) | 1 | 1 |
| Our build (world/forest) | 1 | 1 |

## By status

| | Rows | Assets |
|---|---:|---:|
| in Unreal project | 32 | 5,740 |
| in bucket | 2,633 | 2,695 |
| picked; installing in batches (bucket) | 2,116 | 2,116 |
| planned | 36 | 767 |
| built; in Unreal L_Kurukshetra | 25 | 25 |
| built; in Unreal /Game/Hastinapur | 16 | 16 |
| design / sheet | 15 | 15 |
| built | 9 | 9 |
| rigged | 5 | 5 |
| built v2; in Unreal /Game/Cities | 3 | 3 |
| built in Blender | 1 | 1 |
| built (UE 5.9 copy) | 1 | 1 |

## By world (an asset can serve several)

| | Rows | Assets |
|---|---:|---:|
| ALL (Shared) | 1,774 | 7,695 |
| KRK (Kurukshetra) | 1,311 | 1,519 |
| GNG (Ganga bank) | 612 | 735 |
| KMY (Forests of exile) | 717 | 731 |
| HST (Hastinapur) | 209 | 389 |
| HIM (Himalaya) | 333 | 333 |
| DWK (Dwaraka) | 200 | 248 |
| VYC (Vyasa's hermitage) | 126 | 126 |
| CMP (War camps) | 87 | 118 |
| CSM (Cosmic) | 43 | 100 |
| MYS (Maya Sabha) | 4 | 76 |
| VRN (Vrindavan) | 58 | 62 |
| ARN (Arena) | 4 | 47 |
| IND (Indraprastha) | 7 | 36 |
| MTS (Matsya) | 30 | 30 |
