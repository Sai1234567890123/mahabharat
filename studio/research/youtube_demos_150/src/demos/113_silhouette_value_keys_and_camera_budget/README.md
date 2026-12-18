Demonstrates Kenny Vo's visual-development habits (silhouettes in a few flat values first, detail suggested by repeating one shape, design only what the camera sees, a lens-literate brief) as two Blender helpers for the S1E01 sc01 colour keys, starting with S01 "hermitage dawn" and S03 "Brahma appears".

# 113 silhouette value keys and camera budget

## Files
- `value_silhouette_pass.py` renders each named layout camera in Workbench, every object flat, grey by depth band
  (foreground darkest, far lightest, sky lightest): a 2.35:1 underlay for painting the colour keys that
  `sc01/colour_script.md` asks for.
- `camera_detail_budget.py` lists hermitage meshes no `CAM_*` camera ever frames, ones seen only far, and ones seen close,
  so modelling and texturing time goes where the camera is.
- `key_session_plan.md` the working-day rule from the video (3-6 thumbnails before lunch, rendering after) and the lens
  words a director will use, applied to our six sc01 colour keys.

## Run on sai's PC
```
cd C:\Users\dharm\MahabharatBuild
set B="C:\Program Files\Blender Foundation\Blender 5.2\blender.exe"
%B% -b repo\world\hermitage\hermitage_set.blend -P youtube-study\demos\113_silhouette_value_keys_and_camera_budget\value_silhouette_pass.py ^
  -- --cams CAM_S01_hermitage_dawn,CAM_S03_brahma_appears,CAM_S08_writing_speed,CAM_S11_the_lamp --out keys\sc01\
%B% -b repo\world\hermitage\hermitage_set.blend -P youtube-study\demos\113_silhouette_value_keys_and_camera_budget\camera_detail_budget.py
```
Expected: four PNGs in `keys\sc01\` that look like the demo's early stage (flat grey hut, banyan and hills in 4 values,
light sky); open them in Krita as the bottom layer of each colour key. The budget prints three object lists; anything in
NEVER SEEN can stay blockout.

## Not done here
Not run (no Blender here). Object colour mode needs objects to render with their object colour (Workbench does this);
the script overwrites object colours in memory only and never saves.
