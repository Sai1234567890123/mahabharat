# Previz set blockouts

Two primitive-only, lit blockouts for the choreography previz. Built by
`studio/choreography/tools/build_sets.py` (Blender 5.3, Cycles CPU). No external
assets, so no licence questions. Metres, Z up, both sets centred on the world origin
as the shared brief asks.

Heavy files live outside the repo:

- `.blend`: `/mnt/project-files/choreography/blend/sets/set_a_samantapanchaka.blend`, `set_b_virata_dance_hall.blend`
- Stills (960x540, 16 samples): `/mnt/project-files/choreography/renders/sets/set_{a,b}_*_CAM_*.png`
- Small JPEG copies here: `set_a_wide.jpg`, `set_b_wide.jpg`

Rebuild: `python3 studio/choreography/tools/build_sets.py --set A|B|all [--no-render]`

## Set A: Samantapanchaka duel ground (S6E22 sc09-sc10)

Canon look: the south bank of the Sarasvati, ground "not sandy" (B09 7390-7391), a ring
of seats for the kings, Balarama raised at the back with his palmyra banner (4569-4570).

| Collection | Holds | Where |
|---|---|---|
| `SET_A_ground` | firm trampled-earth disc r = 40 m (`A_ground_disc`), outer plain r = 140 m, the **9 m duel ring** as a 12 cm chalk line (`A_ring_9m`), a faint 3 m inner ring, the two hand-off marks at x = -1.75 / +1.75, lighter dust patches | centre (0, 0, 0), top at z = 0 |
| `SET_A_river_bank` | low sloped earth bank, the Sarasvati as a 14 m water strip, far bank, reed clumps | bank y = 25.5, river y = 27.5..41.5, far bank y > 41 (north, +Y) |
| `SET_A_watchers` | Balarama's dais (3.2 x 2.4 x 0.9 m) and seat, Balarama proxy, the **palmyra banner** (14 m pole, cream cloth, gold palm emblem); Krishna, Yudhishthira, Arjuna, Nakula, Sahadeva proxies on mats on a 12 m arc; 9 low benches for the kings on a 13.5 m arc (E/SE) | Balarama (0, -14, 0.9) facing +Y; watchers SW arc; benches from -70 to +58 deg |
| `SET_A_wrecks` | five wrecked chariots (box car, tilted wheel, pole) | 28-37 m out, S and W |
| `GUIDE_A_duellists` | Bhima 1.98 m at (-1.75, 0, 0) facing +X, Duryodhana 1.86 m at (+1.75, 0, 0) facing -X (the 45.0 s hand-off) | viewport only, hidden in renders |
| `LGT_A_late_afternoon` | `LGT_A_sun_key` sun 15 deg elevation from the WSW, `#FFC27A`, strength 4; `LGT_A_sky_fill` cool `#3E5A86` soft sun; world gradient peach horizon to `#7F93B8` | |
| `CAM_A` | `CAM_A_wide_high` (24 mm), `CAM_A_ground_river` (28 mm, eye level across the ring to the river), `CAM_A_watchers_reverse` (32 mm, reverse on Balarama and the Pandavas), `CAM_A_top_ortho` (ortho 34 m, blocking plan) | |

Proxies are an empty `PRX_<name>` with body, head and a small black "facing" block
(the facing block marks where the figure looks). Dust is not a volume (too slow on
this CPU): the mist pass is on (start 15 m, depth 90 m) for a comp haze later.

## Set B: Virata's dancing hall (S4E15 sc03, pays off in sc07)

Canon: the hall Virata built for the girls, the heavy wooden bedstead (B04 1963-1967).
Period: early-historic timber and lime-plaster hall on a stone floor, octagonal timber
pillars with vase bases and bracket capitals, timber jali screens. No arches, no domes.

| Collection | Holds | Where |
|---|---|---|
| `SET_B_architecture` | 14 x 10 m stone-slab floor (top z = 0), lime-plaster walls 4.6 m high with red-ochre dado, south doorway 2.2 m wide, east wall with three window openings, timber ceiling and 8 beams | floor x -7..7, y -5..5 |
| `SET_B_pillars` | 8 carved pillars (plinth, vase, octagonal shaft, three bands, capital, cross brackets) in two rows plus architraves; the centre bay is left open | x = -5.2, -2.6, 2.6, 5.2 at y = +3.6 and -3.6 |
| `SET_B_props` | Brihannala's raised seat (stone dais, timber seat with back, red cushion) and a drum stand-in; the **bedstead** (frame, webbing, four turned legs, headboard, cloth); 8 bronze oil-lamp stands; the timber lattice bars | seat (0, 4.3); bedstead (-6.3, 3.45), NW corner, long axis on Y; lamps along the walls |
| `GUIDE_B_dancers` | Brihannala 1.80 m at (0, 3, 0) facing -Y; Uttara + 4 maidens 1.55 m at y = -1, x = -2..2 facing +Y | viewport only, hidden in renders |
| `LGT_B_late_light_lamps` | `LGT_B_sun_late` low warm sun (14 deg) through the east lattice; 8 lamp point lights `#FF9A3C` with emissive flames; a soft overhead bounce fill; a cool `#7F93B8` spill from the door | |
| `CAM_B` | `CAM_B_wide_entrance` (18 mm from the door), `CAM_B_side_lattice` (20 mm from the SW corner), `CAM_B_bedstead_corner` (28 mm, the D5 drift target) | |

The hall must also read in deep gloom for sc07: switch off `LGT_B_sun_late` and the
fill and keep one lamp.

## Linking the sets into an animation .blend

In the animation file: File > Link (or Append), pick the set `.blend`, open
`Collection`, link `SET_A_Samantapanchaka` (or `SET_B_ViratDanceHall`) and, if you want
the look, `LGT_A_late_afternoon` / `LGT_B_late_light_lamps`. Both sets sit at the origin,
so no offset is needed. Cameras in `CAM_*` are for set checks; animation files keep
their own cameras. In a script:

```python
import bpy
path = "/mnt/project-files/choreography/blend/sets/set_a_samantapanchaka.blend"
with bpy.data.libraries.load(path, link=True) as (src, dst):
    dst.collections = [c for c in src.collections if c in ("SET_A_Samantapanchaka", "LGT_A_late_afternoon")]
for c in dst.collections:
    inst = bpy.data.objects.new(c.name, None)
    inst.instance_type = "COLLECTION"
    inst.instance_collection = c
    bpy.context.scene.collection.objects.link(inst)
# the world is not linked: append W_A_late_afternoon (or W_B_outside_late) if you want the sky
```

The `GUIDE_*` collections are children of the set roots and are hidden in renders; hide
them in the viewport too once the real characters are in.

## Known gaps

- Blockout only: no textures, no carving detail, no crowd, no sunset or moonlit states
  for sc13 / sc15 yet (episode.md asks for them).
- Lattice is a square grid; a carved jali pattern is a later art pass.
- 16-sample stills; set A is undenoised, set B uses OIDN to calm the lamp noise.
- Set A: the dust patches read as hard flat discs at eye level (soften or delete them in
  the art pass), and at eye level the 1 m earth bank hides the river, which is correct
  for a south-bank ground but means river shots need a raised camera.
