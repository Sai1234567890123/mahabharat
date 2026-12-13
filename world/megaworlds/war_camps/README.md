# CMP: the Kurukshetra war camps (NB3 World 19)

Episodes: S5E18 bed of arrows, S6E19 wheel formation, S6E21 Anjalika, S7E23 night raid.

- **Layout** (metres, Z up, Y north, origin at the centre of the plain): the Pandava camp is a 1.6 x 1.0 km stockade (x -800..800, y -1200..-200) on the Hiranwati, which meanders past at x about 1150. It has four timber gate arches, and the north gate faces the battlefield. The Kaurava camp lies across the plain (x -750..750, y 1150..1950), with Duryodhana's red war tent at (0, 1230). The bed of arrows, with its torch ring, is between the camps at (320, 420).
- **Pandava camp**: about 15k ridge tents (about 38% lit, translucent cloth with an inner glow), cross avenues lined with torches, supply heaps, cooking fires. A north-of-centre royal compound holds the row of five royal tents, Dhrishtadyumna's larger tent (with a low bed), council tents and a ring of 40 torches. Chariot parks and horse lines are on the east side and elephant stalls on the west. The burned zone (SW quarter, x < -430, y < -880) has blackened tent and pavilion frames, ash patches and rows of empty reed mats.
- **Numbers**: 23,460 linked-duplicate instances of 30 kit pieces; 167k unique triangles and 4.4M instanced triangles. The terrain is 7 km square with a capped rim and a ring of painted ridge cards at about 3.3 km.
- **Cameras**: `Cam_wide` (1500,-2000,260) looks north-west over both camps. `Cam_hero` (-380,-1300,34) looks over the south stockade into the burned zone, with lit tents beside it.
- **Look**: dusk with the sun just below the western horizon, a violet-blue zenith, and haze in the CMP palette.
- **Rebuild**: `/home/claude/mwtools/mw_bpy.sh build_war_camps.py -- <out_dir> [--no-render] [--samples N]`. The .blend is saved to `/mnt/project-files/megaworlds/war_camps/war_camps.blend`.
- **Known issue**: the two renders in `renders/` came from the previous script version, whose rim term was uncapped. They show a false giant peak on the horizon. The script and the .blend now carry the fix but have not been re-rendered, because of the two-render limit.
