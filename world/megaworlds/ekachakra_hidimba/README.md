# Hidimba's sal forest and Ekachakra (`ekachakra_hidimba`)

NB3 World 7 (VNV, forest parts) for S2E06 / S2E07. Procedural, no external assets; dusk light (sun 7 deg, from the west).
- Terrain 4 km square (origin at centre, Y north), rising to the N and W, plus a forested ridge band out to ~7 km.
- Sal forest: 74,161 sal (4 variants, one dry-season olive) + 4,578 shrubs as geometry-node instances, ~12.5 m jittered spacing, closed canopy.
- Lotus lake (-700,600) with pads, flowers and reeds; the great banyan (30 m, 40 aerial-root pillars) on its SE shore at (-530,470); Hidimba's 60 m emergent sal at (-440,575).
- Ekachakra (800,-900): ~120 courtyard compounds of mud-walled thatched houses (4 rectangular variants + round huts), compound walls, central brick well with 10 lamps, cattle pens and cows, earth embankment with timber palisade and a timber gate to the NW; bunded fields around.
- Cart track (rutted) from the gate to Vaka's trampled clearing at the forest edge (150,-250), with the tribute ox-cart and its rice heap and uprooted trees.
- Hero dusk courtyard near the gate with 6 lit clay lamps (point lights).
- 80,786 instances (2,047 linked duplicates + 78,739 GN instances); 108k unique tris, 22.5M instanced tris.
- Cameras: `Cam_Wide` (1450,-1500,210) looking NW over village, track and forest; `Cam_Hero` over the dusk courtyard toward the forest edge.
- Rebuild: `/home/claude/mwtools/mw_bpy.sh build_ekachakra_hidimba.py -- <out_dir> [--no-render] [--samples N]`; .blend at `/mnt/project-files/megaworlds/ekachakra_hidimba/ekachakra_hidimba.blend`.
- Slot re-looks at runtime only: Saffron = thatch, Sandstone = mud plaster, Marble = lime wash / rice, Blue = lotus pink, Red = fired brick, Moss = olive crowns / forest floor.
