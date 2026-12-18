Demonstrates the video's "colour map -> derived normal/roughness/emission maps + pose-reference feedback loop" on our hero rigs, for the S1E01 Vyasa and Ganesha models that do not exist yet (sc01 S02, S06, S09) and the Arjuna v4 rig as the test case.

# 096 parts to rig (from study 096, Stefan 3D AI "From Idea to Game in ONE Day")

The video makes one character in a day: split the concept into part images, generate each part in 3D with good
UVs, assemble in Blender, let an agent derive the extra texture maps from the colour map, auto-rig, then animate
with an agent that reads saved "pose references" instead of verbal corrections. Three pieces transfer to us for free.

## Files
- `parts_sheet.md` the part split for Vyasa and Ganesha (one TRELLIS.2 input image per part), with the four
  density targets to try per part.
- `colour_to_maps.py` Blender 5.x script. For every material whose Base Color is an image, it adds a derived
  bump/normal chain (colour -> grey -> Bump), a roughness curve from the same luminance, and an optional emission
  mask by hue (for Ganesha's gold ornaments or Agni's embers). No new image files, nothing paid; bake later if needed.
- `pose_ref.py` Blender 5.x add-on/script. Adds a sidebar button "Save pose ref" that writes the active armature's
  pose at the current frame to `pose_refs/<action>_<frame>.json` (bone name -> rotation), so a review note to
  Claude can say "match pose_refs/bow_draw_0012.json" instead of describing an arm angle in words.

## Run on sai's PC
```
cd C:\Users\dharm\MahabharatBuild
"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b studio\cast\arjuna\model\rig\arjuna_hero_v4.blend ^
  -P youtube-study\demos\096_parts_to_rig\colour_to_maps.py -- --strength 0.35 --save arjuna_v4_maps_test.blend
```
Open `arjuna_v4_maps_test.blend`: each textured material now has nodes labelled `D096_*`. Expected look: the
cloth and leather pick up shallow relief and duller roughness in the creases; metal stays smoother. If the faces
look pitted, drop `--strength` to 0.15 (our painted look wants soft relief, not PBR grit). `--emit-hue 0.11`
makes gold-yellow areas glow slightly (try on Agni or the S11 fire-light pass, not on skin).

Pose refs: open any shot .blend in the UI, `Scripting > Open > pose_ref.py > Run`, then N panel > D096 tab.

## Not done here
No Tripo, Mixamo or paid image API calls. Part images for Vyasa/Ganesha must follow the passports and the bible
(no film/TV likeness). Our rigs come from `hero_rig.py`, so Mixamo is only a fallback for crowd extras.
