"""REF-0069 Karna casts the Vasavi Shakti at the airborne Ghatotkacha (reel 9:16): low-angle look up past Karna's
raised arm (dark foreground, lower left) as a black-smoke beam with a gold core spirals up to the giant rakshasa hovering
over the Kurukshetra camp; overcast slate storm sky, distant temple-fort spires in haze, crimson banners and a dark army
line below. Ghatotkacha is a kit soldier scaled up as a dark giant (no rig of his own). Original staging."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Vasavi Shakti Strikes Ghatotkacha from the Sky"
TARGET_CELL = (5, 2)
CHECKLIST = [
    dict(item="Giant warrior hovering high above (Ghatotkacha)", src="middle beats / mahabharata_application", tags=["ghatotkacha"],
         min=0.006),
    dict(item="Caster in the dark foreground, arm raised (Karna)", src="middle beats", tags=["karna"], min=0.05),
    dict(item="Rising black smoke beam from the caster's hand", src="vfx_elements", tags=["beam"], min=0.02),
    dict(item="Distant fort spires softened by fog", src="start beats / atmosphere", tags=["citadel"], min=0.02),
    dict(item="Army ranks with crimson banners below", src="start beats / palette", tags=["army"], min=0.01),
    dict(item="Low-angle ominous tilt up", src="camera_angle", cam=dict(z_max=2.0, pitch_min=10)),
    dict(item="Overcast diffused slate storm light, muted gold rim highlights", src="lighting", visual=True),
    dict(item="Desaturated slate teal-grey, tarnished gold, crimson, charcoal", src="palette", visual=True),
]
VISUAL = {6: "partial: flat overcast slate light with a gold rim on Karna from the shakti; no dust or volumetric fog layering, sky is a flat grey", 7: "partial: slate teal-grey, crimson banners, charcoal army, gold bolt; Ghatotkacha reads as a scaled kit spearman (no wings, no rakshasa design), smoke tendrils read as flat ribbons"}


def build(k):
    import bpy
    import math
    import _s1 as S
    from mathutils import Vector
    from moves import arm
    k.render_setup(samples=20, style="photoreal", exposure=0.2)
    k.world_sky(zenith=(0.12, 0.16, 0.17), horizon=(0.32, 0.37, 0.37), ground=(0.08, 0.09, 0.09), strength=0.9)
    k.sun(azimuth=120, elevation=40, color=(0.75, 0.82, 0.85), strength=1.0, angle=20)
    k.ground(c1=(0.08, 0.085, 0.085), c2=(0.15, 0.15, 0.14), scale=0.4, bump=0.8)
    clouds = S.flat_clouds((0, 120, 70), (120, 20, 25), n=24, r=(14, 26), c1=(0.12, 0.15, 0.16), c2=(0.3, 0.34, 0.35), seed=3, emit=0.3,
                           name="storm")
    k.tag(clouds, "sky")
    stone = k.mat("fort_stone", (0.12, 0.14, 0.14), rough=0.9)
    cit = []
    for i, (x, hh) in enumerate(((-30, 34), (-15, 46), (0, 60), (14, 42), (28, 36), (40, 26))):
        cit.append(k.spire((x, 140, 0), h=hh, r=5 + hh * 0.08, m=stone, name=f"spire{i}"))
    cit.append(k.box("fort_wall", (110, 8, 16), (5, 135, 8), stone))
    S.tag_all(cit, "citadel")
    crimson = k.mat("crimson_cloak", (0.35, 0.03, 0.03), rough=0.8)
    army = k.soldier_line(-24, 24, 34, 26, kind="krk_kaurava_soldier", m=k.silhouette_mat("army_sil", (0.03, 0.03, 0.03)),
                          seed=4, face=180, jitter=1.5, tag_name="army")
    for i, x in enumerate((-22, -9, 6, 19)):
        pole = k.cyl(f"bpole{i}", 0.06, 6, (x, 33, 0), stone, seg=6)
        flag = k.box(f"banner{i}", (1.6, 0.04, 2.6), (x + 0.8, 33, 4.6), crimson)
        S.tag_all([pole, flag], "army")
    # Ghatotkacha: a giant dark kit warrior hovering, tilted mid-recoil
    giant = k.kit("krk_kaurava_soldier", (5, 30, 24), face=160, scale=6.0, m=k.mat("giant_m", (0.05, 0.045, 0.04), rough=0.5, metal=0.4))
    giant.rotation_euler = (math.radians(-25), math.radians(15), math.radians(160))
    k.tag(giant, "ghatotkacha")
    # Karna foreground, back to camera, right arm thrust up toward the giant
    h = k.hero("karna", (-0.5, 0, 0), face=195, pose_name="stand")
    arm(h, "R", (0.2, 0.3, 0.9), (0.1, 0.35, 0.95), (0.05, 0.4, 0.95))
    arm(h, "L", (0.4, 0.1, -0.9), (0.3, -0.1, -0.9), (0.2, -0.2, -0.9))
    h.fingers("R", 10, spread=15)
    h.key_all(bpy.context.scene.frame_current)
    hp = S.hand_pos(h, "R")
    target = Vector((5, 30, 29))
    smoke = k.mat("smoke_m", (0.02, 0.02, 0.022), rough=1)
    B = []
    import random
    rnd = random.Random(5)
    for j in range(5):                             # twisting black tendrils
        pts, ws = [], []
        for i in range(25):
            t = i / 24
            p = hp.lerp(target, t)
            a = t * 9 + j * 1.25
            r = 0.15 + 0.9 * math.sin(math.pi * t) * (0.5 + 0.5 * rnd.random())
            p += Vector((math.cos(a) * r, 0, math.sin(a) * r))
            pts.append(p); ws.append(0.12 + 0.5 * t)
        B.append(k.ribbon(f"tendril{j}", pts, ws, smoke, up=(1, 0, 0)))
    B += S.bolt(hp, target, seg=20, amp=0.5, width=0.12, color=(1.0, 0.8, 0.4), strength=25, seed=2, branches=2, name="shakti")
    S.tag_all(B, "beam")
    k.light("AREA", (-4, 6, 4), color=(0.9, 0.75, 0.5), energy=500, size=4, target=(-1, 0, 1.5))   # gold rim from the shakti
    k.camera((0.3, -3.6, 1.1), (2.5, 30, 15), lens=24)
    k.post(mist=(25, 150, (0.3, 0.35, 0.36), 0.55), bloom=0.4, bloom_threshold=1.0, vignette=0.35, saturation=0.75, contrast=8, grain=0.03)
