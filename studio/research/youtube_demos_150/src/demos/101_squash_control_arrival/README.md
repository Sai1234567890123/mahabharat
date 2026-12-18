Demonstrates SharpWind's bouncing-ball rules (squash on a parent control pivoted at the contact point, vector keys at impact, eased settle) as an "arrival pop" for S1E01 sc01 S06 (Ganesha appears before Vyasa and sits ready to write), plus a rotation-mode check for flip shots.

# 101 squash control arrival

## Files
- `arrival_pop.py` Blender 5.x. Creates `D101_ArrivalCtrl`, an empty at the floor contact point of the target object
  (bounding-box bottom centre), parents the target to it, and keys a 16-frame arrival on twos: scale 0 to a tall
  stretch (0.8, 0.8, 1.25) at frame 5, squash (1.15, 1.15, 0.82) at frame 7 on ones (the impact), overshoot at 11,
  settle at 15. Volume is kept with X/Y = 1/sqrt(Z). Impact keys are vector, the settle is auto-clamped. Works on the
  stand-in until Ganesha's model exists; on a real character use it for the light-burst prop, not the body.
- `rotation_mode_check.py` Blender 5.x. Lists every pose bone still in quaternion and, with `--to-euler XYZ`, switches
  the listed bones (video 22:03, flips break in quaternion). Run before blocking any roll or flip.

## Run on sai's PC
```
cd C:\Users\dharm\MahabharatBuild
set B="C:\Program Files\Blender Foundation\Blender 5.2\blender.exe"
%B% -b repo\world\hermitage\hermitage_set.blend -P youtube-study\demos\101_squash_control_arrival\arrival_pop.py ^
  -- --target Ganesha_Standin --start 745 --render CAM_S06_ganesha_arrives --save hermitage_s06_arrival.blend
%B% -b repo\studio\cast\arjuna\model\rig\arjuna_hero_v4.blend -P youtube-study\demos\101_squash_control_arrival\rotation_mode_check.py
```
Expected: at the S06 start frame the stand-in shoots up from the seat, squashes on frame 7 of the move, overshoots and
settles by frame 15 with its base never leaving the seat. `--target` defaults to the active object; if
`Ganesha_Standin` is not in the set, pass any mesh name. `--start` is the S06 in-point (0:31 at 24 fps = frame 745).

## Not done here
Not run (no Blender here). No Graph Pilot (paid add-on); handle types are set by script.
