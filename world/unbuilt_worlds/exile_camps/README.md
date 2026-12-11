# Exile camps (Kamyaka / Dvaita forest) - world blockout

The Pandavas' forest camp during the twelve years of exile: a clearing on the shore of a lake in sal
forest, with leaf-and-bamboo parnashala huts, a round thatched hut, an open fire pit, a stepped earthen
vedi (fire altar) with kusha mat and sacred-stick fence, a cloth-drying line (saffron / white / red),
a woodpile, a skin-covered seat, tall sal trees, a great banyan with aerial roots, reeds and lotus pads
on the lake, ferns, grass tufts and low mist cards. Everything is our own procedural design
(Blender 5.3 `bpy`, no external assets, no figures).

## Rebuild

```
cd world/unbuilt_worlds/exile_camps
python3 build_exile_camps.py . --samples 40                 # both shots, 1280x720 (~6 min + ~14 min CPU)
python3 build_exile_camps.py . --samples 40 --shots dusk    # one shot; the other shot's record is kept
python3 build_exile_camps.py /tmp/exile_test --samples 10 --pct 50   # quick look
python3 build_exile_camps.py . --no-render                  # layout.json + world_index.json only
```

Writes `layout.json` (every placement: piece, x, y, z, yaw, rx, ry, s, sz, plus the lights of the last
shot), `world_index.json` (pieces with tris/size/materials, counts, renders) and `renders/*.jpg`.
Kit pieces are `kit_*` functions; each is built once as a mesh `SM_<Name>` and every placement is a
linked duplicate of it. Render settings: Cycles CPU, 2 threads, OpenImageDenoise, AgX, <=48 samples.
Shared helpers (materials, haze, mist/glow/beam cards, linked placement, render, index writers) are in
`uwkit.py` (identical copy in each of the three unbuilt-world folders); it imports
`world/cities/worldlib.py` read-only for the bmesh `Kit` and the broadleaf tree.

Shots:
- `dusk` - the camp at dusk, firelight from the fire pit and the vedi (flame-tongue meshes with a soft
  additive flame shader, warm point lights, cool #3E5A86 fill, compositor bloom).
- `morning` - the lake at morning: low sun, haze, mist, lotus pads and reflections, huts on the shore.

## Kit pieces (linked duplicates)

23 unique meshes, 1034 placements, 115,482 unique tris, 2,178,982 placed tris.

| Piece | Tris | Placed | Size (m) | Notes |
|---|---:|---:|---|---|
| SM_Exile_Terrain | 57,800 | 1 | 260 x 260 x 9.91 | 260 m clearing + forest floor, lake basin |
| SM_Exile_Lake | 2 | 1 | 109.2 x 72.8 x 0 | water plane (IOR 1.33 + ripple bump) |
| SM_Exile_Parnashala_A | 812 | 2 | 6.2 x 6.23 x 4.52 | leaf-and-bamboo hut with porch |
| SM_Exile_Parnashala_B | 732 | 1 | 5 x 4.3 x 4.02 | smaller parnashala, no porch |
| SM_Exile_RoundHut | 1,048 | 2 | 6.5 x 6.5 x 5.25 | round wattle hut, thatch + reed skirt |
| SM_Exile_FirePit | 2,260 | 1 | 2.69 x 2.71 x 1.99 | stone ring, ash, logs, 9 flame tongues, embers |
| SM_Exile_Vedi | 1,236 | 1 | 3.25 x 4.03 x 1.4 | stepped earthen fire altar, kunda, pots, kusha mat, stick fence |
| SM_Exile_ClothLine | 560 | 1 | 6.62 x 0.17 x 2.5 | drying line, saffron/white/red cloths |
| SM_Exile_Woodpile | 740 | 1 | 3.1 x 1.98 x 1.75 | split-log stack |
| SM_Exile_Seat | 320 | 2 | 2.92 x 0.99 x 1.75 | log seat with skin |
| SM_Exile_Sal_A | 8,524 | 75 | 13.68 x 12.46 x 24.89 | tall sal tree |
| SM_Exile_Sal_B | 8,524 | 81 | 12.6 x 15.61 x 28.8 | sal variant |
| SM_Exile_Sal_C | 8,524 | 74 | 17.89 x 18.57 x 31.9 | sal variant |
| SM_Exile_Banyan | 21,936 | 1 | 28.19 x 26.35 x 20.44 | great banyan with aerial roots |
| SM_Exile_Bush_A | 100 | 63 | 2.26 x 2.87 x 1.83 | understorey bush |
| SM_Exile_Bush_B | 100 | 66 | 5.08 x 3.61 x 2.99 | bush variant |
| SM_Exile_Reeds | 312 | 70 | 2.75 x 2.77 x 2.68 | lake-edge reed clump |
| SM_Exile_LotusPads | 1,208 | 9 | 6.6 x 6.49 x 0.21 | lotus pads + pink flowers |
| SM_Exile_Rock | 100 | 21 | 2.3 x 2.2 x 1.17 | boulder |
| SM_Exile_Ferns | 496 | 5 | 2.08 x 2.19 x 0.91 | fern clump |
| SM_Exile_GrassTuft | 144 | 546 | 0.73 x 0.58 x 0.6 | grass tuft |
| SM_Exile_Mist | 2 | 3 | 60 x 30 x 0 | flat mist card |
| SM_Exile_MistWall | 2 | 7 | 50 x 0 x 10 | upright mist card |

## Renders

| Shot | File | Samples | Res | Render s |
|---|---|---:|---|---:|
| dusk | renders/Exile_camp_dusk.jpg | 40 | 1280x720 | 343.3 |
| morning | renders/Exile_lake_morning.jpg | 26 | 1280x720 | 446.3 |

## Known limits

- Blockout fidelity: trees are faceted low-poly clumps, huts are box/lathe kit pieces, no UVs or
  textures (procedural material values only, slots `MAT_*` shared with `worldlib.py`).
- The morning shot is the slowest (water reflections through mist cards): ~7.5 min at 26 spp on 2 threads.
- Mist is done with translucent noise cards, not volumes (cheap on CPU; reads best at low sun).
- No .blend is saved in the repo; build from the script.
