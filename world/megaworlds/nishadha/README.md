# L_Nishadha: Nala's kingdom (NB3 World 15, NSD; S4E12)

- **What is here:** Nala's walled capital, 760 x 560 m. It has a brick wall on an earthen rampart, a tower every 40 m with thatch roofs and banners, four barrel-vault gatehouses, a moat with timber bridges, two paved avenues and about 1,230 brick, plaster, thatch and tile houses in a lane grid.
- **Palace compound (city centre):** the rose-plaster palace with its barrel-vault hall and gold finials, a swan pool, the dice pavilion (open timber hall, cloth board, long four-sided dice) and the kitchen courtyard (hearths, lean-to, about 90 clay pots and jars).
- **Outside the walls:** the forest road runs from the north gate into a closed forest that climbs into low hills. The bare travellers' shed (six poles, a thatch gable, an earth floor, the sword lying beside it) stands in a clearing beside the road at about (-442, 663). A 600 x 340 m lake lies to the north-east, with reeds and lotus. A caravan track leaves the east gate along the lake shore, with 14 parked carts and awnings. Fields and haystacks lie south of the city.
- **Layout origin:** (0,0) is just north of the north gate, and the city centre is (0,-450). Units are metres, Z up, Y north, and kit fronts face -Y.
- **Terrain:** a displaced grid 3.2 x 3.2 km at 16 m cells. A painted ridge ring runs out to a 7 km radius, with distance haze toward a pastel horizon.
- **Scale:** about 7,000 linked-duplicate instances of about 50 kit meshes. The forest is tiled as about 1,800 clumps of 60 m with 14 trees each. Triangle counts are in `world_index.json`.
- **Cameras:** `CAM_wide` (the establishing view from the south-west over the city toward the forest, lake and hills) and `CAM_shed` (the hero view of the travellers' shed and the forest road).
- **Renders:** `renders/Nishadha_wide.jpg`, `renders/Nishadha_shed.jpg` (Cycles CPU, 960x540, 16 spp).
- **Blend:** `/mnt/project-files/megaworlds/nishadha/nishadha.blend`
- **Rebuild:** `/home/claude/mwtools/mw_bpy.sh world/megaworlds/nishadha/build_nishadha.py -- world/megaworlds/nishadha [--no-render] [--samples N]`
- **Canon:** built from brick, timber, thatch, lime plaster and earth only (no stone shrines). The W5 fix is applied: a shed and a sword on the ground, not a cloth on a branch. There are no people or animals. See `research.md`.
