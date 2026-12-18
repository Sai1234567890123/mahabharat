Demonstrates the video's modular-character rigging rules (study 126) on our Rigify heroes: rigid ornaments on one bone, switchable outfit slots, and body masking under armour, targeting Arjuna for the teaser (A01, A06) and Dushmanta's hunt/court costumes for S1E01 sc02-sc03.

# 126 hero wardrobe

## Files
- `wardrobe.py` Blender 5.x script. Reads a JSON wardrobe and, on an opened hero .blend:
  1. **Rigid ornaments**: for each object in `rigid`, removes every vertex group except one DEF bone, sets that group to
     weight 1.0 on all vertices and makes sure an Armature modifier points to the rig (the video's "lock one group, delete
     the rest" trick, done by script).
  2. **Slots**: puts each outfit's objects in a collection `WARDROBE/<slot>/<outfit>` and adds an integer custom property
     `outfit_<slot>` on the rig; drivers on each object's `hide_viewport` and `hide_render` show only the chosen outfit.
  3. **Body masking**: for each outfit with `hides`, adds a Mask modifier (inverted) on the body using that vertex group,
     driven by the same slot property, so covered skin is hidden only while that outfit is on.
  4. **Holdables**: objects in `holdables` are bone-parented to the given hand bone.
- `wardrobe_arjuna.json` example for Arjuna (object names are guesses; the script prints any name it can't find).

## Run on sai's PC
```
cd C:\Users\dharm\MahabharatBuild
"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b studio\cast\arjuna\model\rig\arjuna_hero_v4.blend ^
  -P youtube-study\demos\126_hero_wardrobe\wardrobe.py -- --wardrobe youtube-study\demos\126_hero_wardrobe\wardrobe_arjuna.json ^
  --save studio\cast\arjuna\model\rig\arjuna_hero_v4_wardrobe.blend
```
It never overwrites the input .blend; `--save` writes a new file.

## What the result should look like
On the rig, custom properties `outfit_torso` (0 = armour, 1 = bare) and `outfit_head` (0 = crown, 1 = none). Changing
them in the N panel swaps the meshes; with the armour on, the chest skin under it is masked, so a fast A06 release shows no
skin poking through. Crown and earrings stay rigid to `DEF-spine.006`. Not tested here (no Blender in this container).
