# Asset inventory: cloud bucket and Unreal project

Snapshot of 4 Dec 2026. Two places hold assets: the cloud bucket keeps everything downloaded (raw files plus cooked .uasset), and the Unreal project holds what is loaded for scene work. Pull from the bucket into the project only what a scene needs.

## 1. Cloud bucket `gs://mahabharat-ue-render-07zg/asset-catalogue/` (Nearline)

| Folder | Files | Size | What it holds |
|---|---:|---:|---|
| `ambientcg/` | 235 | 20.74 GB | CC0 PBR materials, 4K JPG zips |
| `digests/` | 18 | 0.00 GB | Per-parva research digests |
| `freesound/` | 1,639 | 2.64 GB | CC0/CC-BY sound previews (HQ MP3), by search term |
| `gasp/` | 1 | 0.47 GB | Epic Game Animation Sample, retargeted to UE5 Mannequin (zip) |
| `megascans/` | 1 | 0.00 GB | sizes.csv |
| `megascans/scan/` | 904 | 15.43 GB | Megascans 3D scans: raw 4K zip + cooked UE 5.8 .uasset |
| `megascans/surface/` | 1,868 | 43.76 GB | Megascans surfaces: raw 4K zip + cooked UE 5.8 .uasset |
| `mixamo/clip/` | 19 | 0.04 GB | Mixamo single clips (FBX, with skin) |
| `mixamo/pack/` | 13 | 0.05 GB | Mixamo motion packs (zip of FBX) |
| `pages/` | 4,678 | 1.08 GB | Saved research web pages for the 18 parvas |
| `picks/` | 17 | 0.00 GB | Pick lists and credits CSVs |
| `polyhaven/hdri/` | 130 | 3.16 GB | CC0 HDRI skies, 4K .hdr |
| `polyhaven/scan/` | 282 | 3.38 GB | CC0 models, glTF 4K |
| `quaternius/` | 63 | 0.13 GB | CC0 Ultimate Animated Animals (FBX + glTF) |
| `sketchfab/scan/` | 67 | 2.80 GB | CC0/CC-BY heritage scans (glTF zip) |
| `smithsonian/` | 4 | 0.03 GB | CC0 museum scans (GLB) |
| **Total** | **9,939** | **93.73 GB** | |

Lists of every item, with ids, licences and bucket paths, are the `*_picks.csv` files next to this one; Megascans progress is in `megascans_state/sizes.csv` on the PC and `megascans/sizes.csv` in the bucket. To fetch one item: `gcloud storage cp -r <gcs_path> <local folder>`.

## 2. Unreal project `MahabharataWorld59/Content` (UE 5.9)

| Folder | .uasset/.umap | Size |
|---|---:|---:|
| `AbsorbtionFX` | 71 | 0.17 GB |
| `Asian_Village` | 505 | 1.07 GB |
| `Basic_VFX` | 40 | 0.03 GB |
| `Cast` | 139 | 0.82 GB |
| `Characters/GameAnimationSample` | 1,879 | 2.57 GB |
| `Characters/Mannequins` | 128 | 0.13 GB |
| `Cities` | 72 | 0.01 GB |
| `CozyNature` | 82 | 0.04 GB |
| `Demo_StyleBible` | 2 | 0.01 GB |
| `Fab/Kadamba_Style_Sculptures` | 5 | 0.01 GB |
| `Fab/Lord_Shiva` | 2 | 0.04 GB |
| `Fab/Lotus_Golden_Urli` | 7 | 0.02 GB |
| `Fab/Lotus_Swamp` | 51 | 0.09 GB |
| `Fab/MaterialFunctions` | 28 | 0.00 GB |
| `Fab/MaterialParameterCollection` | 1 | 0.00 GB |
| `Fab/Materials` | 28 | 0.00 GB |
| `Fab/Medieval_Carts_low_poly` | 17 | 0.23 GB |
| `Fab/Megascans/3D` | 99 | 0.79 GB |
| `Fab/Megascans/Decals` | 4 | 0.02 GB |
| `Fab/Megascans/Plants` | 20 | 0.02 GB |
| `Fab/Megascans/Surfaces` | 186 | 3.80 GB |
| `Fab/Mughal_Modular_Entry` | 13 | 0.02 GB |
| `Fab/South_Indian_Temple_Ruins` | 294 | 0.61 GB |
| `Fab/Stylized_Chariot_Workshop` | 5 | 0.08 GB |
| `Fab/Textures` | 11 | 0.01 GB |
| `Fab/The_Senses_Bhagavad_Gita` | 453 | 0.19 GB |
| `Fab/Wooden_Bow_and_Arrow` | 12 | 0.00 GB |
| `Fantastic_Village_Pack` | 645 | 1.29 GB |
| `Forest` | 4 | 0.00 GB |
| `ForestRuins` | 99 | 0.29 GB |
| `Free_Magic` | 192 | 0.54 GB |
| `Free_Mega_Tree` | 4 | 0.00 GB |
| `Free_Spells` | 198 | 0.49 GB |
| `Hastinapur` | 170 | 1.10 GB |
| `Kurukshetra` | 73 | 0.05 GB |
| `M5VFXVOL2` | 433 | 0.60 GB |
| `MSPresets` | 58 | 0.01 GB |
| `MasterUniverse` | 1 | 0.00 GB |
| `Mobile_Trees_44` | 18 | 0.02 GB |
| `STYLIZEDFantasyArmory` | 267 | 0.04 GB |
| `Showcase` | 3 | 0.00 GB |
| `StyleHex_Studio` | 131 | 0.09 GB |
| `Stylized_NatureLite_JC` | 23 | 0.01 GB |
| `TorchFire` | 18 | 0.03 GB |
| `Vefects` | 66 | 0.08 GB |
| `_SplineVFX` | 113 | 0.08 GB |
| `__ExternalActors__` | 328 | 0.00 GB |
| `__ExternalObjects__` | 16 | 0.00 GB |
| **Total** | **7,014** | **15.50 GB** |

### Megascans already in the project (`Content/Fab/Megascans`)

- **3D** (17):  Ancient Temple Jungle Roots, Ancient Temple Stones, Campfire, Desert Western Cliff Layered XL 14, Ficus Microcarpa Tree Trunk A, Ficus Microcarpa Tree Trunk B, Granite Cliff, Granite Mortar, Granite Pestle, Granite Rocks, Limestone Rubble, Modular Gate Pillars, Mossy Rock Formation plFhY, Mossy Rock, Mossy Stone Wall, Sharp Cliff, Stone Pillar selvF
- **Surfaces** (38):  Bright Desert Sand, Cracked Marble, Cracked Rock Surface, Cracked Sandstone Mud, Desert Pakistani Ground Mud Dry 01, Desert Pakistani Ground Mud Dry 02, Desert Pakistani Ground Mud Dry 03, Desert Pakistani Ground Mud Dry 04, Desert Pakistani Ground Mud Dry 05, Dried Grass, Dry Cracked Ground, Dry Mud Ground, Dry Mud Ground, Dry Riverbed, Dry Rocky Ground, Dry Soil Ground, Fallen Leaves, Forest Floor, Forest Moss, Grass Dried, Grass Dried omgqV0, Grass Dried, Gravel Ground, Ground Gravel, Jungle Floor, Mossy Forest Floor, Mossy Riverbed, Mossy Wild Grass, Rocky Forest Floor, Rocky Riverbed, Sand, Shrubland Australian Ground Gravel Dry 06, Shrubland Australian Ground Gravel Dry 08, Soil Cracked, Soil Cracked, Soil Cracked okosO0, Soil Cracked, Tundra Riverbed
- **Plants** (2):  BP GlobalFoliageActor.uasset, Fern rmAsg
- **Decals** (1):  Dead Leaves

Everything else from the Megascans batches is in the bucket only (`megascans/scan/` and `megascans/surface/`, each with a cooked `uasset/` folder that can be copied into `Content/` directly).
