Demonstrates study 118's "plain white 3D-render base animation library, restyle later" idea as a free Blender clay pass for our layout shots (first target: S1E01 sc01 S06 Ganesha arrives; also the teaser bow draw).

# 118 clay base library (from Atomic Gains, "This Seedance 2.5 Technique is Incredible!")

The video makes white, low-detail "3D render" clips (with a prompt, not Blender) and then restyles them with
Seedance 2.5 Edit using image references. AI video is rejected for our series (Nov 2026), so the transferable
part is the library: a set of white clay renders of our own layout motion, kept with a small card, reused as
paintover bases (step 3), colour-script frames and timing reference.

## Files
- `clay_base_pass.py`: material override to one white matte, grey world, 480x270 EEVEE at 8 samples, writes
  frames and a json card into `clay_library/<name>/`.
- `motion_library.md`: the first five base animations to keep.

## Run on sai's PC
```
blender -b C:\Users\dharm\MahabharatBuild\hermitage\hermitage_set.blend -P clay_base_pass.py -- --name S06 --camera CAM_S06_ganesha_arrives --frames 1-144
```
Expect a white-on-grey sequence where the altar, mats and stand-ins read only by form and the dawn key light.
Not run here (no Blender in this container).
