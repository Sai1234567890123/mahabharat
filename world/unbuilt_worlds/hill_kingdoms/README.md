# Hill kingdoms (Trigarta and the Himalayan foothill realms) - world blockout

A foothill river valley with a gorge: terraced fields with stone risers (green and barley-gold bands)
on the west slope, a village of stacked stone-and-timber houses (kath-kuni style: alternating dry-stone
and timber courses, timber upper storey with carved balcony on brackets, slate roofs, gable or hipped)
along a stepped contour lane strung with plain-colour festival bunting, a tiered wooden temple with three
slate roofs and a brass finial at the head of the lane, a hill fort (curtain wall with timber bands,
corner towers with slate pyramid roofs, gate tower, central keep) on the east ridge spur, deodar forests,
a rope suspension bridge over the gorge, forested mid ridges and a painted snow range. Our own
procedural design (Blender 5.3 `bpy`), no external assets, no figures.

## Rebuild

```
cd world/unbuilt_worlds/hill_kingdoms
python3 build_hill_kingdoms.py . --samples 28                  # all three shots, 1280x720 (~4-9 min each)
python3 build_hill_kingdoms.py . --samples 28 --shots lane     # one shot; other shots' records are kept
python3 build_hill_kingdoms.py /tmp/hill_test --samples 10 --pct 50 # quick look
python3 build_hill_kingdoms.py . --no-render                   # layout.json + world_index.json only
```

Writes `layout.json`, `world_index.json` and `renders/*.jpg`; every kit piece is a `kit_*` function built
once as `SM_<Name>`, placements are linked duplicates. Helpers in `uwkit.py` (see exile_camps README).

Shots:
- `valley` - valley wide: terraces and village on the sunlit west slope, gorge and river, fort on its
  spur, deodar slopes, snow range behind.
- `lane` - village lane: eye-level up the stepped lane between the house rows to the tiered temple.
- `gorge` (bonus) - from the west anchor of the rope bridge across the gorge, fort above.

## Kit pieces (linked duplicates)

21 unique meshes, 3093 placements, 564,168 unique tris, 1,965,920 placed tris.

| Piece | Tris | Placed | Size (m) | Notes |
|---|---:|---:|---|---|
| SM_Hill_Terrain | 497,046 | 1 | 1800 x 2350 x 619.79 | valley heightfield: terraces, lane shelf, fort plateau, gorge |
| SM_Hill_River | 320 | 1 | 67.98 x 2350 x 317.24 | river ribbon in the gorge |
| SM_Hill_FarRange | 42,000 | 1 | 15000 x 1800 x 3390.35 | painted snow range (far layer, shader snow line) |
| SM_Hill_MidRidges | 5,760 | 1 | 7000 x 900 x 721.55 | forested mid-distance ridges |
| SM_Hill_House_A | 912 | 38 | 9 x 9.17 x 11.36 | 2-storey, balcony, gable slate roof |
| SM_Hill_House_B | 1,060 | 30 | 11.1 x 10.3 x 14 | 3-storey, balcony, hipped roof |
| SM_Hill_House_C | 504 | 31 | 7.5 x 6.98 x 11.13 | small 2-storey, gable |
| SM_Hill_House_D | 604 | 22 | 10.1 x 8.6 x 13.89 | 3-storey, no balcony, hipped |
| SM_Hill_Temple | 1,520 | 1 | 15.2 x 15.4 x 21.4 | tiered wooden temple, 3 slate roofs, brass finial, flag mast |
| SM_Hill_Fort | 2,124 | 1 | 68.8 x 55.6 x 44.2 | hill fort: walls, 4 towers, gate tower, keep, barracks |
| SM_Hill_RopeBridge | 3,768 | 1 | 46.6 x 4 x 5.57 | 40 m rope suspension footbridge, stone cairn anchors |
| SM_Hill_Deodar_A | 2,504 | 163 | 18.32 x 15.87 x 25.7 | deodar 24 m |
| SM_Hill_Deodar_B | 2,504 | 154 | 25.04 x 21.69 x 34.1 | deodar 32 m |
| SM_Hill_Deodar_C | 2,504 | 163 | 11.99 x 10.39 x 18.35 | deodar 17 m |
| SM_Hill_PineFar | 40 | 2210 | 7.02 x 6.84 x 16.5 | cheap far conifer |
| SM_Hill_LanePaving | 156 | 29 | 5.33 x 8 x 0.36 | stepped stone paving set |
| SM_Hill_Spout | 64 | 1 | 2.4 x 1.8 x 2 | stone water spout and trough |
| SM_Hill_Haystack | 156 | 23 | 2.3 x 2.24 x 3.6 | haystack on a pole |
| SM_Hill_Rock | 80 | 210 | 2.29 x 2.2 x 1.28 | rock / gorge crag |
| SM_Hill_Woodstack | 360 | 3 | 1.8 x 1.39 x 0.85 | log stack |
| SM_Hill_Bunting | 182 | 9 | 9.01 x 0.02 x 1.33 | bunting across the lane (plain cloth pennants) |

## Renders

| Shot | File | Samples | Res | Render s |
|---|---|---:|---|---:|
| gorge | renders/Hill_gorge_bridge.jpg | 28 | 1280x720 | 268.9 |
| valley | renders/Hill_valley_wide.jpg | 28 | 1280x720 | 211.7 |
| lane | renders/Hill_village_lane.jpg | 28 | 1280x720 | 333.2 |

## Notes and known limits

- Terrain is one non-uniform heightfield (1.6-1.8 m cells over terraces, village, gorge and fort;
  10-12 m on the outer slopes) so terrace steps and the lane shelf resolve; ~500k tris.
  Terrace risers are stone by face slope, so they read slightly dashed up close.
- The snow range is a far layer: one ridged heightfield with a shader snow line (height + slope + noise)
  and its own pre-hazed rock colour (`MAT_Ash`), so it reads like a painted backdrop. Peaks are stylised.
- Sky lighting is split (`uwkit.split_world_light`): the painted sky is seen at full strength by the
  camera but lights the scene at 30-45 %, so the warm sun key and the cool #3E5A86 fill model the forms.
- Blockout fidelity: no UVs/textures, houses and temple are box/lathe kit pieces, deodars are lathe tiers.
- The rope bridge sits at y = -34 where both gorge rims are level.
