# props_vehicles: chariots, palanquins, regalia, targets and harness (India pack)

35 assets for the Mahabharata series, all our own procedural period designs built with Blender 5.3 `bpy`
on top of `../lib/ipk.py` (read-only) and this folder's `vlib.py`. Metres, Z up, base on Z=0, front toward -Y,
meshes `SM_<Name>`, materials `M_<palette name>` (plain Principled values, no image textures). Look follows
`studio/bible.md`: carved gold with black enamel, silk accent colours (Arjuna green `#1F5A3C`, Karna saffron
`#E9982A`), sandstone and teak. Each asset has `glb/<Name>.glb`, `previews/<Name>.jpg` (front, three-quarter, top)
and a row in `kit_index.json` (35 rows, 437,866 triangles in all).

`overview.jpg` is a contact sheet of every asset's three-quarter view, in the order of the tables below.

## What was built

### Rathas (rigged)

| Asset | Tris | Size m (x, y, z) | Notes |
|---|---:|---|---|
| IPK_Veh_Ratha_Royal | 28,316 | 2.99 x 6.27 x 6.72 | Royal war ratha: carved gold with black enamel, 16-spoke wheels (1.72 m) with iron tyres and bronze naves, sun boss on the breastwork, quivers, dhvaja with red banner, umbrella socket, red silk rug with gold border and seat cushion (every variant but Plain has a rug in its colours). Rigged: root, wheel_L/R, yoke, banner + 3 cloth bones; action _Test (48 f). |
| IPK_Veh_Ratha_Plain | 17,556 | 2.99 x 5.68 x 4.82 | Plain wooden ratha for rank-and-file warriors: sal wood, wicker side panels, 12-spoke wheels, iron fittings, short staff with a cotton pennant. Same rig and test action. |
| IPK_Veh_Ratha_Uttara | 23,416 | 2.99 x 5.78 x 5.52 | Uttara's lighter chariot (Virata): open brass lattice car, red lacquer wheels (1.44 m), slimmer pole, blue banner (swap for the ape standard in the Gograhana scenes). Same rig. |
| IPK_Veh_Ratha_Karna | 34,888 | 3.06 x 6.29 x 6.72 | Karna's ratha (Jaitra-style): gold with red-lacquer panels, gold-dark spokes, saffron banner with a gold sun on both faces, white royal chhatra in the umbrella socket. Same rig: the wheels are separate bones. Second action _WheelSink (72 f): the left wheel sinks as the car rolls 7 degrees about the right wheel, then the wheels rock (the curse beat). |
| IPK_Veh_Ratha_Arjuna | 31,744 | 2.99 x 6.48 x 7.12 | Arjuna's ratha (Kapidhvaja, Nandighosha): silver-steel wheels, posts and pole with gold rails, cladding and naves, deep green lacquer panels with gold rosettes, tall silver staff with the green ape-badge banner on both faces (no umbrella: Krishna drives). Same rig and test action; matches the series armour colours (silver-steel with gold, green sash). |
| IPK_Veh_Ratha_Bhishma | 35,612 | 3.06 x 6.48 x 7.32 | Bhishma's ratha: silver and ivory with gold rails and rosettes, ivory pole and spokes, white silk banner with a gold palmyra palm on both faces (Taladhvaja), white royal chhatra. Same rig and test action. |
| IPK_Veh_Ratha_Processional | 38,498 | 2.99 x 6.27 x 6.92 | Processional / coronation ratha (Yudhishthira's abhisheka, Krishna's peace mission): the royal gold-and-enamel car with red-lacquer panels, no quivers, four gold posts carrying a red silk dome with gold fringe, kalash finial and marigold swags; white banner. Same rig and test action (the canopy is on the root bone). |

### Palanquins

| Asset | Tris | Size m (x, y, z) | Notes |
|---|---:|---|---|
| IPK_Veh_Doli_Bridal | 19,762 | 1.27 x 4.18 x 2.22 | Bridal doli: open red-lacquer car 1.5 m long with gold balustrade, pink silk canopy with gold fringe, marigold garlands, cushion and bolster, poles 3.8 m. |
| IPK_Veh_Palki_Royal | 16,558 | 1.47 x 4.88 x 3.39 | Royal palki: enclosed teak cabin 2.2 m long with gold posts, enamel panels and rosettes, red silk curtains tied back, black-enamel bulb dome with gold ribs and kalash finial, gold-fringed eave, two 4.5 m carrying poles, rests on four feet. |
| IPK_Veh_Palki_Travel | 16,494 | 1.36 x 4.68 x 3.04 | Everyday travel palki (same cabin generator): teak and wicker, cotton curtains, low leather-covered dome, bamboo poles 4.3 m, brass fittings. |

### Regalia: umbrellas, standards, fly-whisk

| Asset | Tris | Size m (x, y, z) | Notes |
|---|---:|---|---|
| IPK_Reg_Chamara | 5,838 | 0.28 x 0.28 x 1.25 | Chamara fly-whisk: white yak-tail plume on a turned gold handle with ruby bands, 1.2 m, stands upright on the handle end. |
| IPK_Reg_Chhatra_Attendant | 5,428 | 1.48 x 1.48 x 3.04 | Smaller saffron attendant's parasol on a teak staff with brass fittings, 2.7 m. |
| IPK_Reg_Chhatra_Royal | 7,340 | 2.14 x 2.14 x 3.86 | Royal chhatra: white silk umbrella 2.1 m across with 16 gold ribs, scalloped rim, double gold and white fringe, kalash finial, ivory staff with gold bands, 3.5 m tall. |
| IPK_Reg_Chhatra_Tiered | 14,448 | 1.94 x 1.94 x 4.08 | Three-tiered state umbrella (emperor's coronation / court): white silk tiers with gold fringe on a black-enamel staff. |
| IPK_Reg_Dhvaja_Arjuna | 6,364 | 2.06 x 0.70 x 6.22 | Arjuna's standard: deep green silk (#1F5A3C) with a crowned geometric gold ape-head badge (Kapidhvaja) on both faces, gold border and streamers, 5.6 m pole on a sandstone plinth. Rigged flag: root, flag + flag_1..3 cloth bones; action _Wave (48 f). |
| IPK_Reg_Dhvaja_Bhishma | 4,728 | 2.16 x 0.70 x 6.62 | Bhishma's standard: white silk with a gold palmyra palm and five silver stars, silver pole, 6 m. Rigged flag: root, flag + flag_1..3 cloth bones; action _Wave (48 f). |
| IPK_Reg_Dhvaja_Drona | 4,684 | 1.97 x 0.70 x 6.22 | Drona's standard: deep saffron silk with a gold kamandalu (water pot) on a stepped altar before a flame disc, in low relief on both faces; teak pole. Rigged flag: root, flag + flag_1..3 cloth bones; action _Wave (48 f). |
| IPK_Reg_Dhvaja_Duryodhana | 6,644 | 2.06 x 0.70 x 6.22 | Duryodhana's standard: crimson silk with a gold cobra (flat coil, rising neck, spread hood, ruby eyes) in a gold ring on both faces, bronze pole. Rigged flag: root, flag + flag_1..3 cloth bones; action _Wave (48 f). |
| IPK_Reg_Dhvaja_Karna | 4,036 | 2.06 x 0.70 x 6.22 | Karna's standard: saffron silk (#E9982A) with a gold sun disc and rays on both faces. Rigged flag: root, flag + flag_1..3 cloth bones; action _Wave (48 f). |
| IPK_Reg_Dhvaja_Yudhishthira | 4,488 | 2.06 x 0.70 x 6.42 | Yudhishthira's standard: white silk with a gold crescent moon ringed by nine graha studs (silver, gold centre), gold pole, blue streamers. Rigged flag: root, flag + flag_1..3 cloth bones; action _Wave (48 f). |

### Targets

| Asset | Tris | Size m (x, y, z) | Notes |
|---|---:|---|---|
| IPK_Tgt_ArcheryButt | 1,032 | 1.20 x 1.11 x 1.77 | Practice butt for the Kuru tournament grounds: straw bale target with an earth-red and black painted eye on a bamboo tripod, 1.8 m. |
| IPK_Tgt_Bird_Branch | 15,752 | 3.33 x 2.25 x 4.31 | Drona's tournament test: carved wooden kite painted cream and chestnut with black wing tips, enamel eyes and a hooked beak, clamped with a brass band to a bare branch of a tree (trunk with root flare and foliage clumps), bird about 3 m above ground, facing -Y. |
| IPK_Tgt_Swayamvara_Fish | 8,348 | 2.00 x 2.00 x 6.12 | Draupadi's swayamvara target: carved gilded fish (black-enamel scale bands, enamel eyes) on a spindle above a horizontal 12-spoke revolving wheel with brass bells, on a 6 m teak pole rising from a sandstone water basin (archer aims by the reflection). Rigged: root, wheel, fish; action _Spin 48 f (wheel one turn, fish one turn the other way). |

### Extras: carts, howdahs, drum, wheels, harness

| Asset | Tris | Size m (x, y, z) | Notes |
|---|---:|---|---|
| IPK_Prop_Dundubhi | 4,396 | 1.24 x 1.24 x 1.09 | Dundubhi war drum: bronze kettle 1.15 m across with a hide head, leather V-lacing, on a splayed four-leg teak stand, two drumsticks resting on the head; 1.0 m tall. |
| IPK_Prop_RathaWheel_Broken | 4,874 | 1.84 x 1.75 x 0.42 | Shattered ratha wheel lying almost flat: a 55-degree arc of felloe and tyre gone, snapped spoke stubs, splinters (Abhimanyu's last stand). |
| IPK_Prop_RathaWheel_Spare | 5,440 | 1.73 x 0.40 x 1.73 | Spare royal ratha wheel (same as the rigged chariot's): 1.72 m, 16 black-enamel spokes, gold-clad felloe, iron tyre, bronze nave; stands upright, face toward -Y. |
| IPK_Prop_TackRack_Harness | 9,930 | 2.13 x 0.70 x 2.09 | Stable tack rack (teak, 1.9 m wide) holding one chariot horse's harness: bridle with red browband, gold forehead plate and white yak-hair plume (kalgi), bit and reins; red breastband with brass bells and a sun medallion; red-and-gold caparison (jhul) folded over the rail; coil of rope. |
| IPK_Prop_TempleCartWheel | 7,552 | 2.21 x 0.79 x 2.21 | Temple-cart (ratha yatra) wheel, 2.2 m, 0.34 m thick felloe, 16 turned spokes, brass rosettes, iron tyre; stands upright with its face toward -Y. |
| IPK_Veh_Howdah_Royal | 6,798 | 1.55 x 1.88 x 2.63 | Royal elephant howdah: saddle-curved base, black-enamel walls with gold rosettes and a sun boss, four gold posts, red silk canopy with gold fringe and finial, cushion and bolster. Base on Z=0 is the saddle underside (sit it on the elephant's back). |
| IPK_Veh_Howdah_Silver | 6,798 | 1.55 x 1.88 x 2.63 | Silver and red-lacquer howdah with a white silk canopy (same generator). |
| IPK_Veh_Howdah_War | 10,956 | 1.54 x 2.43 x 3.04 | Fighting howdah for a war elephant: no canopy; black-enamel walls raised with bronze armour plates and merlons, four round leather shields with gold bosses hung outside, spear racks at the rear corners, two quivers of arrows at the front, the mahout's iron goad (ankusha), red pennant. Base on Z=0 is the saddle underside. |
| IPK_Veh_Shakata_Hooded | 9,460 | 2.20 x 4.91 x 2.00 | Hooded bullock cart: 12-spoke wooden wheels (1.44 m), arched wicker hood on bamboo hoops. Same wheel rig and action. |
| IPK_Veh_Shakata_Open | 7,144 | 2.20 x 4.91 x 1.40 | Bullock cart (shakata), open bed: solid three-plank wheels with iron tyres (1.32 m), bamboo side stakes, drawbar and two-bullock yoke on a prop stick, load of three tied jute sacks, a rope-bound fodder bundle and two clay pots. Rigged wheels (root, wheel_L/R) with a one-revolution test action. |
| IPK_Veh_Yuga_Plain2 | 4,112 | 1.60 x 0.47 x 0.50 | Plain two-horse yoke for the wooden ratha or a supply chariot: sal-wood beam 1.5 m, two wooden saddle forks, iron rein rings, rope lashings. |
| IPK_Veh_Yuga_Royal4 | 8,432 | 3.00 x 0.50 x 0.54 | Royal four-horse yoke (yuga) as on the rigged rathas, unhitched and resting on its saddle forks: black-enamel beam 2.9 m with gold bands and lotus finials, four bronze yoke saddles with leather pads, gold terrets (rein rings), brass bells, sun boss, rope-bound pole socket toward +Y. |

## Rigs and test animation

Rigged assets are one skinned mesh `SM_<Name>` parented to an armature `ARM_<Name>` (rigid weights per part; the
cloth bones are blended along the banner). Every action loops on its last frame (frame 49 = frame 1, 24 fps).

| Asset | Bones | Actions |
|---|---|---|
| IPK_Veh_Ratha_* (7) | `root` -> `wheel_L`, `wheel_R` (spin about the axle, X), `yoke`, `banner` -> `banner_1` -> `banner_2` -> `banner_3` (three cloth segments) | `<Name>_Test` 48 f: each wheel turns exactly one revolution forward (rolling toward -Y), banner sways in two cycles, yoke nods |
| IPK_Veh_Ratha_Karna | same | also `IPK_Veh_Ratha_Karna_WheelSink` 72 f: the car rolls 7 degrees about the right wheel's ground contact so the left wheel (+X, the chariot's own left) sinks below ground, settles 5 cm, then the wheels rock (Karna's curse beat). Stored as an NLA track so both actions export |
| IPK_Veh_Shakata_Open / _Hooded | `root` -> `wheel_L`, `wheel_R` | `<Name>_Test` 48 f, one wheel revolution |
| IPK_Tgt_Swayamvara_Fish | `root` -> `wheel` (horizontal revolving wheel), `fish` | `<Name>_Spin` 48 f: wheel one turn, fish one turn the other way |
| IPK_Reg_Dhvaja_* (6) | `root` -> `flag` -> `flag_1` -> `flag_2` -> `flag_3` | `<Name>_Wave` 48 f |

Root bone is at the ground centre; move/rotate `root` (or the armature object) to drive the chariot along a path and
key `wheel_L`/`wheel_R` Y-rotation at distance / (2 pi R) turns: R = 0.86 m Royal, Karna, Arjuna, Bhishma,
Processional; 0.80 m Plain; 0.72 m Uttara. Horses are not included; the yoke saddles sit at Z about 1.3 m for
horses of about 1.5 m at the withers.

**Verification (done 11 Dec 2026 after the final full rebuild):** every rigged GLB was re-imported into an empty
Blender 5.3 scene with `python3 verify_rig.py glb/<file>.glb` and checked for one armature, all named bones, one
skinned mesh with matching vertex groups, the named action(s) with frame range 1-49 (1-73 for WheelSink), and pose
rotation at a quarter of each action (wheels 90.0 degrees = one revolution per action; fish and wheel 90.0; banner
and flag bones 1 to 14 degrees). Result: **16 of 16 PASS**; Karna's GLB carries both `_Test` and `_WheelSink`.
Full output: `rig_verify.txt`. A direct read of each GLB's JSON chunk confirms the same 16 files carry one skin and their named animations, and that none of the 35 GLBs embeds an image (20.5 MB of GLBs in all, largest 2.4 MB). (The importer also adds its own bone-shape `Icosphere` in a `glTF_not_exported`
collection; that is not part of the asset.) Frames were also rendered from the re-imported GLBs (Arjuna's wheels,
Karna's sunk pose) to check that the skin holds together.

## Rebuild

From this folder (or with absolute paths), one generator at a time; with `IPK_THREADS=1` the full set takes about
7 minutes on one core:

```
cd studio/assets/india_pack/props_vehicles
export IPK_THREADS=1
python3 gen_ratha.py      # 7 rigged rathas + spare and broken wheels
python3 gen_palki.py      # royal palki, travel palki, bridal doli
python3 gen_regalia.py    # 3 chhatras, 6 rigged dhvajas, chamara
python3 gen_targets.py    # rigged swayamvara fish target, bird on branch, archery butt
python3 gen_extras.py     # 2 rigged bullock carts, 3 howdahs, dundubhi drum, temple-cart wheel
python3 gen_harness.py    # 2 yokes, tack rack with bridle, breastband and caparison
python3 verify_rig.py glb/IPK_Veh_Ratha_*.glb glb/IPK_Veh_Shakata_*.glb glb/IPK_Tgt_Swayamvara_Fish.glb glb/IPK_Reg_Dhvaja_*.glb
```

Options for every generator: `[out_dir] [--only NameA,NameB] [--no-render]`. Each run rewrites only its own rows in
`kit_index.json`. Uses `bpy==5.3.1` (PyPI module) plus Pillow; or `blender -b --factory-startup -P gen_x.py -- ...`.

## Known limits

- No horses, drivers or riders; no reins between yoke and car. The ratha banner is a solid cloth mesh posed in a
  light wave and driven by bones, not a cloth simulation.
- Ratha yokes are rigid on the `yoke` bone (no per-horse saddles); harness on the tack rack is static set dressing,
  not fitted to a horse model.
- Emblems (ape, sun, palm, cobra, crescent with grahas, kamandalu) are simple geometric reliefs, readable at banner
  distance, not close-up sculpture. Silks are flat colours without woven pattern; no UVs or textures (plain materials).
- Previews of the tall rathas and standards are framed to include the 6-7 m flagstaff, so the car is small in frame.
- Wheels are smooth-shaded low-poly round (56 segments); the broken wheel and the sinking-wheel action do not deform
  the ground (ground contact is left to the set).
- Uttara's ratha carries a blue banner; for the Gograhana scenes swap in Arjuna's ape banner from
  `IPK_Reg_Dhvaja_Arjuna` or build a variant with `banner_emblem="ape"` in `gen_ratha.py`.
