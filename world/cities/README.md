# Mahabharat cities (Blender + Unreal)

Procedural builds of the cities shown in `world/concepts/concepts_150`, each matched to its top concept.

| World | Concept | Unreal level |
|---|---|---|
| Dwaraka | 31, ocean citadel at noon | `/Game/Cities/Dwaraka/L_Dwaraka` |
| Indraprastha | 68, terraced gardens at sunset | `/Game/Cities/Indraprastha/L_Indraprastha` |
| Vrindavan | 57, Manasi Ganga shrines at dawn | `/Game/Cities/Vrindavan/L_Vrindavan` |

1. `blender -b --factory-startup -P build_city.py -- <world> C:\Users\dharm\MahabharatBuild\<world> [samples] [pct]`
   builds the scene, saves the .blend, exports one FBX per kit piece plus `manifest.json`, `layout.json`, `scene.json`, and renders `<World>_check.png` (samples 0 skips the render).
2. In the Unreal editor, run `ue_assemble_cities.py` (env `MB_WORLDS=dwaraka,...`). It imports the kit with Nanite, places instanced actors, and adds sun, sky, fog, post process and the check camera. Re-running replaces only `CITY_` actors.
3. `checks/` holds the Blender and Unreal check images.

`worldlib.py` holds the reusable pieces: shikhara, gopuram, fort wall, bastion, torana, column, dome, house, tree, terrain, painted sky and distance haze. Add a builder function to `build_city.py` for each new world.

4. `ue_place_heroes.py` (run in Unreal after step 2) dresses each level with the TRELLIS hero models already in `/Game/Hastinapur/Trellis` (towers, Garuda, Hanuman, boats, chariots, horses, elephants, pavilions, fountains, lamp pillars, stalls). Labels start `CITY_<world>_HERO_`.
