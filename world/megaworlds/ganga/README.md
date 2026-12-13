# L_Ganga: the Ganga riverbank (megaworld `ganga`, NB3 World 4 GNG)

A 4 km x 4 km reach of a broad, pale, sand-bedded Ganga flowing west to east along +X (origin at the middle of the reach),
ringed by a flat 16 km far plain so the haze has land to swallow. The channel is about 700-900 m wide, with eight sandbars,
120-220 m of open sand shore on each side, and an 8 m earthen scarp up to the plain. No stone ghats or shrines (canon).
- South bank, x -900..-150: hero banyan at the water's edge with the sages' sitting place (earth platform, grass mats,
  pots, fire ring), the meeting ground (13 plain cloth awnings on poles), and the shallow sand shelf for the water rite.
- Downstream, x 1150..1900, behind a long sand spit: Yamuna dressing. Water blends to dark (shader ramp on X), 40 round
  reed-and-thatch huts, 26 net racks, beached and drifting dugouts, a timber ferry landing with a twin-hull ferry.
- Instances: 6,016 linked duplicates of 24 kit meshes (3,252 kasha reed clumps, 1,526 trees incl. 25 banyans,
  869 grass tufts, 153 driftwood logs, 56 boats). Triangles: 0.47 M unique, 3.9 M instanced. Seed 4242.
- Cameras: `wide` (70 m over the south bank, looking downstream along the reach) and `hero` (eye level at the water's edge
  by the reed beds, looking at the banyan and the sitting place). Low WSW sun, peach haze.
- Rebuild: `/home/claude/mwtools/mw_bpy.sh build_ganga.py -- <out_dir> [--no-render] [--samples N]`
  Writes `world_index.json`, `renders/Ganga_<view>.jpg` and `/mnt/project-files/megaworlds/ganga/ganga.blend`.
- Uses `world/cities/worldlib.py` read-only (colour looks are overridden in-process only).
