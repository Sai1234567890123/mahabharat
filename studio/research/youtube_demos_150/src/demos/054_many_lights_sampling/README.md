Demonstrates study 054's many-light sampling idea (pick lights by likely contribution, not uniformly) as a free Cycles test on our hermitage set, targeting S1E01 sc01 shot S11 (the_lamp) and the homa fire glow.

# 054 many lights sampling (from Josh's Channel, ReSTIR explainer)

ReSTIR's lesson for an artist: noise from many small lights is a *sampling* problem. Spend the budget on choosing
which light to test, not on more samples. Cycles has its own version (the light tree); this demo measures it on
our lamp shot, where a diya, the homa fire and scattered embers are many small emitters.

## Files
- `many_lights_test.py` Blender 5.x script. Adds N small warm point lights as embers around the homa kunda
  (0.0, 0.35, 0.0) plus the diya flame light, then renders `CAM_S11_the_lamp` four ways at 480x270:
  light tree off / on, each at 16 and 64 samples, denoiser off so noise is visible. Prints seconds per render and
  writes `many_lights_<tree>_<samples>.png`. Never saves the .blend.
- `lamp_fire_lighting_rules.md` the rules to adopt for fire and lamp lighting.

## Run on sai's PC
```
cd C:\Users\dharm\MahabharatBuild
"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b world\hermitage\hermitage_set.blend ^
  -P youtube-study\demos\054_many_lights_sampling\many_lights_test.py -- --embers 60 --out lights_test\s11
```
## What the result should look like
With the tree off at 16 samples the hut wall and Ganesha's board show coloured speckle from the embers; with the
tree on at 16 samples the speckle drops to roughly what tree-off gives at 64, for about the same time. If both look
the same, the embers are too weak to matter: delete them and use one emissive kunda plane instead (rule 2).
