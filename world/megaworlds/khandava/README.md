# L_Khandava: the forest and the burning (NB3 World 9, KHD)

- Procedural Blender 5.3 world, `build_khandava.py`, seed 9, built on `world/cities/worldlib.py` (read-only; extra material slots are added at runtime).
- Layout: origin = centre of a 4 x 4 km detailed tile (20 m terrain grid) inside a 14 x 14 km haze ring of forested ridges. X east, Y north, Z up, metres.
- The Yamuna meanders north-south along the west (centreline x ~ -1300), ~280 m wide, sand banks both sides; west floodplain is grass with kans reed clumps.
- North half: the living forest (sal-type, kadamba, banyan, 46 m emergents, bush and fern understory) rising onto a ~55 m forested swell at (500, 1300).
- South half: the after-the-fire ash plain (charred snags in 3 heights, burnt banyan skeletons, logs, stumps, ash mounds, ember beds, 24 low-density smoke-volume puffs in 6 columns), separated by a scorched fire-line band (y ~ -20 +- 110 m).
- Yamuna grove on the east bank near (-850, 620): mown clearing, five timber-and-lime mansions, three pavilions, the two-seat dais under a big kadamba, brick ghat steps, two parked chariots. No figures, no stone shrines.
- `--state both|living|ash` (default both): `living` makes the whole tile forest, `ash` the whole tile ash plain.
- Numbers: 25,045 instances (linked duplicates of 29 kit meshes), 136k unique tris, 17.4M instanced tris (see world_index.json).
- Cameras: `LivingWide` (-1850, -420, 430) looking NE over the river, grove, forest and burn line; `AshPlain` 30 m above ground at (250, -240) looking SW across the ash toward the river.
- Renders: renders/L_Khandava_LivingWide.jpg, renders/L_Khandava_AshPlain.jpg (960x540, 16 spp, Cycles CPU 1 thread, ~90 s and ~157 s).
- .blend: /mnt/project-files/megaworlds/khandava/khandava.blend
- Rebuild: `/home/claude/mwtools/mw_bpy.sh world/megaworlds/khandava/build_khandava.py -- world/megaworlds/khandava [--no-render] [--samples N] [--state ash]`
