"""CON-0327 Astra-explainer silhouette card (2D anime/motion-graphic): Karna as a pure black silhouette in a braced
martial stance, side-on in a flat theatre frame, against a saturated radial crimson-to-orange fire backdrop glow, a
glowing electric-cyan energy beam between his hands, flame arcs whirling around him, magma splashes on a black floor."""
import math
TITLE = "Agneyastra silhouette card: Karna against a crimson fire glow"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Pure black character silhouette in a martial pose, centre", src="lighting / story", tags=["karna"], min=0.05, where="center"),
    dict(item="Saturated radial crimson / orange backdrop glow", src="lighting / palette", tags=["backdrop"], min=0.35),
    dict(item="Glowing electric-cyan energy beam between his hands", src="description / vfx", tags=["beam"], min=0.004),
    dict(item="Flame arcs / magma splashes around him", src="vfx", tags=["flames"], min=0.01),
    dict(item="Flat straight-on side theatre staging", src="camera", cam=dict(pitch_min=-6, pitch_max=6, lens_min=35)),
    dict(item="Stark backlighting: pitch-black silhouette vs saturated glow", src="lighting", visual=True),
    dict(item="Palette: pitch black, deep crimson, fiery orange-yellow, electric cyan", src="palette", visual=True),
]
VISUAL = {5: "partial: pitch-black side-on silhouette against a saturated crimson/orange radial glow; the glow has a hard rim (reads as a big orb) and the cyan burst covers his face",
          6: "pass: pitch black, deep crimson, fiery orange-yellow flame arcs and magma, electric-cyan beam"}


def build(k):
    import sys, pathlib
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    import _agent5 as A
    A.register_poses(k); A.register_poses2(k)
    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0, 0, 0), horizon=(0.02, 0, 0), strength=0.1)
    cam = (0.0, -4.6, 1.15)
    # radial fire backdrop: dark crimson edges to a hot orange core behind him (glow panel)
    bd = A.flat_panel(k, "backdrop", 16, 10, (0, 4.0, 2.5), cam, A.paper_mat("crimson_bg", (0.45, 0.02, 0.01), 1.0, 0.05))
    k.tag(bd, "backdrop")
    core = k.sphere("core", 3.2, (0, 3.6, 1.5), k.glow_falloff("core_m", (1.0, 0.4, 0.04), 1.6, 2.0), seg=32, scale=(1, 0.2, 1))
    core.visible_shadow = False
    k.tag(core, "backdrop")
    floor = k.plane("floor", 30, 10, (0, 0, 0), k.mat("black_floor", (0.005, 0.004, 0.004), 0.9))
    sil = k.silhouette_mat("pure_black", (0.0, 0.0, 0.0))
    ka = k.hero("karna", (0, 0, 0), 90, "braced", silhouette=sil)
    k.tag(ka.rig, "karna")
    # cyan beam held between the hands: a thin bright ribbon at chest height, in profile
    cy = k.emission("cyan_m", (0.3, 1.0, 1.0), 25)
    b = k.ribbon("beam", [(-0.75, -0.25, 1.3), (-0.2, -0.25, 1.35), (0.45, -0.25, 1.28)], [0.04, 0.07, 0.04], cy, up=(0, 1, 0))
    b.visible_shadow = False
    k.tag(b, "beam")
    k.tag(k.halo((-0.15, -0.3, 1.33), 0.25, (0.3, 1.0, 1.0), 12, face_to=cam, rings=1, rays=10, name="beam_glow"), "beam")
    # flame arcs whirling around him + magma splashes
    for i, (r, a0, a1, z) in enumerate(((0.9, 200, 340, 0.9), (1.15, 20, 160, 1.3), (0.75, 100, 250, 1.9))):
        s = k.smear((0, -0.4, z), r, a0, a1, width=0.09, color=(1.0, 0.55, 0.08), strength=4, plane_rot=(90, 0, 0), name=f"flame{i}")
        k.tag(s, "flames")
    k.tag(k.motes((0, -0.5, 0.3), (2.5, 0.3, 0.35), 60, (0.02, 0.06), (1.0, 0.35, 0.05), 12, seed=5, name="magma"), "flames")
    k.camera(cam, (0, 0, 1.1), lens=40)
    k.post(bloom=0.35, bloom_threshold=1.0, posterize=8, ink=0.8, contrast=12, saturation=1.2, vignette=0.35)
