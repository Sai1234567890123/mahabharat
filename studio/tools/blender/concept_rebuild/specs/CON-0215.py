"""CON-0215 Devotional OTS medium close-up: ornate golden crown, 3/4 face, and lotus garland past blurred foreground shoulder."""
import math
import pathlib
import random
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Devotional OTS Profile, Mukuta & Lotus Garland"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Blurred dark foreground OTS shoulder silhouette framing left", src="camera_plan / lighting_plan", tags=["foreground_shoulder"], min=0.05, where="left"),
    dict(item="Divine figure in 3/4 profile with ornate golden mukuta crown", src="description", tags=["deity"], min=0.10, where="center"),
    dict(item="Sacred lotus floral garland draped across chest and shoulders", src="description", tags=["garland"], min=0.012),
    dict(item="Blush-pink drifting lotus petals and warm golden bokeh motes", src="lighting_plan / style", tags=["petals"], min=0.003),
    dict(item="Warm golden temple hall colonnade softly blurred behind", src="style", tags=["temple"], min=0.20),
    dict(item="Intimate eye-level OTS shallow-focus framing", src="camera_plan", cam=dict(lens_min=42, dof=True)),
    dict(item="Warm golden-olive directional key on mukuta and face vs soft umber shadow", src="lighting_plan", visual=True),
]
VISUAL = {6: "pass: warm golden key grazing the mukuta and 3/4 face with umber shadow on the averted side and on the dark blurred foreground shoulder, golden colonnade glowing behind; bokeh motes are a bit large and white, and the figure is the Krishna rig (no goddess rig exists)"}


def build(k):
    import bpy
    import _agent3
    rnd = random.Random(215)
    k.render_setup(samples=20, style="3d", exposure=-0.1)
    k.world_sky(zenith=(0.08, 0.06, 0.03), horizon=(0.24, 0.18, 0.09), ground=(0.04, 0.03, 0.02), strength=0.45)

    # Warm temple hall colonnade softly out of focus behind
    sand = k.mat_noise("temple_warm", (0.18, 0.13, 0.07), (0.30, 0.22, 0.11), scale=2.0, rough=0.75, bump=0.2)
    hall = k.hall(length=22, width=8.0, h=5.5, spacing=4.0, m=sand, wall_m=sand, arches=True, back_wall=True, roof=True, name="temple")
    for o in hall:
        k.tag(o, "temple")
    k.tag(k.plane("temple_floor", 24, 30, (0, 8, 0), sand), "temple")

    # Blurred foreground OTS shoulder/head silhouette on left
    fg_m = k.silhouette_mat("ots_shoulder", (0.018, 0.014, 0.01))
    sh = k.sphere("fg_sh", 0.23, (-0.46, -0.08, 1.36), fg_m, seg=14, scale=(1.2, 0.75, 0.9))
    hd = k.sphere("fg_hd", 0.13, (-0.50, -0.08, 1.60), fg_m, seg=12)
    k.tag(k.join([sh, hd], "foreground_shoulder"), "foreground_shoulder")

    # Divine figure in 3/4 profile with ornate crown (Krishna)
    deity = k.hero("krishna", (0.25, 1.6, 0.0), face=42, pose_name="mudra", tag_name="deity")
    deity.turn("head", "Z", 12)
    deity.key_all(bpy.context.scene.frame_current)
    bpy.context.view_layer.update()
    _agent3.no_hero_subsurf()

    # Lush emerald & blush-pink lotus floral garland around neck/chest
    leaf_g = k.mat("garland_emerald", (0.06, 0.34, 0.12), rough=0.55)
    lotus_p = k.mat("garland_pink", (0.94, 0.56, 0.62), rough=0.5)
    gar_parts = []
    for i in range(17):
        t = i / 16.0
        a = math.radians(-115 + t * 230)
        gx = 0.22 + math.sin(a) * 0.17
        gy = 1.48 - math.cos(a) * 0.14
        gz = 1.38 - (1 - abs(t - 0.5) * 2) * 0.26
        gar_parts.append(k.sphere(f"gar_{i}", 0.036, (gx, gy, gz), lotus_p if i % 2 == 0 else leaf_g, seg=10))
    k.tag(k.join(gar_parts, "garland"), "garland")

    # Drifting blush-pink lotus petals & warm golden bokeh dust motes
    petal_m = k.mat("lotus_petal", (0.96, 0.64, 0.70), rough=0.5, emit=(0.8, 0.45, 0.52), emit_strength=0.6)
    for i in range(26):
        px, py, pz = rnd.uniform(-0.8, 1.2), rnd.uniform(0.4, 3.2), rnd.uniform(0.95, 2.05)
        pt = k.disc(f"petal_{i}", rnd.uniform(0.018, 0.034), (px, py, pz), petal_m,
                    rot=(rnd.uniform(20, 80), rnd.uniform(-40, 40), rnd.uniform(0, 180)), seg=6)
        pt.scale = (1.5, 0.8, 1.0)
        k.tag(pt, "petals")
    k.tag(k.motes((0.1, 2.6, 1.55), (1.4, 1.5, 0.8), n=90, r=(0.008, 0.022), color=(1.0, 0.82, 0.42), strength=10.0, seed=7), "petals")

    # Warm golden-olive directional key + soft temple rim
    k.light("SPOT", (-1.8, -0.5, 2.4), color=(1.0, 0.80, 0.42), energy=950, size=0.5, target=(0.25, 1.6, 1.55), spot=38)
    k.light("AREA", (2.4, 3.2, 2.5), color=(1.0, 0.76, 0.36), energy=650, size=2.0, target=(0.25, 1.6, 1.55))

    bl = k.light("POINT", (0.4, 7.0, 3.2), color=(1.0, 0.72, 0.34), energy=1500, size=1.5)   # warm glow down the colonnade
    bl.visible_camera = False
    k.camera((-0.22, -0.85, 1.52), (0.22, 1.6, 1.6), lens=57, dof_target=(0.25, 1.6, 1.6), fstop=1.8)
    k.post(mist=(4, 22, (0.18, 0.13, 0.06), 0.45), bloom=0.55, bloom_threshold=0.82, contrast=8, vignette=0.35)
