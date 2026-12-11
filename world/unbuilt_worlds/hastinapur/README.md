# Hastinapur: modular world blockout (Blender 5.3, Cycles)

The Kuru capital on the Ganga as a procedural kit and layout, in the "Painted worlds" look of
`studio/bible.md`. It has a framed foreground, a white-marble city stacked on terraces in the mid ground, and
far ridges fading into pastel haze. Dhritarashtra's Sabha interior is a second sub-scene in the same .blend.

Every kit piece is a Python function that returns a `worldlib.Kit`. The layout places linked duplicates: one
shared mesh per piece and thousands of light objects. `world/cities/worldlib.py` is imported read-only, and the
extra materials and helpers live in this folder's script.

## Contents

| File | What |
|---|---|
| `build_hastinapur.py` | Builds the whole world (kit + layout + lights + cameras), renders, and writes the indices. |
| `hastinapur_city_wide.jpg` | Establishing shot from a riverside burj on the south bank: carved parapets with marigold pots, a hanging kadamba branch, a jal-mandir pavilion and boats on the Ganga, ghats, fort wall and the river-gate gopura, the terraced city, and the palace acropolis with the far ridges in haze. 1280x720, 32 spp, denoised, 275 s. |
| `hastinapur_city_street.jpg` | Street level on the upper (L2) avenue: houses with jharokhas, awnings, banners, lamp pillars and faceless mannequins. The avenue runs to the grand stair, the palace gate and the palace on its acropolis. 1280x720, 32 spp, 326 s. |
| `hastinapur_sabha.jpg` | The Sabha interior: a pillared nave with gold-and-lapis bands, arcades and a coffered ceiling, tiered courtiers' seats with seated mannequins, hanging lamps, a carpet and the dice board, and the throne dais under its canopy. Sun shafts come through the west lattice windows. 1280x720, 24 spp, 464 s. |
| `layout.json` | Every instance as `{piece, x, y, z, yaw, s, group}` (metres, Z up, yaw in degrees, kit front -Y), the terrace levels, and a per-piece count summary. |
| `world_index.json` | Pieces (tris, instances, size, group), instance counts per group, unique and instanced triangles, cameras (loc/target/lens/shift/sun/exposure), and render times. |
| `kit/SM_HST_<piece>.glb` + `kit/kit_manifest.json` | One GLB per kit piece (86 pieces, plain material values, no textures, 4.8 MB) for the Unreal route. |

### Numbers (current build)

- 86 kit pieces and 4,514 instances (4,209 city, 305 Sabha).
- 165k unique triangles. Instanced, the city is 5.7 M triangles and the Sabha 68k.
- The build takes about 2 s. Renders on 2 CPU threads under shared load: wide 4.6 min, street 5.4 min, Sabha 7.7 min.

### City layout (origin = river gate, +Y north, away from the river)

- **Ganga:** the river plane at z = -1.5 between the south bank (y = -440) and the city quay. It has a 100 m
  embankment segment, 15 ghats of 40 m stepped flights with lamp posts, ghat chhatris, 31 boats and 6 barges.
- **Fort:** 40 m sandstone curtain-wall segments (16 m above grade) with merlons and a gold string course.
  Round bastions carry chhatris. The main river gate is a marble gopura (52 m), and torana gates stand on the north and side walls.
- **Terraces:**
  - L0 is z = 0 (y < 230).
  - L1 is z = 10, and L2 is z = 22 (y >= 470).
  - L3, the palace acropolis, is z = 44 (|x| <= 270, 650 <= y <= 920).
  - The retaining walls are 20 m segments, 28 m deep, with marble coping, balustrade and a blind arcade. A grand stair climbs each level on the avenue axis, with side stairs at x = ±340.
- **Palace:**
  - The main prasada (156 x 96 m kit, placed at 1.25x) is three storeys with colonnades, chhajjas and gold domes, chhatris and a 44 m marble shikhara.
  - Two wings, a torana palace gate and a stepped lotus tank with a fountain pavilion.
  - Garden pavilions, rows of palms and flowering trees, and bushes.
- **Streets and houses:** the paved avenue has street toranas, lamp pillars, banner poles, market stalls and
  awnings. 10 house kits (plaster, sandstone and marble, with 5 roof styles) form continuous frontage on the avenue plus about 900
  infill houses kept apart by an occupancy grid. About 900 suburb houses and groves outside the walls fade into haze.
- **Temples:** 10 nagara shikhara temples in three kits (marble L, sandstone M, marble S) with mandapa porches and saffron flags.
- **Depth layers:** the north hill terrain, two far ridges (y = 5.2 km and 8.5 km) and a painted sky. The sky is a
  peach-gold-aqua-lapis ramp with soft cloud bands. The aerial haze drifts from warm cream in the mid ground to pastel lapis on the far ranges.
- **Lighting:** a warm gold sun (bible #FFC27A family). Lighting rays see a cool lapis ambient (bible #3E5A86 shadows), and camera rays see the painted sky.

### Sabha (x = 6000, local origin = hall centre floor)

- The hall is 40 x 68 x 16 m. It has 36 columns in four rows with arcades, a coffered ceiling, 12 lattice (jali) windows on the
  long walls and a throne dais.
- Behind the dais is a gilded rayed backdrop. The throne sits under a silk canopy, with deepa lamp stands.
- The 16 seat tiers each have three seat rows, plus front chairs and seated faceless mannequins.
- A carpet runs down the nave, and the dice board sits mid-hall.
- Sun shafts are volume prisms swept from each west jali along the sun, so only the beams scatter. They come with warm lamp points, a throne key spot and a cool sky fill.

## Build and render

```
cd world/unbuilt_worlds/hastinapur
# everything: build + the three beauty renders (1280x720) + indices; .blend goes to scratch
python3 build_hastinapur.py . --samples 32
# one view at a time (what was used here; each fits in under 10 min)
python3 build_hastinapur.py . --samples 32 --views city_wide
python3 build_hastinapur.py . --samples 32 --views city_street
python3 build_hastinapur.py . --samples 24 --views sabha
# quick look: half resolution, low samples, into scratch
python3 build_hastinapur.py /home/user/work/hastinapur/t2 --samples 12 --pct 50 --blend /home/user/work/hastinapur/t2/h.blend
# indices + GLB kit only
python3 build_hastinapur.py . --no-render --export-kit kit
# with Blender itself
blender -b --factory-startup -P build_hastinapur.py -- . --samples 32
```

Options:
- `--samples` is capped at 48.
- `--pct` sets the resolution percentage of 1280x720.
- `--views` takes `city_wide,city_street,sabha`.
- `--blend` sets the .blend path (default `/home/user/work/hastinapur/hastinapur.blend`, never inside the repo).
- `--export-kit DIR` writes one GLB per piece.

Renders use Cycles CPU, 2 threads, adaptive sampling (threshold 0.03) with OpenImageDenoise, AgX Punchy, and JPG output.
`world_index.json` keeps the render times of earlier runs when you render one view at a time.

## Cameras

| View | Location | Target | Lens | Sun (elev, azim) | Notes |
|---|---|---|---|---|---|
| `city_wide` | (-110, -455, 46) | (0, 818, 22) | 55 mm | 16°, 266° | From the top of a burj (piece `fg_burj`). The foreground parapets, branch, jal-mandir and boats are placed with `cam_point()` in screen space, so they follow the camera. |
| `city_street` | (-3.5, 534, 23.7) | (0, 818, 60) | 24 mm, shift_y 0.1 | 24°, 254° | Eye height on L2. The avenue trees and the last street torana are kept out of the axis so the palace reads. |
| `sabha` | (5998, -31, 3.2) | (6000.5, 30, 4.2) | 22 mm, shift_y 0.06 | 24°, 272° | Eye height in the nave, looking at the throne. |

The city and the Sabha are separate collections (`HST_city`, `HST_sabha`). `set_view()` toggles them for render.

## Unreal route

1. `python3 build_hastinapur.py <dir> --no-render --export-kit <dir>/kit` writes `kit/SM_HST_<piece>.glb` and `layout.json`.
2. Import the GLBs into `/Game/Hastinapur/Kit` (Nanite on for `palace_*`, `terrace_wall`, `house_*`, `temple_*`, and `tree_*`
   with masked foliage later). The materials arrive as plain named values (`MAT_Marble`, `MAT_Gold` and so on). Swap them for the
   project's master materials by name.
3. Read `layout.json` in the editor and spawn one Instanced Static Mesh (or HISM) per piece. Use Blender metres x 100 for
   Unreal cm, and flip Y (Unreal is left-handed: `ue_y = -y`, `ue_yaw = -yaw`). This is the same convention as
   `world/cities/ue_assemble_cities.py`. Its layout rows have the same `{piece, x, y, z, yaw, s}` shape, so that script's
   placement loop can be reused with the `SM_HST_` prefix.
4. Recreate the look with the camera and sun values in `world_index.json`:
   - a Directional Light (warm gold) at the given elevation and azimuth, with a Sky Light tinted toward #3E5A86 and Exponential Height Fog (cream near, lapis far);
   - the painted sky on a sky sphere;
   - for the Sabha, Volumetric Fog with light shafts from the west jalis.

## Limits and known issues

- **Blockout fidelity:** the pieces are built from boxes, lathes and bmesh primitives. There are no carved reliefs, jali patterns are
  simple grids, the foliage is jittered icospheres, and the houses repeat (10 kits). Read it as layout, scale and light, not final art.
- **Mannequins:** they are simple faceless scale figures, and there are no crowds.
- **Hidden geometry:** the terrace fills are solid boxes and the river is one plane under everything. The suburbs and the far ridges are low-detail on purpose.
- **Fixed foreground:** the framing foreground of the wide shot (burj, parapets, branch, jal-mandir, the boats in frame) is placed for
  `city_wide` only. If you move that camera, rebuild so `cam_point()` places them again.
- **Coplanar strips:** where street strips would overlap, the overlapping strip is sunk 3 cm so coplanar tops don't shadow each other. Keep this in mind
  when you add pieces that sit flush on others.
- **Render time:** the renders are CPU-bound (5 to 8 min each at 1280x720 on 2 threads). The Sabha costs the most because of the volume shafts.
