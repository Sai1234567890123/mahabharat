# Upaplavya and Vrikasthala (megaworld `upaplavya`)

Matsya town where the Pandavas gather their allies (S5E16 The Embassy, S7E23 The Night Raid), on a 3.2 km procedural plain with a painted ring of Aravalli-like ridges out to 4.8 km.
- Town (origin): 400 x 320 m earth rampart with brick parapet, round brick bastions with thatched watch pavilions, a moat, and a timber gate with brick gate towers on the east wall. Inside are 230 plastered brick houses with thatch roofs, in 4 variants.
- Centre-west: a pillared timber council hall (44 x 32 m, 54 posts, thatched gable) on a brick plinth. Its rear third, the women's side, sits behind timber lattice screens. In front is a brick-paved dawn courtyard with a stepped brick fire altar (emissive flames).
- Road east from the gate to the plain's edge. At x~905 m it passes Vrikasthala: one gem-studded silk pavilion (gilded posts, striped silk canopy, valance, gems, garlands, seats) with 34 tents.
- Eight allied camps, each 120-165 m across: 4,130 tents (ridge, bell and command tents), 1,862 chariots in parks, banners, campfires, racks and timber stockades with a gap facing the town.
- Nature: 1,100 trees, 900 scrub clumps, 500 rock clusters on the ridges.
- Numbers: 9,582 linked-duplicate instances of 39 kit meshes; 78.5k unique triangles, 3.27M instanced.
- Conventions: metres, Z up, Y north, kit fronts face -Y. Fixed seed 23.
- Cameras: `establishing` (950, -1250, 330) looking NW over the camps to the town; `hero` (-12, -52, 5) looking at the hall across the altar courtyard. Dawn sun from the east.
- Rebuild: `/home/claude/mwtools/mw_bpy.sh world/megaworlds/upaplavya/build_upaplavya.py -- world/megaworlds/upaplavya [--no-render] [--samples N]`.
- The .blend is saved to /mnt/project-files/megaworlds/upaplavya/upaplavya.blend. The script imports world/cities/worldlib.py read-only and adds 8 extra material slots at runtime.
