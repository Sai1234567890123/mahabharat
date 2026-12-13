# L_Cosmic: Amaravati and the road of star-worlds (NB3 World 21 CSM, S4E11 sc15)

- **Road of star-worlds (Suravithi):** a 10.2 km glowing ribbon from (0,-5200, 914 m) curving north and down to the
  south gate, lined with 1,800 floating lamp-orbs; 240 floating island-worlds (rock undersides, glowing cloud rims,
  each with a pavilion, a blazing orb, wish-trees or crystal spires), 2,600 far star-worlds out to 30 km.
- **Amaravati:** a 3.4 km lumpy cloud platform centred at (0, 6000, 0) over a 60 km cloud sea; white marble wall with
  gold coping (R 1,150 m) with domed towers and four gateways; four gold-edged avenues; about 630 white-and-gold
  palaces and domed pavilions (four kit kinds) in rings; the 190 m Vaijayanta palace at the centre.
- **Nandana gardens:** the south sector, 1,500 kalpa / parijata / flowering trees round nine lotus pools.
- **Indra's seat:** marble terrace on the south avenue at (0, 5520), gold seat under a white umbrella with a golden staff.
- **Celestial cars:** 525 empty gold vimanas along the road and above the city. No figures, no Airavata (character asset).
- Light: no sun or moon in view (Ganguli: the region shines by its own light); painted indigo-to-gold sky with procedural
  stars and nebula, emissive pieces (excluded from light sampling), one hidden soft key light, distance haze.
- Numbers, triangle counts and render times: `world_index.json`. Kit: one shared mesh per piece, linked duplicates.
- Cameras: `Establishing_wide` (26 mm, 950 m up beside the road 4.6 km south of the city, looking north) and `Indra_seat_hero`
  (30 mm, 52 m in front of the seat, Vaijayanta behind).
- Rebuild: `/home/claude/mwtools/mw_bpy.sh world/megaworlds/amaravati/build_amaravati.py -- world/megaworlds/amaravati [--no-render] [--samples N]`;
  the .blend goes to `/mnt/project-files/megaworlds/amaravati/amaravati.blend`. Sources: `research.md`.
- Render: 16 samples, CPU 1 thread, AgX, exposure -0.35; 56 s (wide) and 86 s (hero); build about 2 s plus save.
