"""CON-0092 Radial Fire-Vortex Hand Reach POV (Kurukshetra, ChariotDuel). Subjective 24 mm POV: the hero's own
pitch-black hands reach into a blinding radial fire tunnel; a dark silhouette waits inside against the cream-white core."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Radial Fire-Vortex Hand Reach POV"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Dark-silhouetted foreground reaching hands (POV)", src="description / assets", tags=["hands"], min=0.03),
    dict(item="Radial swirling fire tunnel filling the frame", src="description / assets", tags=["vortex"], min=0.15),
    dict(item="Silhouette masked inside the fire tunnel", src="description", tags=["figure"], min=0.002),
    dict(item="Blinding cream-white radial core backlight", src="lighting", tags=["core"], min=0.005),
    dict(item="Glowing embers in the air", src="atmosphere / vfx", tags=["embers"], min=0.001),
    dict(item="Subjective POV 24 mm at eye height", src="camera", cam=dict(lens_max=26, z_max=2.2)),
    dict(item="Crimson / burnt orange / cream-white core / pitch-black silhouettes, extreme contrast", src="palette / lighting", visual=True),
    dict(item="Dread and inescapable inferno immersion", src="vfx_requirements", visual=True),
]
VISUAL = {6: "partial: blinding cream/orange spiral tunnel with a black figure on the white core; frame runs cream-heavy, crimson only on the arm edges, and bloom lifts the black POV hands to dark brown", 7: "pass: converging fire tunnel wraps the whole frame around the reaching hands, figure waits at the core"}


def build(k):
    import random
    from mathutils import Vector
    import _agent2 as A
    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.01, 0.0, 0.0), horizon=(0.06, 0.01, 0.005), ground=(0.02, 0.005, 0.0), strength=1.0)
    # scorched ash floor glowing faintly toward the vortex
    ash = k.mat_noise("ash", (0.02, 0.008, 0.006), (0.07, 0.02, 0.01), scale=0.5, rough=0.95, bump=0.3)
    gr = k.plane("ground", 200, 200, (0, 60, 0), ash)
    k.tag(gr, "ground")
    # the fire vortex: spiral flame arms converging down a tunnel toward the core
    rnd = random.Random(5)
    core = Vector((0, 52, 1.8))
    layers_sets = [((1.0, 0.9, 0.7, 30, 0.25), (1.0, 0.45, 0.08, 14, 0.6), (0.8, 0.06, 0.02, 6, 1.0)),
                   ((1.0, 0.75, 0.4, 22, 0.3), (0.95, 0.25, 0.04, 10, 0.7), (0.5, 0.03, 0.01, 4, 1.0))]
    arms = 14
    for j in range(arms):
        a0 = 2 * math.pi * j / arms + rnd.uniform(-0.15, 0.15)
        pts = []
        for i in range(41):
            t = i / 40
            a = a0 + t * 2.4 * math.pi
            r = 9.0 * (1 - t) ** 1.25 + 3.0
            pts.append(Vector((math.cos(a) * r, 3.0 + t * 38, 1.8 + math.sin(a) * r * 0.85)))
        for o in A.flame_ribbon(pts, rnd.uniform(1.0, 2.2), layers=layers_sets[j % 2], name=f"arm{j}", up=(0, 1, 0)):
            k.tag(o, "vortex")
    # inner rings of fire (expanding spiral rings)
    for i, (y, r) in enumerate(((14, 7.5), (26, 5.2), (38, 3.8))):
        for o in k.shock_rings((0, y, 1.8), (r,), color=(1.0, 0.5, 0.12), strength=16, thick=0.18):
            o.rotation_euler = (math.radians(90), 0, 0)
            k.tag(o, "vortex")
    # blinding core + X star flare
    k.tag(k.sphere("core", 3.2, tuple(core), k.emission("core_m", (1.0, 0.95, 0.85), 60), seg=24), "core")
    k.tag(k.halo(tuple(core), 5.5, color=(1.0, 0.85, 0.6), strength=20, face_to=(0, 0, 1.6), rings=1, rays=8), "core")
    k.light("POINT", tuple(core), color=(1.0, 0.6, 0.25), energy=60000, size=2.0)
    # silhouette standing inside the tunnel against the core
    sil = k.emission("pitch_black", (0, 0, 0), 0.0)
    fig = k.kit("krk_kaurava_soldier", (0, 18, 0), 180, 1.2, sil)
    k.tag(fig, "figure")
    # the POV hands: forearms coming in from the lower corners, palms open, fingers spread toward the fire
    H = []

    def seg(nm, r, r2, p0, p1):
        o = k.cyl(nm, r, (p1 - p0).length, (0, 0, 0), sil, seg=10, r2=r2)
        o.location = p0
        o.rotation_euler = (p1 - p0).to_track_quat("Z", "Y").to_euler()
        return o
    for s in (-1, 1):
        sh = Vector((0.42 * s, 0.05, 1.05))
        wr = Vector((0.2 * s, 0.62, 1.42))
        H.append(seg(f"forearm{s}", 0.055, 0.042, sh, wr))
        d = (wr - sh).normalized()
        palm_c = wr + d * 0.07
        palm = k.box(f"palm{s}", (0.09, 0.1, 0.025), tuple(palm_c), sil)
        palm.rotation_euler = d.to_track_quat("Y", "Z").to_euler()
        H.append(palm)
        right = d.cross(Vector((0, 0, 1))).normalized()
        for f in range(4):
            off = (f - 1.5) * 0.022
            base = palm_c + d * 0.05 + right * off * 1.0
            fd = (d + right * off * 4.0 + Vector((0, 0, 0.12))).normalized()
            L = (0.075, 0.085, 0.08, 0.065)[f]
            H.append(seg(f"finger{s}{f}", 0.009, 0.007, base, base + fd * L))
        tb = palm_c - right * 0.045 * s * -1 + Vector((0, 0, -0.01))
        td = (d - right * 0.8 * (-s) * -1).normalized()
        H.append(seg(f"thumb{s}", 0.011, 0.008, tb, tb + td * 0.06))
    hands = k.join(H, "hands")
    k.tag(hands, "hands")
    # embers streaming out of the tunnel past the camera
    k.tag(A.embers((0, 16, 2.0), (7, 12, 3.5), n=260, color=(1.0, 0.55, 0.15), strength=25, seed=3, streak=0.6, dirn=(0, -1, 0.2),
                   name="embers"), "embers")
    k.camera((0, 0, 1.6), (0, 40, 1.75), lens=24)
    k.post(bloom=0.8, posterize=10, ink=0.8, saturation=1.2, contrast=10, vignette=0.35)
