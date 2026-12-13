# L_Varanavata: the house of lac (NB3 World 7, VNV; S2E06)

- **What:** a festival town of about 42 ha on a raised mound inside an 840 x 640 m earth rampart. The rampart has a timber palisade, a south/east/west moat, watchtowers and a timber-and-brick south gate with a festival torana. Inside are a 48 m street grid of daub-and-thatch, brick-and-timber and courtyard houses, a bunting-and-lamp festival street from the gate to the market square (stalls, a banyan), and the brick arsenal enclosure (with granaries) in the NE.
- **Lac palace:** two storeys, glossy lac red, carved timber screens, clay lamps, a straw-packed vented plinth, ghee pots under the east eave and a plank tunnel hatch at the floor centre. It backs onto the arsenal rampart with no outlet.
- **States:** `VNV_LacPalace_Day` (default) and `VNV_LacPalace_Burnt` (charred stumps, ash, melted lac, an open tunnel pit) sit at the same spot. Choose one with `--state day|burnt`, or toggle the collections in Blender.
- **Tunnel:** a hand-dug earth cutaway run (10 m segments with roots and a clay lamp) from the palace north under both ramparts to a brush-covered mouth at the forest edge. The terrain over it is the `VNV_TunnelLid` collection, hidden by default. Pass `--tunnel-lid` to close it.
- **Beyond:** a sal forest belt (kadamba and banyan mixed in) from the north wall to the Ganga, strip fields with haystacks and five hamlets to the S/E/W, a village tank to the SW, and the Ganga crossing (brick ghat steps, a timber jetty, ferry boats, reeds) 1.15-1.46 km north, with the far-bank tree line beyond.
- **Layout origin:** the market square is at (0,0). The gate is at (0,-320), the palace at (245,95), the tunnel runs x=245 from y=112 to y=436, and the Ganga lies at y=1150-1460. Metres, Z up, Y north, kit fronts face -Y.
- **Terrain:** a 3.2 x 3.2 km displaced grid (220 x 220) plus an outer painted plain. Seed 7.
- **Numbers:** see `world_index.json` (instances, unique and instanced triangles, per-piece counts).
- **Cameras:** `CAM_VNV_wide` is an aerial from the south road over the gate to the forest and the Ganga. `CAM_VNV_hero` looks across the palace garden at the lac palace and the arsenal rampart.
- **Renders:** `renders/L_Varanavata_wide.jpg`, `renders/L_Varanavata_hero.jpg` (Cycles CPU, 960x540, 16 spp, OIDN).
- **Blend:** `/mnt/project-files/megaworlds/varanavata/varanavata.blend`
- **Rebuild:** `/home/claude/mwtools/mw_bpy.sh world/megaworlds/varanavata/build_varanavata.py -- <out_dir> [--no-render] [--samples N] [--state day|burnt] [--tunnel-lid]`
- Uses `world/cities/worldlib.py` read-only. Materials are retuned in place: MAT_Red becomes glossy lac, MAT_Moss becomes thatch or ripe barley, MAT_Blue becomes charcoal, MAT_Marble becomes lime plaster and MAT_Sandstone becomes fired brick. No stone, glass or metal fittings, per canon_check and CANON_WARNINGS.
