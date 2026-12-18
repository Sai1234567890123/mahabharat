Demonstrates Alfie Vaughan's at-home studio VFX discipline (fixed folders, path-derived outputs, beauty + utility EXR passes, a fixed comp template and a fixed grade tree) as two Blender templates for our steps 10 and 11, first on S1E01 sc01 S02 (Vyasa close-up, altar firelight) and S11 (the lamp).

# 111 pass outputs and photography template

## Files
- `pass_outputs.py` turns on our passes (combined, depth, normal, emission, position, shadow, cryptomatte) and adds two
  File Output nodes whose paths come from the .blend's location: `../renders/<shot>/beauty/` (half-float EXR, DWAB)
  and `../renders/<shot>/utility/` (float EXR, ZIP). Film transparent for the comp.
- `photography_comp.py` the step 11 chain in a fixed order: unpremultiply, grade (blacks lifted toward the bible's blue,
  highs warmed toward gold), fog-glow from the emission pass added back, light anisotropic Kuwahara, premultiply,
  paper grain overlay at 6 %. Writes PNGs to `selects/`.
- `order_rules.md` the video's order and why each step sits where it does, mapped to our tools.

## Run on sai's PC
```
cd C:\Users\dharm\MahabharatBuild
set B="C:\Program Files\Blender Foundation\Blender 5.2\blender.exe"
%B% -b shots\S02\S02.blend -P youtube-study\demos\111_pass_outputs_and_photography_template\pass_outputs.py -- --shot S02 --render
%B% -b -P youtube-study\demos\111_pass_outputs_and_photography_template\photography_comp.py ^
  -- --beauty shots\renders\S02\beauty\S02_beauty_0001.exr --out selects\S02\S02_ --frames 1-120
```
(Shot folders as laid out by demo 121's `scaffold_shots.py`.) Expected: two EXR folders per shot, then PNG selects
with lifted blue-ish blacks, a soft glow round the altar fire and lamp, a faint painterly smoothing and fine grain.
Compare one frame against the step 3 key frame for S02 before running the whole range.

## Not done here
Not run (no Blender here). Compositor node names changed in Blender 5.x; the scripts try the 5.x node-group API first
and fall back to 4.x. No Nuke, Resolve or Dehancer (paid); the free equivalents are Blender's compositor and Resolve free.
