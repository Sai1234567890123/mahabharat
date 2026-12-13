# SAV: Savitri's forest and Yama's road (S4E14, NB3 World 16)

Procedural Blender 5.3 megaworld built on `world/cities/worldlib.py`. Layout (metres, Y north, origin = hermitage):
- **Hermitage (0,0):** a 38 m great Sala tree with buttress roots and a kusa seat, four leaf-and-thatch huts, a stepped earthen fire altar burning (no stone, per canon warnings).
- **Woodcutting clearing (0,-90):** felled branches with wilting leaves, a cut log with the axe bitten in, a firewood bundle, a dropped clay pot.
- **Yama's road:** a 2.5 km strip of soft soul light running due south from y=-118, with 500 drifting light motes; the tree-free corridor widens south so the forest opens onto the dusk, and the southern ridge has a saddle where the road meets the sky glow.
- **Palasa grove (-70,-230)** in leafless red bloom where an earth path forks west (the way home); **a withered tree burning** at (95,-470) with its own light.
- **Forest:** 28,841 sal instances (4 variants, green-to-bronze crowns) over a 4 km x 4 km displaced terrain, plus shrubs, kusa and grass tufts, 600 falling leaves, and painted far-ridge silhouettes to ~5 km, all under violet distance haze. No buffalo and no figures (canon: Yama comes without a mount).
- **Numbers:** 34,739 instances of 25 kit meshes; 222 k unique triangles, 10.9 M instanced.
- **Cameras:** `CAM_Wide` (70,330,150) looking south down the road; `CAM_Hero` at eye level in the clearing looking down the road.
- **Rebuild:** `/home/claude/mwtools/mw_bpy.sh build_savitri_forest.py -- <out_dir> [--no-render] [--samples N]`
  (writes `world_index.json` and `renders/SAV_Wide.jpg`, `renders/SAV_Hero.jpg`; saves `/mnt/project-files/megaworlds/savitri_forest/savitri_forest.blend`).
