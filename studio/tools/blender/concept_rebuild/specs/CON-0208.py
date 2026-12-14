"""CON-0208 Vintage anamorphic widescreen establishing shot: steel-slate armored pavilion with hard directional teal-amber light."""
import math
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Anamorphic Armored Pavilion & Directional Light"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Steel slate-blue armored hangar/pavilion structure and trusses", src="description / palette", tags=["hangar"], min=0.25),
    dict(item="Weathered tan-olive heavy armored war-chariot hulls inside bay", src="lighting / palette", tags=["vehicles"], min=0.06),
    dict(item="Commander and crew silhouettes standing on wet reflective floor", src="description / style", tags=["crew"], min=0.03),
    dict(item="Warm tungsten-amber interior accent lamps cutting dark shadows", src="lighting / palette", tags=["lamps"], min=0.004),
    dict(item="Wet asphalt-charcoal floor catching specular light reflections", src="lighting / palette", tags=["floor"], min=0.18, where="bottom"),
    dict(item="Low eye-level anamorphic tracking shot with shallow focus", src="camera", cam=dict(lens_max=42, z_max=1.5, dof=True)),
    dict(item="Hard directional key/backlight and crushed shadows avoiding flat exposure", src="lighting / style", visual=True),
]
VISUAL = {6: "pass: hard cool backlight from the far bay entrance throws a long specular streak on the wet floor and rims the chariots and crew, warm amber wall lamps cut deep crushed shadows; contrast is strong, not flat"}


def build(k):
    import bpy
    import _agent3
    k.render_setup(samples=20, style="photoreal", exposure=-0.15)
    k.world_sky(zenith=(0.06, 0.11, 0.16), horizon=(0.24, 0.34, 0.42), ground=(0.02, 0.03, 0.04), strength=0.7)

    # Wet reflective charcoal floor + steel slate-blue pavilion/hangar bay
    wet_floor = k.mat_noise("wet_asphalt", (0.025, 0.028, 0.035), (0.06, 0.065, 0.075), scale=2.0, rough=0.14, bump=0.15)
    steel_m = k.mat_noise("slate_steel", (0.06, 0.09, 0.13), (0.12, 0.16, 0.22), scale=1.5, rough=0.45, metal=0.75, bump=0.2)
    k.tag(k.plane("bay_floor", 60, 80, (0, 20, 0), wet_floor), "floor")

    h_objs = [
        k.box("wall_L", (0.8, 48, 10), (-9.0, 14, 5.0), steel_m),
        k.box("wall_R", (0.8, 48, 10), (9.0, 14, 5.0), steel_m),
        k.box("roof_slab", (20, 48, 0.8), (0, 14, 9.6), steel_m),
    ]
    for y in (-1.0, 5.0, 11.0, 17.0, 23.0):
        h_objs.append(k.box(f"truss_{y}", (18, 0.55, 0.85), (0, y, 8.8), steel_m))
        for side in (-1, 1):
            h_objs.append(k.box(f"rib_{side}_{y}", (0.7, 0.6, 9.0), (side * 8.4, y, 4.5), steel_m))
    for o in h_objs:
        k.tag(o, "hangar")

    # Weathered tan/olive heavy war-chariot hulls & structures in the bay
    olive_m = k.mat_noise("weathered_olive", (0.18, 0.19, 0.14), (0.28, 0.27, 0.20), scale=2.5, rough=0.52, metal=0.55, bump=0.25)
    for cx, cy, f in ((-3.8, 7.5, -25), (3.8, 9.5, 22), (-4.2, 16.5, -10)):
        v = k.kit("krk_rank_chariot", (cx, cy, 0.0), face=f, scale=1.25, m=olive_m)
        k.tag(v, "vehicles")

    # Commander & crew silhouettes in hard directional light
    kar = k.hero("karna", (-1.35, 3.5, 0.0), face=-42, pose_name="stand", tag_name="crew")
    kar.key_all(bpy.context.scene.frame_current)
    bpy.context.view_layer.update()
    _agent3.no_hero_subsurf()
    for sx, sy, sf in ((1.6, 5.2, 25), (2.4, 6.0, 15)):
        k.tag(k.kit("krk_pandava_archer", (sx, sy, 0.0), face=sf, scale=1.0), "crew")

    # Warm tungsten/amber interior accent lamps + humid misty light shafts
    lamp_m = k.emission("tungsten_lamp", (1.0, 0.62, 0.22), 14.0)
    for i, (lx, ly, lz) in enumerate(((-8.2, 4.0, 3.6), (8.2, 6.0, 3.6), (-8.2, 12.0, 3.6), (8.2, 14.0, 3.6), (0.0, 10.0, 8.2))):
        lm = k.box(f"lamp_{i}", (0.3, 1.8, 0.55), (lx, ly, lz), lamp_m)
        lm.visible_shadow = False
        k.tag(lm, "lamps")
        k.light("POINT", (lx * 0.85, ly, lz - 0.2), color=(1.0, 0.62, 0.22), energy=420, size=0.3)

    # Hard directional cool daylight from open far bay entrance
    k.light("SPOT", (0.0, 32.0, 5.5), color=(0.58, 0.78, 1.0), energy=18000, size=0.45, target=(0.0, 3.0, 1.0), spot=48, blend=0.2)
    k.light("SPOT", (-6.0, 2.0, 4.2), color=(1.0, 0.62, 0.24), energy=1600, size=0.35, target=(-1.35, 3.5, 1.4), spot=38, blend=0.25)

    k.camera((0.4, -5.5, 1.15), (-0.2, 8.0, 1.7), lens=35, dof_target=(-1.35, 3.5, 1.5), fstop=2.2)
    k.post(mist=(10, 55, (0.16, 0.22, 0.28), 0.45), bloom=0.55, bloom_threshold=0.85, contrast=14, saturation=0.88, vignette=0.35)
