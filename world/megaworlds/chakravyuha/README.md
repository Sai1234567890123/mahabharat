# The Chakravyuha (wheel formation) on Kurukshetra

Set for S6E19 "The Wheel Formation" (PLAN-070), reused in S6E20 (night battle). Procedural, Blender 5.3 bpy, no external assets.

- **What is in it:** a circular array about 1.54 km across on a 4.4 x 4.4 km flat Kurukshetra plain (1-3 m swells, as in `world/kurukshetra/`). Outside in: a shield wall with spear hedge, two rows of chariots (4-horse teams, dhvaja banners), war elephants (procedural proxies with caparison, howdah, canopy, banner), three rows of cavalry horses with pennoned lances, and so on in four mixed bands; then the open inner ring of trodden dust (r 120-250 m) and Duryodhana's car under a white umbrella at the centre, ringed by three cars, eight tall standards, a car ring, an elephant ring and a shield wall.
- **West gate:** one gap through every ring at -X, a funnel of red-bannered cars and red shield walls (the princes in red), drum carts, Drona's gold car with two tall standards at the head outside, Jayadratha's blue-bannered car and thirty gold cars just inside.
- **No human figures:** troops are shown only as banners, standards, shields and spears. Ring count and geometry are our design; Ganguli (B07 5326-5353) gives positions only. See `research.md`.
- **Layout origin:** array centre at (0,0), Y north, Z up, metres, kit fronts face -Y. To place it on the main Kurukshetra layout, put it on the Kaurava half (+Y there).
- **Numbers:** 11,175 instances of 34 kit meshes (linked duplicates), 114k unique triangles, 5.44M instanced triangles. Details in `world_index.json`.
- **Cameras:** `AerialWide` (high from the south-west, the whole wheel and gate) and `WestGate` (eye level 3.8 m in the gate approach, looking east down the red funnel). Renders are in `renders/`.
- **Rebuild:** `/home/claude/mwtools/mw_bpy.sh build_chakravyuha.py -- /mnt/project-files/megaworlds/chakravyuha [--no-render] [--samples 16]` (build about 1 s, both renders about 70 s at 960x540, 16 samples, 1 thread). The .blend is saved to `/mnt/project-files/megaworlds/chakravyuha/chakravyuha.blend`.
- **Known limits:** in the aerial, units are 1-2 px each, so the rings read as texture bands; grass patches on the plain are flat-shaded face blocks; dust patches in the gate approach read as dark dents at eye level. No night lights yet (S6E20 needs the lamp rig on top).
