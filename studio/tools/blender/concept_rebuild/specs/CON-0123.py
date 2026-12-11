"""CON-0123 Bhishma Parva Day 9: Krishna leaps down from the ratha and raises a broken chariot wheel overhead to charge
Bhishma, breaking his vow. Low heroic angle, the ornate chariot and white steeds beside him, golden sun piercing boiling
storm clouds behind, a spinning golden chakra trail around the spokes, dust exploding at his feet, forked lightning."""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Krishna Raises the Chariot Wheel"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Krishna full-body gripping the chariot wheel", src="original_shot_description", tags=["krishna"], min=0.02),
    dict(item="Broken chariot wheel raised overhead with golden chakra energy trail", src="original_shot_description / vfx_elements", tags=["wheel", "chakra"], min=0.01),
    dict(item="Ornate ratha and white steeds beside him", src="original_shot_description / required_assets", tags=["ratha", "steeds"], min=0.02),
    dict(item="Dust explosion at his feet", src="vfx_elements / required_assets", tags=["dust"], min=0.03, where="bottom"),
    dict(item="Boiling storm clouds and forked lightning", src="lighting / vfx_elements", tags=["clouds", "lightning"], min=0.002),
    dict(item="Low heroic angle looking up at Krishna", src="camera_angle", cam=dict(z_max=1.2, pitch_min=3)),
    dict(item="Backlit golden sun through storm clouds, warm rim on Krishna and brass wheel; gold, ochre, steel-blue, saffron, crimson", src="lighting_plan / palette", visual=True),
]
VISUAL = {6: "partial: golden backlit haze, gold chakra glow on the brass wheel, saffron-crimson Krishna, crimson banner and white steeds by the gilded ratha against dark storm clouds and a forked bolt; Krishna's skin renders warm (rig texture, no blue skin pass), the sky is pale golden fog rather than sun piercing storm, and the far Bhishma chariot floats as a small silhouette"}


def build(k):
    import bpy
    from mathutils import Vector
    import _agent2 as A
    rnd = random.Random(123)
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.06, 0.08, 0.12), horizon=(1.0, 0.55, 0.22), ground=(0.3, 0.2, 0.1), strength=1.3,
                sun_dir=(0.15, 1.0, 0.12), sun_color=(1.0, 0.7, 0.3), sun_glow=3.0, glow_size=0.012)
    k.sun(azimuth=170, elevation=9, color=(1.0, 0.65, 0.3), strength=5.0, angle=2.0)
    k.ground(size=600, c1=(0.4, 0.27, 0.13), c2=(0.55, 0.38, 0.2), scale=0.4, bump=0.5)
    cam = Vector((0.2, -5.2, 0.5))
    # Krishna (rigged) arms raised, the wheel between his hands
    h = k.hero("krishna", (0, 0, 0), face=-10, pose_name="arms_raised")
    bpy.context.view_layer.update()
    hp = (h.rig.matrix_world @ h.pb["head"].matrix).translation
    c = Vector((hp.x, hp.y + 0.25, hp.z + 0.95))
    wood = k.mat("wood_m", (0.25, 0.14, 0.07), 0.7)
    brass = k.mat("brass_m", (0.85, 0.6, 0.25), 0.3, metal=1.0)
    w = k.wheel(tuple(c), r=0.62, spokes=12, m=wood, rim_m=brass, face=80, name="wheel")
    k.tag(w, "wheel")
    for i in range(3):   # a few broken spoke stubs and splinters
        k.tag(k.box(f"splinter{i}", (0.04, 0.04, 0.25), tuple(c + Vector((rnd.uniform(-0.7, 0.7), -0.1, rnd.uniform(-0.7, 0.7)))), wood,
                    rot=(rnd.uniform(0, 90), rnd.uniform(0, 90), 0)), "wheel")
    # golden chakra energy trail spinning around the wheel
    cm = k.emission("chakra_m", (1.0, 0.72, 0.25), 6)
    trail = k.ribbon("chakra_trail", [tuple(c + Vector((math.cos(a) * 0.85, -0.2, math.sin(a) * 0.85))) for a in
                                      [math.radians(t) for t in range(0, 300, 12)]], [0.06 + 0.12 * (t / 25) for t in range(25)], cm, up=(0, 1, 0))
    k.tag(trail, "chakra")
    k.tag(k.halo(tuple(c + Vector((0, 0.4, 0))), 0.95, color=(1.0, 0.75, 0.3), strength=1.0, face_to=tuple(cam), rays=12, name="chakra_glow"), "chakra_glow")
    # ornate ratha and white steeds behind-right
    k.tag(k.kit("krk_arjuna_chariot", (4.6, 8.0, 0), 160, 1.0), "ratha")
    k.tag(k.kit("krk_horse_white", (2.5, 3.4, 0), 160, 1.0), "steeds")
    k.tag(k.kit("krk_horse_white", (3.9, 3.8, 0), 160, 1.0), "steeds")
    # crimson banner on the ratha
    k.tag(k.ribbon("banner", [(4.2, 8.3, 6.5 - j * 0.4) for j in range(6)], [1.0] * 6, k.mat("crim_m", (0.5, 0.03, 0.03), 0.6), up=(0, 1, 0)), "ratha")
    # far Kaurava host and Bhishma's chariot as silhouettes in the dust
    sil = k.silhouette_mat("far_sil", (0.12, 0.07, 0.04))
    k.soldier_line(-30, 25, 45, 18, kind="krk_kaurava_soldier", m=sil, seed=1, jitter=1.5, tag_name="army")
    k.tag(k.kit("krk_bhishma_chariot", (-6, 30, 0), 20, 1.0, m=sil), "army")
    # dust explosion at his feet
    dm = k.glow_falloff("dust_m", (0.95, 0.65, 0.32), 1.3, 1.5)
    D = [k.sphere(f"dust{i}", rnd.uniform(0.5, 1.2), (rnd.uniform(-2.2, 2.2), rnd.uniform(-0.5, 1.5), rnd.uniform(-0.3, 0.1)), dm, seg=16,
                  scale=(1.6, 1.0, 0.45)) for i in range(9)]
    d = k.join(D, "dust"); d.visible_shadow = False
    k.tag(d, "dust")
    k.tag(k.motes((0, 0, 0.8), (2.5, 1.5, 0.8), n=90, r=(0.01, 0.03), color=(1.0, 0.7, 0.35), strength=4, seed=4, name="debris"), "dust")
    far = k.glow_falloff("fardust_m", (0.95, 0.6, 0.3), 1.0, 1.5)
    k.tag(k.join([k.sphere(f"fd{i}", rnd.uniform(5, 10), (rnd.uniform(-40, 40), rnd.uniform(30, 60), 1), far, seg=16, scale=(2, 1, 0.4))
                  for i in range(10)], "fardust"), "dust_far")
    # boiling storm clouds, sun breaking through, forked lightning
    k.tag(A.solid_clouds((0, 150, 72), (120, 20, 16), n=28, r=(10, 20), c1=(0.08, 0.09, 0.13), c2=(0.18, 0.2, 0.26), seed=3, emit=0.15), "clouds")
    k.tag(A.bolt((-22, 100, 60), (-16, 95, 12), n=16, amp=3, width=1.0, color=(0.85, 0.9, 1.0), strength=25, seed=2, branches=3), "lightning")
    for r in k.light_rays((5, 150, 40), (0, 0, 0), n=8, length=90, spread=10, width=(0.3, 2.0), color=(1.0, 0.75, 0.35), strength=0.8, seed=1):
        k.tag(r, "rays")
    # warm rim from behind, cool storm fill from the front
    k.light("AREA", (0.5, 4, 3.5), color=(1.0, 0.7, 0.35), energy=1200, size=2, target=(0, 0, 1.6))
    k.light("AREA", (-4, -5, 2.5), color=(0.5, 0.62, 0.85), energy=350, size=5, target=(0, 0, 1.5))
    k.camera(tuple(cam), (1.1, 2, 1.9), lens=26)
    k.post(mist=(30, 220, (0.85, 0.5, 0.25), 0.15), bloom=0.5, vignette=0.3, saturation=1.1, contrast=10)
