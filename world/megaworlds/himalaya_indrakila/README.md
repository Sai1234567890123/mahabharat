# L_Himalaya: Indrakila and Shatashringa (NB3 World 14, HIM)

Procedural Blender 5.3 world for s4e11 (Kirata), s1e04 (Shatashringa) and the s3e09 Himalaya cutaways.
- Layout: 4 x 4 km displaced terrain (260x260 grid) on a 40 km far-range skirt fading into pastel haze. Origin = valley
  centre; valley floor model z 0-80 (read as ~2,400 m), walls to ~1,100 m, summits to ~2,500 m above the floor.
- Valley axis meanders N-S (x = 100 + 250 sin(y/800)); five braided channels under a lapis-blue water sheet (Ganguli's "lapis lazuli" rivers).
- Indrakila: steep spur peak on the west wall (-1050, 380); Arjuna's penance rock with a flat bare shelf and a single blue pine at (-560, 300).
- Kirata fight: flattened snow-edged meadow bench on the east wall at (880, -380), strewn with flowers and boulders.
- Clay image: earthen vedi with an unfired clay mound and flower ring on the west riverbank (~y -650). No figures anywhere.
- Four Lokapala summits: E pyramid (1750, 450), N dome (150, 1950), SW twin horn (-1700, -1250), SE blade (1650, -1500).
- Shatashringa glade (130, -1380): 9 leaf huts (pole, wattle-and-daub, leaf thatch; no stone shrine), a stepped rock
  shelf, a rhododendron flowering grove, and 100 rock pinnacles on the south crest ("hundred peaks").
- Belts by altitude above the floor: broadleaf and rhododendron on the floor, deodar to ~470 m, blue pine to ~820 m,
  birch fringe to ~1,020 m, then scree/alpine meadow, snow from ~1,120 m with glacier-ice patches; steep faces bare rock.
- Numbers (see world_index.json): 8,447 linked-duplicate instances of 28 kit meshes, 251k unique and 2.18M instanced triangles.
- Cameras: CAM_Wide from above the north glacier head looking south down the whole valley; CAM_Hero beside the penance
  rock looking up at Indrakila.
- Rebuild: `/home/claude/mwtools/mw_bpy.sh build_himalaya_indrakila.py -- <out_dir> [--no-render] [--samples N] [--shots Wide,Hero]`.
  The .blend is saved to /mnt/project-files/megaworlds/himalaya_indrakila/.
- Known issues (render budget spent): the far skirt rises as a hard faceted wall right behind the south crest in the wide
  view, the Kirata meadow bench reads as a dark pit from above, and the penance rock sits below the hero frame. Next
  pass: lower `grow` near the skirt edge, blend the bench into the slope, and pitch CAM_Hero down about 15 degrees.
