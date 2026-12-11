# Panchala: Kampilya and Draupadi's swayamvara arena (blockout)

A modular world blockout of Kampilya, Drupada's capital. The swayamvara grounds lie north-east of the city:
a 110 m sandstone court with a marble inlay grid, ringed on four sides by eight tiers of stands under saffron and
red silk canopies, a roofed royal gallery with white walls, golden lattices, chhatris and flags, corner towers with
gold domes, arched gateways (E, S, W) and Drupada's domed pavilion in the north gap, plus 27 visiting kings'
pavilions (pyramidal, domed and barrel canopies) along the court edge. At the centre stands the target machine:
a 26 m red-and-gold mast rising from a lotus pedestal in a stepped marble mirror pool, the revolving wheel
(horizontal chakra) at its top and the golden fish mark lifted above it on a spindle; the great bow lies on a
carved stand on a marble dais south of the pool; posts with marigold garlands and flags ring the pool. A high
white enclosure wall with a moat surrounds the grounds, the white mansions of the visiting kings stand around it,
and Kampilya itself is a walled square city (white ramparts, bastions, four gates, a grid of streets and blocks of
houses with garden courts, royal avenues with kadamba trees, temples) around Drupada's palace, on a plain with
the Ganga to the north and low hills beyond.

## Renders

Cycles CPU (2 threads), 1280x720, OpenImageDenoise, painted post pass (sky plate, bloom, warm/cool split tone, vignette).

| Render | Samples | Shot |
|---|---|---|
| `renders/Panchala_wide.jpg` | 32 | The swayamvara arena from above the south enclosure wall: court, pool and mast, galleries and canopies, Drupada's pavilion, the kings' mansions and the Ganga plain beyond. |
| `renders/Panchala_under_fish.jpg` | 24 | Low angle from beside the bow stand looking up the mast to the wheel and fish (the archer's view), galleries ringing the bottom of frame. |
| `renders/Panchala_city.jpg` | 24 | Establishing shot of walled Kampilya from the south-west: ramparts and gates, packed blocks, the palace, the kings' quarter and the Ganga plain fading into haze. |

## Kit pieces

48 kit pieces (one shared mesh each, built by a function in `build_panchala.py`), placed as 1619 linked duplicates. Unique triangles 208,006; scene triangles 2,294,498.

| Piece (mesh SM_<piece>) | Tris | Size m (x, y, z) | Instances | Notes |
|---|---|---|---|---|
| house_2 | 1,654 | 15.57 x 10.38 x 17.56 | 98 | town house variant (shared Mathura generator) |
| banyan | 2,484 | 33.39 x 30.3 x 23.18 | 65 | banyan |
| kadamba_1 | 1,300 | 10.7 x 9.46 x 13.18 | 111 | kadamba |
| house_3 | 1,276 | 12.74 x 11.53 x 12.02 | 113 | town house variant (shared Mathura generator) |
| kadamba_2 | 1,300 | 10.84 x 10.44 x 13.11 | 107 | kadamba |
| kadamba_0 | 1,300 | 9.13 x 8.41 x 12.13 | 92 | kadamba |
| house_0 | 1,276 | 13.03 x 11.88 x 12.16 | 90 | town house variant (shared Mathura generator) |
| tree_0 | 1,500 | 21.53 x 19.22 x 15.97 | 76 | broadleaf |
| house_5 | 1,206 | 10.76 x 9.59 x 17.29 | 92 | town house variant (shared Mathura generator) |
| tree_2 | 1,500 | 16.24 x 12.94 x 13.93 | 70 | broadleaf |
| tree_1 | 1,500 | 15.11 x 15.88 x 14.21 | 67 | broadleaf |
| land | 96,800 | 10000.0 x 10000.0 x 336.9 | 1 | 4 km plain with the Ganga to the north and hills beyond |
| gallery_half | 12,032 | 48.48 x 19.31 x 17.18 | 8 | tiered stands + roofed royal gallery + striped canopy (half side) |
| house_4 | 836 | 12.72 x 11.68 x 15.36 | 95 | town house variant (shared Mathura generator) |
| house_1 | 724 | 11.46 x 12.75 x 15.61 | 100 | town house variant (shared Mathura generator) |
| mansion_5 | 2,542 | 21.44 x 17.32 x 24.82 | 26 | white mansion variant |
| reeds | 720 | 4.58 x 5.25 x 2.26 | 90 | reeds |
| mansion_3 | 1,814 | 17.53 x 17.48 x 31.4 | 34 | white mansion variant |
| mansion_4 | 2,146 | 16.11 x 17.27 x 20.82 | 19 | white mansion variant |
| mansion_0 | 1,718 | 16.44 x 18.52 x 30.0 | 22 | white mansion variant |
| mansion_2 | 2,254 | 15.59 x 14.14 x 24.82 | 16 | white mansion variant |
| mansion_1 | 2,242 | 19.85 x 16.28 x 20.82 | 13 | white mansion variant |
| palm | 404 | 6.68 x 6.75 x 14.18 | 54 | tal palm |
| city_bastion | 1,072 | 15.68 x 15.68 x 20.48 | 20 | round rampart bastion with a chhatri |
| palace | 19,368 | 163.44 x 163.44 x 47.42 | 1 | Drupada's palace complex |
| city_gate | 4,768 | 36.0 x 14.0 x 35.05 | 4 | Kampilya city gate: twin towers, arch, gold-vaulted upper hall |
| temple | 2,078 | 16.8 x 18.85 x 33.84 | 9 | nagara temple (shared Mathura generator) |
| garland_ring | 11,768 | 26.79 x 26.79 x 6.26 | 1 | posts, garlands and flags round the pool |
| city_wall_seg | 192 | 40.6 x 9.0 x 13.6 | 56 | 40 m white rampart on a sandstone base, merlons, gold band |
| gate_arch | 2,424 | 17.0 x 19.82 x 24.09 | 4 | arched gateway through the stands |
| king_pavilion_1 | 1,292 | 5.8 x 6.9 x 9.45 | 6 | visiting king's pavilion with silk canopy |
| drupada_pavilion | 7,636 | 18.6 x 17.9 x 23.11 | 1 | Drupada's royal pavilion, north gap |
| king_pavilion_4 | 1,292 | 5.8 x 6.9 x 9.45 | 5 | visiting king's pavilion with silk canopy |
| gallery_corner | 1,512 | 19.4 x 19.4 x 27.16 | 4 | corner tower with gold dome |
| enclosure_seg | 342 | 40.6 x 18.3 x 11.1 | 16 | 40 m high wall + moat with an arched doorway |
| king_pavilion_2 | 1,348 | 6.0 x 6.9 x 7.95 | 4 | visiting king's pavilion with silk canopy |
| king_pavilion_5 | 1,348 | 6.0 x 6.9 x 7.95 | 4 | visiting king's pavilion with silk canopy |
| king_pavilion_0 | 726 | 6.4 x 7.2 x 8.18 | 6 | visiting king's pavilion with silk canopy |
| king_pavilion_3 | 726 | 6.4 x 7.2 x 8.18 | 5 | visiting king's pavilion with silk canopy |
| enclosure_corner | 736 | 10.0 x 10.0 x 21.32 | 4 | enclosure corner tower |
| mirror_pool | 2,164 | 24.1 x 24.1 x 1.35 | 1 | stepped marble pool with mirror water, lotus pedestal |
| target_pole | 2,136 | 0.98 x 0.98 x 26.5 | 1 | 26 m mast of the machine |
| court | 1,636 | 112.0 x 112.0 x 0.96 | 1 | paved court 110 m, marble chequer |
| target_wheel | 1,336 | 5.74 x 5.73 x 3.42 | 1 | revolving wheel (pivot at hub; rotate about Z) |
| mannequin | 348 | 0.99 x 0.62 x 1.82 | 3 | faceless scale figure |
| bow_stand | 876 | 7.2 x 5.6 x 2.76 | 1 | the great bow on its stand, dais and quiver |
| target_fish | 352 | 1.81 x 0.26 x 0.79 | 1 | golden fish mark (pivot under belly) |
| water | 2 | 9000.0 x 9000.0 x 0.0 | 1 | river / moat water plane |

## Files

- `build_panchala.py`: the headless build (kit functions, layout, cameras, lights, renders).
- `layout.json`: every placement `{piece, x, y, z, yaw, s}` (metres, Z up, yaw in degrees about Z).
- `world_index.json`: pieces (tris, size, materials, instance count, notes), scene stats, cameras and render list.
- `renders/`: beauty JPGs.
- Uses `../mathura/mlib.py` and kit functions from `../mathura/build_mathura.py` (houses, temples, trees, mannequin).

## Rebuild

```
cd world/unbuilt_worlds/panchala
python3 build_panchala.py . --samples 24            # all shots, 1280x720
python3 build_panchala.py /tmp/panchala --pct 50 --samples 16   # quick check
python3 build_panchala.py . --only wide   # one shot (other render rows are kept in world_index.json)
python3 build_panchala.py . --no-render --blend   # layout only, saves /home/user/work/mathura_panchala/Panchala.blend
```

Also runs as `blender -b --factory-startup -P build_panchala.py -- <out_dir> [options]`. Samples are capped at 48.

## Conventions and limits

- Metres, Z up, pieces modelled with their base at Z=0 and front toward -Y; meshes `SM_<piece>`, materials `MAT_*` (shared slots with world/cities).
- Blockout fidelity: carving is suggested by mouldings, voids and trim bands, not sculpted; trees are low-poly blobs; water is a plane.
- No people beyond faceless mannequins; no text; all designs procedural and original.
- The pieces are not exported as GLB/FBX here; `layout.json` + the kit functions are enough to rebuild or port the level.
