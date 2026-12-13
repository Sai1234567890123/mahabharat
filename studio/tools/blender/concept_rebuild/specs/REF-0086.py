"""REF-0086 Astra deadlock over the shoulder (reel 9:16, 2D cel comic with letterbox bars): from behind Arjuna's
crimson-caped shoulder we look across a storm field at a blinding white-violet astra clash; branching lightning radiates
from the impact starburst toward a dark Kaurava warrior beyond, slate storm mist rolls over a grey-green plain under a
deep purple sky. Thick black letterbox bars top and bottom. Original Mahabharata staging (no speech bubbles)."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Astra Deadlock Over Arjuna's Shoulder"
CHECKLIST = [
    dict(item="Crimson-caped hero seen over the shoulder in the foreground", src="shot_scale / camera_angle",
         tags=["hero"], min=0.06, where="right"),
    dict(item="Blinding central white lightning impact starburst", src="lighting / vfx_elements", tags=["clash"], min=0.01),
    dict(item="Jagged branching lightning bolts", src="vfx_elements", tags=["lightning"], min=0.01),
    dict(item="Churning grey storm mist", src="vfx_elements", tags=["mist"], min=0.05),
    dict(item="Opponent warrior across the clash", src="start_beats", tags=["foe"], min=0.004),
    dict(item="Thick black letterbox bars", src="art_style", tags=["letterbox"], min=0.2),
    dict(item="Impact is the key light: violet rims, deep shadow across the foreground cape", src="lighting", visual=True),
    dict(item="Palette storm purple, electric violet, white core, crimson cape, slate-grey clouds", src="palette",
         visual=True),
]
TARGET_CELL = (3, 3)
VISUAL = {
    6: "partial: the clash is the key light and the purple field reads, but preview 2 was blown out (starburst too big, "
       "thick bolts); halo, bolts and exposure cut afterwards, checked with --check-only only, not re-rendered",
    7: "partial: purple, violet, white core and slate mist match; crimson cape now in frame on the right after the "
       "camera fix (unrendered). No speech bubbles (text left out on purpose)",
}


def build(k):
    import _s2
    from mathutils import Vector
    k.render_setup(samples=20, style="anime", exposure=-0.4)
    k.world_sky(zenith=(0.08, 0.02, 0.28), horizon=(0.25, 0.12, 0.6), ground=(0.08, 0.08, 0.1), strength=1.0)
    k.ground(size=200, c1=(0.12, 0.16, 0.12), c2=(0.22, 0.26, 0.22), scale=0.3)
    cam = Vector((0.55, -2.4, 1.75))
    # Arjuna from behind (faces +Y, away from camera), crimson cape over the shoulder
    k.hero("arjuna", (1.0, -0.45, 0), face=190, pose_name="braced", tag_name="hero")
    cape = k.mat("cape_m", (0.6, 0.02, 0.04), 0.75)
    cp = k.ribbon("cape", [(1.0, -0.3, 1.55), (1.05, -0.5, 0.9), (1.15, -0.65, 0.3)], [0.5, 0.6, 0.7], cape,
                  up=(0, 1, 0.3))
    k.tag(cp, "hero")
    # the astra clash: blinding starburst + violet halo, lightning radiating out
    c = Vector((-1.6, 9.0, 2.4))
    core = k.sphere("clash_core", 0.35, tuple(c), k.emission("core_m", (1, 1, 1), 60))
    glow = k.sphere("clash_glow", 0.8, tuple(c), k.glow_falloff("glow_m", (0.75, 0.6, 1.0), 10, 1.5))
    hal = k.halo(tuple(c + Vector((0, 0.2, 0))), 1.1, color=(0.8, 0.7, 1.0), strength=6, face_to=tuple(cam), rays=0,
                 name="starburst")
    _s2.tag_all(k, [core, glow, hal], "clash")
    k.light("POINT", tuple(c + Vector((0, -1, 0))), color=(0.8, 0.7, 1.0), energy=2500, size=0.4)
    wv = k.emission("bolt_m", (0.92, 0.88, 1.0), 30.0)
    L = []
    for i, end in enumerate([(-6, 10, 12), (-1, 8, 13), (4, 12, 11), (-7, 8, 0.2), (3, 7, 0.1), (5, 16, 5),
                             (-8, 14, 6)]):
        L += _s2.bolt(k, tuple(c), end, 12, 0.45, wv, 10 + i, f"bolt{i}", w=0.05, branches=2)
    _s2.tag_all(k, L, "lightning")
    # dark Kaurava warrior beyond the clash
    foe = k.kit("krk_kaurava_soldier", (0.6, 13.5, 0), face=-10, scale=1.4, m=k.silhouette_mat("foe_sil", (0.05, 0.03, 0.08)))
    k.tag(foe, "foe")
    # slate-grey storm mist low over the plain and churning clouds above
    mist = _s2.solid_clouds(k, (-2, 10, 0.3), (6, 3, 0.3), n=14, r=(0.6, 1.2), c1=(0.32, 0.3, 0.4), c2=(0.55, 0.52, 0.65),
                            seed=4, name="mist", emit=0.4)
    sky = _s2.solid_clouds(k, (0, 40, 22), (30, 5, 5), n=16, r=(5, 9), c1=(0.15, 0.08, 0.35), c2=(0.3, 0.2, 0.55),
                           seed=6, name="storm", emit=0.4)
    _s2.tag_all(k, [mist, sky], "mist")
    # letterbox bars (black cards just in front of the lens)
    camo = k.camera(tuple(cam), (-0.6, 9, 2.4), lens=24)
    blk = k.emission("bar_m", (0, 0, 0), 0.0)
    for nm, sy, hh in (("bar_top", 0.15, 0.08), ("bar_bot", -0.155, 0.07)):
        b = k.plane(nm, 0.5, hh, (0, sy, -0.3), blk)
        b.parent = camo
        k.tag(b, "letterbox")
    k.post(bloom=0.7, bloom_threshold=1.0, posterize=9, ink=0.9, vignette=0.2, contrast=8)
