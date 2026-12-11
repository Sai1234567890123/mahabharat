# Mathura: Kamsa's Yadava capital on the Yamuna (blockout)

A modular world blockout of Mathura on the north bank of the Yamuna: a red-buff sandstone city behind a
riverside rampart with round bastions and the great river gate (twin towers, arched passage, chaitya-vaulted
gallery), stepped ghats with burj buttresses and chhatris, Kamsa's palace-fortress on a height to the north-west
(citadel wall, three terraced plinths, columned hall, terracotta chaitya vaults, black-enamel bands, twin watch
towers), the malla-ranga wrestling arena (sunken earth ring with parapet, twelve tiers in four arcs, outer arcaded
wall with niches, three toranas, a marigold rope on posts round the pit, lamp pillars, racks of maces and clubs, Kamsa's royal mancha with a gold dome, musicians' stage, cloth awnings, flag masts with
marigold garlands), nagara temples, town houses in ten variants, banyan / kadamba / broadleaf / tal-palm trees,
reeds, river boats, cows and two faceless wrestler mannequins for scale.

## Renders

Cycles CPU (2 threads), 1280x720, OpenImageDenoise, painted post pass (sky plate, bloom, warm/cool split tone, vignette).

| Render | Samples | Shot |
|---|---|---|
| `renders/Mathura_arena.jpg` | 24 | Inside the malla-ranga from the east stands: sunken ring with marigold rope, lamp pillars and mace racks, tiers, royal mancha (right), palace on the height beyond. |
| `renders/Mathura_dawn.jpg` | 24 | Wide from a carved kiosk on the south bank across the Yamuna at dawn: low gold sun from the east, ghats, river gate, ramparts, the palace-fortress on its height, boats on still water. |
| `renders/Mathura_gate.jpg` | 24 | Bonus: the great river gate from the top of the ghats at dawn (torana, gold-studded doors, forecourt lamp columns, kadambas). |

## Kit pieces

42 kit pieces (one shared mesh each, built by a function in `build_mathura.py`), placed as 1459 linked duplicates. Unique triangles 153,950; scene triangles 1,741,320.

| Piece (mesh SM_<piece>) | Tris | Size m (x, y, z) | Instances | Notes |
|---|---|---|---|---|
| house_8 | 1,654 | 15.72 x 12.77 x 18.37 | 78 | town house variant |
| house_6 | 1,388 | 15.46 x 9.61 x 11.25 | 74 | town house variant |
| tree_0 | 1,500 | 12.46 x 12.04 x 11.81 | 67 | broadleaf (neem/ashoka stand-in) |
| house_0 | 1,388 | 15.73 x 10.36 x 11.55 | 72 | town house variant |
| house_2 | 1,542 | 13.68 x 9.33 x 17.2 | 64 | town house variant |
| house_5 | 1,542 | 14.14 x 12.84 x 18.4 | 60 | town house variant |
| reeds | 720 | 8.65 x 4.76 x 2.25 | 126 | river reeds clump |
| tree_1 | 1,500 | 12.34 x 13.49 x 12.36 | 58 | broadleaf (neem/ashoka stand-in) |
| kadamba_0 | 1,300 | 7.49 x 7.69 x 9.96 | 65 | kadamba with orange ball flowers |
| kadamba_1 | 1,300 | 10.95 x 11.24 x 14.21 | 65 | kadamba with orange ball flowers |
| tree_2 | 1,500 | 13.24 x 13.65 x 11.23 | 53 | broadleaf (neem/ashoka stand-in) |
| house_9 | 1,276 | 12.7 x 12.41 x 12.37 | 57 | town house variant |
| house_3 | 1,388 | 14.14 x 12.05 x 12.23 | 50 | town house variant |
| house_7 | 948 | 14.35 x 10.96 x 15.2 | 70 | town house variant |
| house_4 | 836 | 12.49 x 10.42 x 15.08 | 71 | town house variant |
| kadamba_2 | 1,300 | 10.25 x 9.41 x 12.58 | 45 | kadamba with orange ball flowers |
| house_1 | 836 | 13.57 x 11.72 x 15.37 | 64 | town house variant |
| land | 45,000 | 3200.0 x 3200.0 x 89.88 | 1 | 3.2 km river plain, palace height and far hills |
| malla_ranga | 41,746 | 72.4 x 71.26 x 22.26 | 1 | wrestling arena: sunken pit, tiered stands, royal mancha, toranas, flags, garlands |
| bastion | 1,084 | 16.8 x 16.8 x 26.48 | 38 | round bastion with a chhatri |
| banyan_a | 2,484 | 26.36 x 27.19 x 20.76 | 15 | banyan with aerial roots |
| palm_0 | 404 | 6.68 x 6.74 x 14.52 | 48 | tal palm |
| palm_1 | 404 | 6.68 x 6.74 x 12.13 | 47 | tal palm |
| temple_small | 2,078 | 10.8 x 12.6 x 25.84 | 9 | nagara shrine, small |
| kamsa_palace | 15,902 | 133.44 x 117.44 x 59.4 | 1 | citadel walls, terraced plinths, columned hall, chaitya vaults, twin towers |
| ghat_seg | 744 | 47.5 x 38.36 x 10.05 | 19 | 40 m stepped riverfront with burj buttresses |
| rampart_seg | 180 | 40.4 x 7.5 x 19.6 | 70 | 40 m sandstone curtain wall with merlons |
| great_gate | 6,836 | 41.4 x 21.93 x 38.53 | 1 | the great river gate |
| fg_pavilion | 6,360 | 9.32 x 10.9 x 19.75 | 1 | south-bank camera kiosk: carved pillars, marigold swags, lamp |
| temple_big | 2,078 | 16.8 x 18.85 x 33.84 | 3 | nagara shrine, large |
| ghat_chhatri | 700 | 5.07 x 5.07 x 7.92 | 8 | open pavilion for ghat buttresses |
| boat_1 | 418 | 12.12 x 3.4 x 6.0 | 13 | river boat variant |
| boat_0 | 394 | 9.12 x 1.53 x 2.22 | 13 | river boat variant |
| boat_2 | 294 | 7.12 x 1.19 x 1.27 | 11 | river boat variant |
| banyan_b | 2,484 | 40.51 x 32.55 x 27.09 | 1 | great banyan |
| cow | 232 | 2.53 x 0.84 x 1.77 | 10 | faceless cow silhouette for scale |
| gate_forecourt | 1,320 | 30.0 x 22.0 x 16.7 | 1 | marble forecourt with lamp columns before the river gate |
| ghat_plain | 336 | 40.0 x 32.28 x 8.05 | 3 | 40 m stepped riverfront without buttresses |
| mannequin | 348 | 0.99 x 0.62 x 1.82 | 2 | faceless scale figure (wrestler stand-in) |
| rampart_short | 108 | 20.4 x 7.5 x 19.6 | 2 | 20 m curtain wall closing the rampart to the gate towers |
| mooring | 96 | 6.0 x 2.24 x 2.4 | 1 | mooring posts and plank jetty |
| yamuna | 2 | 9000.0 x 9000.0 x 0.0 | 1 | Yamuna water plane |

## Files

- `build_mathura.py`: the headless build (kit functions, layout, cameras, lights, renders).
- `layout.json`: every placement `{piece, x, y, z, yaw, s}` (metres, Z up, yaw in degrees about Z).
- `world_index.json`: pieces (tris, size, materials, instance count, notes), scene stats, cameras and render list.
- `renders/`: beauty JPGs.
- `mlib.py`: shared helpers for both worlds (materials, sky/sun, linked-duplicate world builder, painted post pass); it imports `world/cities/worldlib.py` read-only.

## Rebuild

```
cd world/unbuilt_worlds/mathura
python3 build_mathura.py . --samples 24            # all shots, 1280x720
python3 build_mathura.py /tmp/mathura --pct 50 --samples 16   # quick check
python3 build_mathura.py . --only dawn   # one shot (other render rows are kept in world_index.json)
python3 build_mathura.py . --no-render --blend   # layout only, saves /home/user/work/mathura_panchala/Mathura.blend
```

Also runs as `blender -b --factory-startup -P build_mathura.py -- <out_dir> [options]`. Samples are capped at 48.

## Conventions and limits

- Metres, Z up, pieces modelled with their base at Z=0 and front toward -Y; meshes `SM_<piece>`, materials `MAT_*` (shared slots with world/cities).
- Blockout fidelity: carving is suggested by mouldings, voids and trim bands, not sculpted; trees are low-poly blobs; water is a plane.
- No people beyond faceless mannequins; no text; all designs procedural and original.
- The pieces are not exported as GLB/FBX here; `layout.json` + the kit functions are enough to rebuild or port the level.
