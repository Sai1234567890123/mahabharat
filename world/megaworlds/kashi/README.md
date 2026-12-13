# KSH: Kashi and its swayamvara hall (S1E03)

Procedural Blender 5.3 world for sc02-sc04 of `s1e03_three_princesses_three_sons`: the city of Kashi on the high western
bank of a Ganga crescent, the king's palace, the open-sided swayamvara enclosure, and the royal road Bhishma takes with
the three princesses in his single chariot.

- Layout: origin at the middle of the crescent; river centreline `x = 250 - 300*(1-(y/2200)^2)`, 560 m wide, east of the
  city; west bank rises 18 m over 45 m (brick ghats fit it exactly). Hall at the bank top on y=0, palace 265 m north, royal
  road due west to the twin-tower gate in the rampart 1.1 km inland; city front about 3 km along the river.
- Kit (30 pieces, one shared mesh each): 3 house types (brick plinth, lime plaster, timber balconies, thatched barrel/hip
  roofs), mud hut, sal/banyan/mango/palmyra trees, kans grass, ghat, rampart segment, tower, gate, 2 boats, 2 chariots
  (Bhishma's with a gold palmyra emblem, no horses modelled), 3 parasol thrones, 3 banners, bronze lamp pillar, hall, palace,
  terrain, water, skirt plane, far ridge ring. No stone temples, no figures (canon note).
- Numbers: see `world_index.json` (about 10,400 instances, 0.23 M unique / 5.1 M instanced triangles, 5 x 5 km terrain,
  40 km skirt, ridges 7-16 km out). Seed 1103.
- Cameras: `wide` (aerial from the south-east over the far bank, along the crescent) and `hero` (over the river at the hall
  and palace front). Renders in `renders/KSH_wide.jpg`, `renders/KSH_hero.jpg`.
- Rebuild: `/home/claude/mwtools/mw_bpy.sh world/megaworlds/kashi/build_kashi.py -- world/megaworlds/kashi [--no-render] [--samples N]`
  (imports `world/cities/worldlib.py`; saves `/mnt/project-files/megaworlds/kashi/kashi.blend`).
- Not modelled: moat, Varuna/Assi stream mouths, incense smoke, garland festoons, horses.
