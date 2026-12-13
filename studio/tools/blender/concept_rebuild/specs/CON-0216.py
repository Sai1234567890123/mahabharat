"""CON-0216 Epic cosmic scale: Suryadev's single-wheel golden chariot and white steeds against giant curved Sun horizon."""
import math
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Suryadev Single-Wheel Chariot & Solar Horizon"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Suryadev's golden single-wheel chariot and charioteer surging across sun", src="description / assets", tags=["chariot"], min=0.025),
    dict(item="Team of crisp white steeds pulling diagonally upward", src="description / lighting_plan", tags=["steeds"], min=0.02),
    dict(item="Giant curved molten horizon of the Sun filling lower sky", src="description / lighting_plan", tags=["sun_horizon"], min=0.25, where="bottom"),
    dict(item="Erupting solar prominences and fiery ember/dust trail", src="camera_plan / style", tags=["embers"], min=0.008),
    dict(item="Canted low-to-high diagonal wide cosmic tracking framing", src="camera_plan", cam=dict(lens_max=30)),
    dict(item="Incandescent molten solar rim glow contrasting against deep void black space", src="lighting_plan", visual=True),
    dict(item="Photorealistic epic cosmic CGI with churning solar plasma and white horses", src="style / palette", visual=True),
]
VISUAL = {5: "pending: ready for L4 render", 6: "pending: ready for L4 render"}


def build(k):
    import bpy
    import _agent3
    k.render_setup(samples=20, style="3d", exposure=-0.2)
    k.world_sky(zenith=(0.004, 0.004, 0.008), horizon=(0.03, 0.012, 0.008), ground=(0.02, 0.008, 0.002),
                strength=0.45, stars=3.0, star_color=(0.9, 0.92, 1.0))

    # Giant curved Sun horizon sphere surging below/behind
    sun_m = k.mat_noise("solar_plasma", (1.0, 0.36, 0.04), (1.0, 0.88, 0.38), scale=0.22, rough=0.4,
                        emit=(1.0, 0.52, 0.10), emit_strength=4.5)
    sun_sphere = k.sphere("sun_horizon", 62.0, (0.0, 32.0, -58.5), sun_m, seg=48)
    k.tag(sun_sphere, "sun_horizon")

    # Suryadev's golden single-wheel chariot + prominent glowing spoked wheel + Surya rider
    gold_ch = k.mat("surya_gold", (0.95, 0.68, 0.14), rough=0.22, metal=0.95)
    ch = k.kit("krk_rank_chariot", (0.6, 5.5, 2.2), face=128, scale=0.95, m=gold_ch)
    ch.rotation_euler = (math.radians(-10), math.radians(-12), math.radians(128))
    single_wheel = k.wheel((0.65, 5.15, 2.25), r=1.15, spokes=12, m=gold_ch, rim_m=gold_ch, face=128, name="surya_wheel")
    surya = k.hero("karna", (0.75, 5.8, 2.55), face=128, pose_name="arms_raised", scale=0.95, tag_name="chariot")
    surya.key_all(bpy.context.scene.frame_current)
    bpy.context.view_layer.update()
    _agent3.no_hero_subsurf()
    for o in (ch, single_wheel):
        k.tag(o, "chariot")

    # Team of crisp white steeds pulling diagonally forward-left
    white_horse = k.mat("white_steeds", (0.96, 0.96, 0.98), rough=0.35, spec=0.7)
    team = k.kit("krk_horse_white", (-1.55, 3.6, 2.35), face=128, scale=1.0, m=white_horse)
    team.rotation_euler = (math.radians(-12), math.radians(-10), math.radians(128))
    k.tag(team, "steeds")
    for hx, hy, hz in ((-2.1, 3.9, 2.45), (-1.1, 3.1, 2.25)):
        h_extra = k.kit("krk_horse_white", (hx, hy, hz), face=128, scale=0.95, m=white_horse)
        h_extra.rotation_euler = (math.radians(-12), math.radians(-10), math.radians(128))
        k.tag(h_extra, "steeds")

    # Erupting solar prominence arcs & fiery ember trail
    prom_m = k.glow_falloff("prominence", (1.0, 0.45, 0.08), 10.0, 1.4)
    p1 = k.smear((-6.5, 16.0, 2.5), 4.2, -10, 145, width=0.65, color=(1.0, 0.48, 0.10), strength=9.0,
                 plane_rot=(82, 15, 0), name="prom1")
    p2 = k.smear((7.5, 18.0, 1.8), 3.8, 35, 185, width=0.55, color=(1.0, 0.62, 0.14), strength=9.0,
                 plane_rot=(82, -15, 0), name="prom2")
    em = k.motes((0.0, 5.0, 2.5), (5.0, 3.5, 2.0), n=160, r=(0.015, 0.045), color=(1.0, 0.72, 0.22), strength=14.0, seed=16, name="solar_embers")
    for o in (p1, p2, em):
        o.visible_shadow = False
        k.tag(o, "embers")

    # Intense molten solar under-lighting + rim glow
    k.light("AREA", (0.0, 8.0, -2.0), color=(1.0, 0.62, 0.18), energy=14000, size=10.0, target=(0.0, 5.0, 3.5))
    k.light("SPOT", (-3.5, 10.0, 5.5), color=(1.0, 0.82, 0.42), energy=5000, size=1.5, target=(-0.5, 4.5, 2.8), spot=55)

    k.camera((3.8, -4.5, 0.85), (-0.5, 7.0, 3.2), lens=24, roll=10)
    k.post(mist=(20, 120, (0.92, 0.42, 0.08), 0.35), bloom=0.85, bloom_threshold=0.78, contrast=12, vignette=0.35)
