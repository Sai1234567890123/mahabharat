# DVL: Dvaipayana lake and Samantapanchaka (s6e22 "The Mace")

- 6 x 6 km displaced terrain (300 x 300 grid, 20 m cells), origin at the plain's centre, Y north. Low ridges rise at 2.7-3.2 km and fade into dusk haze.
- Dvaipayana lake: an ellipse centred (-500, 700), 2.6 x 1.5 km, glassy slate water. 1,900 reed clumps and 650 white-lotus clusters ring the margin. The host's firm bank on the south shore holds about 108 parked chariots and 42 pennants.
- Sarasvati: a 60 m channel running east-west near y = -400, with 500 reed clumps on its banks and riparian sal and kadamba belts.
- Samantapanchaka duel ground at (300, -640) on the south bank: a 116 m disc of firm trampled earth, two rings of kings' seats (53 timber platforms with saffron canopies), and an opening toward the river behind it. Balarama's raised three-tier dais with a blue canopy and palmyra banner stands at the back (south).
- A single 30 m banyan stands alone on the open plain at (1500, -150). There are 140 broken chariots on the east field, about 2,800 trees and 1,500 grass tufts.
- 15 kit meshes, 7,698 linked-duplicate instances, 189k unique triangles, 5.49M instanced triangles.
- Cameras: `wide` (820, -1320, 85) looking NW over the duel ground, the river and the lake, 24 mm. `hero` (335, -880, 24) over Balarama's dais into the ring, 30 mm.
- Dusk: painted sky with the sun 9 degrees up in the WSW, and warm aerial haze from worldlib.
- Rebuild: `/home/claude/mwtools/mw_bpy.sh build_dvaipayana_lake.py -- <out_dir> [--no-render] [--samples N]`. The blend goes to /mnt/project-files/megaworlds/dvaipayana_lake/.
- Known: the renders predate a last fix, so in them the dais faces south (away from the ring). The script and blend now face it north. No stone shrine or causeway, per CANON_WARNINGS.
