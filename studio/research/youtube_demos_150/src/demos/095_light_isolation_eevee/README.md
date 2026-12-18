Demonstrates Blender Guru's lighting method (sun key cut by off-screen blockers, far cool sky fill, bounce, each light judged alone, then EEVEE shadow steps, a baked light probe volume and DOF) on the hermitage set for S1E01 sc01 S01, S02 and S06.

# 095 light isolation + EEVEE finals (from study 095)

## Files
- `light_audit.py` Blender 5.x. For each chosen `CAM_S*` camera, renders the shot once per light with all other
  lights (and the world) off, plus a "beauty" still: `audit/<cam>/<light>.png`. Small (640x360, low samples).
  This is the video's "work in isolation" tip as a review sheet.
- `eevee_finals.py` Blender 5.x. Adds two off-screen blocker planes (`D095_Blocker_*`, shadow only, invisible
  to camera) between the sun and the set, a light probe volume around the hut and altar (baked), sets EEVEE
  shadow rays/steps, and turns on DOF with a focus object per camera from `dof_targets.json`.
- `dof_targets.json` focus object and f-stop per shot (edit names to match the set).

## Run on sai's PC
```
cd C:\Users\dharm\MahabharatBuild
set B="C:\Program Files\Blender Foundation\Blender 5.2\blender.exe"
%B% -b repo\world\hermitage\hermitage_set.blend -P youtube-study\demos\095_light_isolation_eevee\light_audit.py -- --cams CAM_S01_hermitage_dawn,CAM_S02_vyasa_cu --out audit
%B% -b repo\world\hermitage\hermitage_set.blend -P youtube-study\demos\095_light_isolation_eevee\eevee_finals.py -- --steps 12 --save hermitage_finals_test.blend
```
Expected: `audit/CAM_S02_vyasa_cu/` holds `Sun_DawnGoldRim.png` (gold rim only), `Fill_BlueDawnSky.png` (soft blue
everywhere), `Key_HomaFire.png`, `Key_DiyaFlame.png`, `beauty.png`. If a light adds nothing to a shot, cut it there.
In `hermitage_finals_test.blend`, S02 shows the sun broken into two slivers across Vyasa's seat, shadows are
cleaner, and the background banyan is soft.

## Notes
EEVEE settings names follow Blender 4.2+ (`scene.eevee.shadow_ray_count`, `shadow_step_count`); the script
checks with `hasattr` and prints what it could not set. Not run here (no Blender in this container).
See also study 099 (reusable light systems, leaf gobo key) for the same set.
