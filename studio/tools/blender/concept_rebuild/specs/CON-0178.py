"""CON-0178 Chalk-faced blue orb (LOOK): tight close-up of a stylized slate-cerulean orb/head prop (a Krishna-blue
divine 'mascot' head with a small peacock feather) carrying a crisp chalk-white hand-drawn face (o = o) and brushstroke
surface texture, a white-cyan smear flare whipping around it, sitting on a matte grey Blender viewport-clay plinth and
floor below, teal/sage painted backdrop; soft diffuse daylight key + rim; NPR look approximated with Cycles + kuwahara
brush + ink outline (no real Torn Outline / BOIL nodes, no halftone)."""
import math
import pathlib
import random
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Chalk-Faced Blue Orb: NPR Look Test"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Stylized slate-cerulean orb/head prop filling the close-up", src="original_shot_description", tags=["orb"], min=0.15),
    dict(item="Crisp chalk-white hand-drawn face (o = o)", src="original_shot_description / lighting", tags=["face"], min=0.004),
    dict(item="Smear-flare motion streak around the orb", src="vfx_requirements (Smear Flares)", tags=["smear"], min=0.01),
    dict(item="Matte grey viewport-clay plinth and floor below", src="palette (viewport clay below)", tags=["clay"], min=0.08),
    dict(item="Textured teal/sage painted backdrop", src="palette", tags=["backdrop"], min=0.15),
    dict(item="Tight close-up framing", src="camera_plan", cam=dict(lens_min=45)),
    dict(item="Soft diffuse daylight key/rim, bright chalk-white facial details", src="lighting_plan", visual=True),
    dict(item="Slate-cerulean, teal/sage shading, chalk-white, matte grey clay; tactile brush/ink NPR look", src="palette / style", visual=True),
]
VISUAL = {6: "pass: soft diffuse daylight with a cool rim on the orb's right side and soft shadow under the plinth; chalk-white o = o face reads crisply",
          7: "partial: slate-cerulean brushy orb, teal/sage mottled backdrop, chalk white, grey clay plinth/floor, ink outline; floor reads light grey rather than matte viewport clay, no halftone/crosshatch, torn outline and line-boil only approximated by ink + kuwahara, no rain sim"}
CAM = (0.35, -4.6, 0.95)


def build(k):
    rnd = random.Random(8)
    k.render_setup(samples=20, style="painterly", exposure=-0.4)
    k.world_sky(zenith=(0.55, 0.65, 0.7), horizon=(0.75, 0.8, 0.78), ground=(0.4, 0.4, 0.4), strength=0.5)
    k.sun(azimuth=-40, elevation=50, color=(1.0, 0.97, 0.92), strength=1.6, angle=8)
    k.light("AREA", (1.5, 2.0, 2.2), color=(0.85, 0.95, 1.0), energy=300, size=2, target=(0, 0, 0.8))     # cool rim
    k.light("AREA", (-2.5, -3.0, 2.0), color=(1.0, 0.98, 0.95), energy=250, size=3, target=(0, 0, 0.8))  # soft key
    # matte grey viewport clay floor + plinth
    clay = k.mat("viewport_clay", (0.2, 0.2, 0.21), 0.9, spec=0.2)
    k.tag(k.plane("clay_floor", 20, 20, (0, 2, 0), clay), "clay")
    k.tag(k.cyl("clay_plinth", 0.42, 0.25, (0, 0, 0.125), clay, seg=32), "clay")
    # painted teal / sage backdrop
    wall = k.mat_noise("teal_wall", (0.06, 0.18, 0.19), (0.2, 0.32, 0.27), scale=2.5, rough=0.95, bump=0.5, detail=8)
    k.tag(k.plane("backdrop", 14, 6, (0, 3.0, 3.0), wall, rot=(90, 0, 0)), "backdrop")
    # the orb head: brushstroke slate-cerulean with teal shading
    blue = k.mat_noise("orb_brush", (0.03, 0.1, 0.26), (0.1, 0.3, 0.42), scale=7, rough=0.75, bump=0.7, detail=10)
    R, C = 0.55, (0.0, 0.0, 0.8)
    k.tag(k.sphere("orb", R, C, blue, seg=48), "orb")
    # peacock feather tuck (Krishna-blue mascot head)
    green = k.mat("feather", (0.05, 0.4, 0.3), 0.6)
    k.tag(k.ribbon("feather", [(0.25, 0.05, 1.15), (0.38, 0.08, 1.38), (0.45, 0.1, 1.55)], [0.04, 0.12, 0.05], green,
                   up=(0, -1, 0)), "orb")
    k.tag(k.disc("feather_eye", 0.045, (0.39, 0.05, 1.42), k.emission("feather_eye_m", (0.1, 0.3, 0.9), 2), rot=(90, 0, 25)), "orb")
    # chalk face o = o
    chalk = k.mat("chalk", (0.97, 0.97, 0.95), 0.9, emit=(1, 1, 1), emit_strength=1.2)
    F = []
    for sx in (-1, 1):
        x, z = sx * 0.19, 0.09
        y = -math.sqrt(R * R - x * x - z * z) - 0.012
        o = k.torus(f"eye{sx}", 0.075, 0.016, (x, y, C[2] + z), chalk, rot=(90, 0, sx * 22), seg=32, minor=6)
        F.append(o)
    for i, z in enumerate((0.0, -0.06)):
        y = -math.sqrt(R * R - z * z) - 0.01
        F.append(k.box(f"eq{i}", (0.13, 0.02, 0.022), (0.0, y, C[2] + z), chalk))
    for o in F:
        k.tag(o, "face")
    # smear flares: white-cyan crescents whipping around the orb
    S = [k.smear((0, -0.15, 0.75), 0.72, 195, 345, width=0.16, color=(0.85, 0.97, 1.0), strength=8, plane_rot=(90, 0, 0), name="smear1"),
         k.smear((0, -0.2, 0.78), 0.86, 20, 120, width=0.08, color=(0.7, 0.95, 1.0), strength=6, plane_rot=(90, 0, 0), name="smear2")]
    for o in S:
        k.tag(o, "smear")
    k.camera(CAM, (0.0, 0.0, 0.72), lens=55)
    k.post(bloom=0.4, bloom_threshold=0.9, kuwahara=4, ink=1.0, grain=0.04, vignette=0.2, saturation=1.2, contrast=6)
