# Misty forest ruins: Fab asset log

Level: `/Game/Forest/L_ForestRuins` in the UE 5.9 copy `Documents\Unreal Projects\MahabharataWorld59` (main 5.8 project untouched).
Installed 2026-11-27 with the UE 5.9 Fab toolset (mid-quality tier) into `/Game/Fab/Megascans/`.
Scene: misty Mahabharat-era forest with old stone ruins and a small campfire.
Style target: Baahubali-style epic look, cool blue-teal mist against warm firelight.
Canon rules: no idols or deity carvings, no modern objects.

All picks are free on Fab (Personal and Professional tiers both $0) and sold by
Quixel Megascans under the **Fab Standard License**. Attribution is not required,
and commercial use in games and films is allowed. Checked on fab.com on 2026-11-27.

| Scene part | Fab listing | Listing id | Type | Licence | Status |
|---|---|---|---|---|---|
| Trees (banyan family) | Ficus Microcarpa Tree Trunk | cfb3ca34-f75a-4bbe-9a06-40d6b2b2c581 | 3D model | Fab Standard, free | installed |
| Trees (banyan family) | Ficus Microcarpa Tree Trunk (rooted) | bac1254c-4a1e-4327-86a3-adca864f41b4 | 3D model | Fab Standard, free | installed |
| Roots over ruins | Ancient Temple Jungle Roots | d30849f6-13cd-4e6f-9664-d7db13b5555f | 3D model | Fab Standard, free | installed |
| Mossy rocks | Mossy Rock Formation | 3acf7891-dfe0-45da-b210-813fdc3d1f77 | 3D model | Fab Standard, free | installed |
| Mossy rocks | Mossy Rock | c0f1969a-308f-425c-9f2b-d81e59b8178e | 3D model | Fab Standard, free | installed |
| Ground | Jungle Floor | 184f8aa4-82c4-4c41-8258-d6ef3925e6bf | Surface material | Fab Standard, free | installed |
| Ground | Mossy Forest Floor | 31b154e8-dea5-49c8-9b29-6362fe1a4a8d | Surface material | Fab Standard, free | installed |
| Ground | Dead Leaves | f10107b7-754b-4602-afcf-faaae3e174c8 | Decal | Fab Standard, free | installed |
| Ruined walls | Mossy Stone Wall | 2c7de1fc-7fe6-4598-90b4-eddf38c0507f | 3D model | Fab Standard, free | installed |
| Ruined walls | Ancient Temple Stones | 1a117f26-677e-4ad9-ab4b-f2177b6cda9c | 3D model | Fab Standard, free | installed |
| Campfire | Campfire (stone ring, burnt logs) | 7e84e0a2-e57a-4421-a127-ed747846480c | 3D model | Fab Standard, free | installed |
| Undergrowth | Fern | bc67dbc4-912f-46ca-ab17-197211fa5d3f | 3D plant | Fab Standard, free | installed |
| Fog | none needed: Exponential Height Fog + volumetric fog (engine) | n/a | engine | Unreal EULA | n/a |
| Fire flames | Free Torch Fire (CodePhase Games), NS_TorchFire_Wild | 7437ae0c-d67c-4f0a-af81-d03774cfdb82 | Niagara VFX (UE format) | Fab Standard, free (Personal + Professional) | installed to /Game/TorchFire |

| Canopy trees | Mobile Trees Pack 44 (Tree Master) | ab02fda7-47fe-45bc-8d82-ea9c0570f324 | 10 trees (UE format) | **CC-BY 4.0: credit "Mobile Trees Pack 44 by Tree Master (Fab)"** | installed to /Game/Mobile_Trees_44 |
| Ruined gateway | Modular Gate Pillars (Quixel Megascans) | 2b0373c1-2e41-4c6b-98ed-dff4e9329c78 | 3D model | Fab Standard, free | installed |
| Pillar stubs | Stone Pillar (Quixel Megascans) | ef9d1118-5f33-4475-87d4-1e663d985b92 | 3D model | Fab Standard, free | installed |

## Rejected

- Ancient Temple Lintel (8d54fd6b): has a carved deity face, which breaks the no-idols rule.
- 100+ Ancient South Indian Temple Ruins pack (a3910c1c): AI voxel style, doesn't fit the look.
- Urban/Industrial brick ruins and "Urban Camping Gear Campfire": modern.
- Nordic spruce trunks: wrong biome for an Indian forest.
- Quixel European Black Alder (9de7ce19, free Fab Standard): too heavy, Unreal ran out of memory building it on this 8 GB PC. Removed.
- Roman columns and medieval church arches: wrong culture for a Mahabharat scene.
- Dead Leaves decal: installed, but switched off because it rendered as dark squares.

## Not used

- Poly Haven tree_small_02 (CC0), imported by another session under /Game/ForestRuins/PolyHaven: its leaves didn't import, so it's switched off in the build script.
