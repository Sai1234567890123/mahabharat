"""CON-0033 Forearm Energy-Gauntlet Framing: locked 85 mm tight lower-face close-up framed neatly between raised
wrists shimmering with cyan Vajra sparks before drawing. 2D Anime / Cel-Shaded Sakuga."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Forearm Energy-Gauntlet Framing"
CHECKLIST = [
    dict(item="Tight lower-face close-up framed between raised forearms", src="description / assets", tags=["hero"], min=0.16, where="center"),
    dict(item="Cyan Vajra energy gauntlets & wrist sparks on both sides", src="description / vfx", tags=["sparks"], min=0.012, where="center"),
    dict(item="Anime dark speed-streak backdrop", src="style / vfx", tags=["streaks"], min=0.02),
    dict(item="Locked 85 mm close-up camera", src="camera", cam=dict(lens_min=75, lens_max=95)),
    dict(item="Cyan emissive wrist glow illuminating jawline", src="lighting", visual=True),
    dict(item="Anticipation smirk, electric sakuga tension", src="animation / style", visual=True),
]
TARGET_CELL = (0, 2)
VISUAL = {
    4: "pending: ready for L4 render",
    5: "pending: ready for L4 render",
}


def gauntlet_frame(h):
    """Both forearms raised vertically beside jawline, fists lightly coiled, subtle anticipation smirk."""
    import moves
    moves.arm(h, "L", (0.38, -0.55, -0.35), (0.04, -0.32, 0.95), (0.0, -0.22, 1.0))
    moves.arm(h, "R", (0.38, -0.55, -0.35), (0.04, -0.32, 0.95), (0.0, -0.22, 1.0))
    h.fingers("L", 65); h.fingers("R", 65)
    h.turn("head", "X", 4)
    h.keys(dict(smile_L=0.45, smile_R=0.25, brow_angry=0.4))


def build(k):
    import _agent1 as a1
    k.POSES["gauntlet_frame"] = gauntlet_frame
    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.012, 0.022, 0.055), horizon=(0.025, 0.05, 0.11), ground=(0.01, 0.015, 0.03), strength=0.8)
    k.ground(c1=(0.02, 0.03, 0.06), c2=(0.04, 0.06, 0.11), scale=0.5)

    k.hero("arjuna", (0.0, 0.0, 0.0), face=0, pose_name="gauntlet_frame", tag_name="hero")

    # Shimmering cyan energy gauntlets & sparks framing both wrists beside his jawline
    cyan_em = k.emission("wrist_cyan", (0.20, 0.92, 1.0), 26.0)
    cyan_soft = k.glow_falloff("wrist_soft", (0.15, 0.85, 1.0), 8.0, 1.4)
    sp_objs = []
    for sx in (-1, 1):
        wx = sx * 0.25
        sp_objs.append(k.torus(f"bracer_ring_lo{sx}", 0.065, 0.010, (wx, -0.32, 1.46), cyan_em, rot=(15, 0, 0), seg=32, minor=6))
        sp_objs.append(k.torus(f"bracer_ring_hi{sx}", 0.058, 0.008, (wx, -0.33, 1.56), cyan_em, rot=(15, 0, 0), seg=32, minor=6))
        sp_objs.append(k.sphere(f"bracer_aura{sx}", 0.12, (wx, -0.32, 1.52), cyan_soft, seg=14, scale=(0.8, 0.8, 1.5)))
        sp_objs.append(a1.lightning_bolt(k, (wx, -0.34, 1.38), (wx + sx * 0.04, -0.36, 1.72), cyan_em,
                                         segments=7, jitter=0.05, width=0.018, seed=33 + sx, forks=2, name=f"wrist_arc{sx}"))
        sp_objs.append(a1.embers(k, (wx, -0.34, 1.52), (0.08, 0.08, 0.16), n=28, color=(0.25, 0.95, 1.0),
                                 strength=16.0, seed=33 + sx, name=f"wrist_sparks{sx}", length=(0.03, 0.09), width=(0.004, 0.009)))
        k.light("POINT", (wx * 0.95, -0.44, 1.52), color=(0.18, 0.88, 1.0), energy=65, size=0.10)
    for o in sp_objs:
        o.visible_shadow = False
        k.tag(o, "sparks")

    # Cool blue-slate rim & anime speed-streak backdrop behind him
    k.light("AREA", (0.0, 1.6, 2.1), color=(0.3, 0.65, 1.0), energy=350, size=1.5, target=(0.0, 0.0, 1.56))
    k.light("AREA", (0.0, -2.0, 1.8), color=(0.45, 0.65, 0.95), energy=55, size=2.0, target=(0.0, 0.0, 1.55))

    streak_m = k.glow_falloff("bg_streak_m", (0.18, 0.68, 0.95), 2.5, 1.6)
    streaks = []
    for i, sx in enumerate((-0.85, -0.58, -0.42, 0.44, 0.62, 0.88)):
        streaks.append(k.ribbon(f"streak{i}", [(sx, 2.8, 0.8), (sx * 0.92, 2.8, 2.3)], [0.025, 0.012], streak_m, up=(0, -1, 0)))
    st_obj = k.join(streaks, "bg_streaks")
    st_obj.visible_shadow = False
    k.tag(st_obj, "streaks")

    k.camera((0.0, -1.25, 1.54), (0.0, -0.10, 1.54), lens=85, dof_target=(0.0, -0.15, 1.54), fstop=2.8)
    k.post(mist=(3, 18, (0.03, 0.08, 0.16), 0.3), bloom=0.95, bloom_threshold=0.82, posterize=10, ink=0.9, vignette=0.42, contrast=14)
