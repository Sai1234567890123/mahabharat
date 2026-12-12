"""REF-0012 (reel 9:16) Vishwaroopa blocking in a dark stone colonnade: dead-centre symmetrical frontal shot of Krishna
as a monochrome chrome-metal figure hovering over a glowing emerald floor yantra, a radial fan of extra chrome arms
unfolding behind him, a white lightning arc behind the torso, flanking guardian statues, emerald-lit stage smoke.
Matches the reel's framing/light/palette beat only (no mech or sci-fi designs)."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Chrome Vishwaroopa over the Emerald Yantra"
CHECKLIST = [
    dict(item="Central monochrome metallic figure, symmetrical frontal", src="start_beats / camera_angle", tags=["hero"], min=0.03, where="center"),
    dict(item="Multiple arms unfolding radially behind the figure", src="middle_beats / end_beats", tags=["arms"], min=0.02),
    dict(item="Glowing emerald floor portal / yantra ring", src="start_beats / vfx_elements", tags=["portal"], min=0.02, where="bottom"),
    dict(item="Stone pillars and guardian statues flanking a dark hall", src="analysis composition", tags=["hall"], min=0.15),
    dict(item="White lightning arc behind the torso", src="middle_beats / vfx_elements", tags=["lightning"], min=0.003),
    dict(item="Low-angle frontal framing", src="camera_angle", cam=dict(pitch_min=2, lens_max=40)),
    dict(item="Gunmetal/chrome/black with saturated emerald emissive underlight and top rim", src="lighting / palette", visual=True),
    dict(item="Ominous misty emerald-lit hall", src="atmosphere", visual=True),
]
TARGET_CELL = None
VISUAL = {6: "pass: chrome figure and arm fan with hard top rim and saturated emerald floor underlight over pure black", 7: "partial: emerald stage smoke and floor yantra glow read ominous, but the stone colonnade and guardian statues are lost in the dark (tag coverage passes, the eye barely sees them), the lightning is a jagged white stroke above the arms rather than a flash behind the torso, and the extra arms are primitive cylinders"}


def build(k):
    from mathutils import Vector
    import _agent1 as A
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.0, 0.0, 0.0), horizon=(0.005, 0.01, 0.008), ground=(0.0, 0.0, 0.0), strength=0.5)
    stone = k.mat_noise("hall_stone", (0.1, 0.11, 0.11), (0.25, 0.27, 0.27), scale=2.0, rough=0.8, bump=0.5)
    floor = k.mat_noise("hall_floor", (0.02, 0.025, 0.025), (0.06, 0.07, 0.07), scale=1.5, rough=0.45, bump=0.2)
    H = [k.plane("floor", 60, 80, (0, 20, 0), floor)]
    H += k.hall(length=40, width=10, h=8, spacing=4.5, m=stone, roof=True, name="hall")
    for sx in (-1, 1):
        H.append(k.guardian_statue((sx * 3.6, 13.5, 0), h=7.0, m=stone, face=-sx * 15, name=f"guard{sx}"))
    for o in H:
        k.tag(o, "hall")
    chrome = k.mat("chrome", (0.55, 0.56, 0.58), 0.18, metal=1.0)
    hc = Vector((0, 12, 0.7))
    h = k.hero("krishna", tuple(hc), face=0, pose_name="levitate", tag_name="hero", silhouette=chrome)
    # radial fan of extra chrome arms behind the torso
    sh = hc + Vector((0, 0.35, 1.45))
    P = []
    for side in (-1, 1):
        for j in range(4):
            a = math.radians(20 + j * 35)
            d = Vector((side * math.cos(a), 0.15, math.sin(a) * 0.9 + 0.15)).normalized()
            up_ = k.cyl(f"arm{side}{j}", 0.07, 0.85, (0, 0, 0), chrome, seg=10, r2=0.05)
            up_.location = sh + Vector((side * 0.15, 0, 0))
            up_.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
            e = sh + Vector((side * 0.15, 0, 0)) + d * 0.85
            d2 = (d + Vector((0, 0, 0.25 * (1 - j / 3)))).normalized()
            fo = k.cyl(f"fore{side}{j}", 0.06, 0.8, (0, 0, 0), chrome, seg=10, r2=0.04)
            fo.location = e
            fo.rotation_euler = d2.to_track_quat("Z", "Y").to_euler()
            P += [up_, fo, k.sphere(f"palm{side}{j}", 0.07, tuple(e + d2 * 0.85), chrome, seg=10, scale=(1.2, 0.6, 1.5)),
                  k.sphere(f"elbow{side}{j}", 0.065, tuple(e), chrome, seg=10)]
    k.tag(k.join(P, "arms"), "arms")
    # emerald floor yantra: rings + square gates, glowing
    em = k.emission("yantra", (0.1, 1.0, 0.55), 10)
    soft = k.glow_falloff("yantra_soft", (0.1, 1.0, 0.55), 3, 2.0)
    Y = [k.torus("yr0", 1.6, 0.04, (hc.x, hc.y, 0.02), em, seg=96, minor=6),
         k.torus("yr1", 2.2, 0.03, (hc.x, hc.y, 0.02), em, seg=96, minor=6),
         k.torus("yr2", 2.6, 0.05, (hc.x, hc.y, 0.02), em, seg=96, minor=6)]
    for i in range(2):
        Y.append(k.torus(f"ysq{i}", 1.95, 0.025, (hc.x, hc.y, 0.02), em, rot=(0, 0, 45 * i), seg=4, minor=4))
    for o in Y:
        o.visible_shadow = False
        k.tag(o, "portal")
    k.disc("yglow", 2.9, (hc.x, hc.y, 0.01), soft).visible_shadow = False   # untagged see-through glow
    k.light("POINT", (hc.x, hc.y - 0.6, 0.3), color=(0.1, 1.0, 0.5), energy=900, size=1.5)
    for sx in (-1, 1):
        k.light("POINT", (sx * 3.0, 11.0, 0.4), color=(0.1, 1.0, 0.55), energy=500, size=1.0)
    k.light("SPOT", (0, 12.3, 7.5), color=(0.9, 0.95, 1.0), energy=2500, size=0.3, target=tuple(hc + Vector((0, 0, 1))), spot=30)
    for sx in (-1, 1):
        k.light("SPOT", (sx * 3.6, 11.0, 9.5), color=(0.85, 0.95, 1.0), energy=1500, size=0.3, target=(sx * 3.6, 13.5, 3.5), spot=35)
    wb = k.emission("bolt_white", (0.9, 0.97, 1.0), 25)
    k.tag(A.bolt(k, hc + Vector((-1.3, 1.6, 4.6)), hc + Vector((1.1, 1.6, 2.9)), wb, width=0.07, jag=0.1, segs=14, seed=3,
                 branches=2, name="lightning", up=(0, 1, 0)), "lightning")
    Sm = A.cloud_cards(k, (0, 14, 0.6), (5, 4, 0.5), 14, r=(1.2, 2.5), c1=(0.02, 0.2, 0.12), c2=(0.05, 0.35, 0.22),
                       strength=0.4, seed=2, squash=0.4, power=2.5, name="smoke")
    k.camera((0, 6.6, 1.0), (0, 12, 2.1), lens=35)
    k.post(mist=(6, 40, (0.01, 0.06, 0.04), 0.35), bloom=0.7, bloom_threshold=1.0, vignette=0.4, saturation=1.1, contrast=10)
