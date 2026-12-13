# L_Virata: the Matsya capital (NB3 World 17, MTS; episode s4e15_the_year_in_disguise)

- Origin (0,0) is the city centre; metres, Z up, Y north, kit fronts face -Y. Seed 1515.
- City: 840 x 740 m sandstone rampart (wall segments, bastions, 3 timber-galleried gatehouses: S, E, and the north
  cemetery-road gate at (-280,380) with a banyan beside the wall), ~1,000 lime-plaster/sandstone houses (7 variants:
  timber balconies, lattice screens, terracotta hipped roofs, courtyard houses), a stepped tank and a wrestling ground.
- Inner compound on a low hill: palace (60,180), council hall with king's seat, parasol and dice board (60,82), the girls'
  dancing hall with pyramid roof, lattice screens, bedstead and one lamp (210,222), royal kitchen with hearths, copper
  cauldrons, pots, sacks and woodpile (-88,222), women's quarters (60,290). Gold banners only (no fish standard).
- North: ash-dusty cemetery plain with the hero Sami tree (200,1080), wrapped bundle high in a fork, pyre platforms,
  under a 160 m rock peak (430,1420). Pastures with 32 zebu herds (1,830 cattle proxies), 9 hamlets with pens, fields S/W.
- 6 x 6 km displaced terrain (400 x 400, vertex-colour zones) in an Aravalli-like hill ring, plus painted ridges to 11 km.
- 10,869 instances of 39 shared kit meshes; 387k unique tris, 3.16M instanced tris (see world_index.json).
- Cameras: CAM_wide (establishing, SW high) and CAM_shami (hero tree under the peak). Renders in renders/.
- Rebuild: `/home/claude/mwtools/mw_bpy.sh build_virata.py -- /mnt/project-files/megaworlds/virata [--no-render] [--samples N]`
  (build ~12 s; two 960x540 16-spp CPU 1-thread renders ~2 min). Blend: /mnt/project-files/megaworlds/virata/virata.blend
