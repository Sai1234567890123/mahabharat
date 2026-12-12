"""REF-0011 (reel 9:16) Indrastra vs Agneyastra night clash, 2D anime cel look: wide side-on duel on the night
battlefield, Arjuna low left looses a jagged cyan Indrastra lightning beam while a tall rival on a ridge (Karna's
silhouette) lifts a blazing orange Agneyastra sun-orb; the beam and orb meet in a radial starburst over a midnight
indigo sky. Matches the reel's framing/light/palette beat (F2) only."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Indrastra vs Agneyastra Night Clash"
CHECKLIST = [
    dict(item="Smaller agile hero firing (Arjuna), low", src="analysis F2", tags=["arjuna"], min=0.02),
    dict(item="Tall rival lifting a glowing sun-orb", src="analysis F2", tags=["rival"], min=0.015),
    dict(item="Jagged cyan lightning beam", src="vfx_elements", tags=["lightning"], min=0.01),
    dict(item="Orange fire orb", src="vfx_elements / palette", tags=["orb"], min=0.01),
    dict(item="Radial starburst / shockwave at the clash", src="vfx_elements / end_beats", tags=["burst"], min=0.02),
    dict(item="Wide side-on clash, slight dutch tilt", src="shot_scale / camera_angle", cam=dict(lens_max=35)),
    dict(item="Night-blue ambient vs cyan self-illumination and warm orange highlights", src="lighting / palette", visual=True),
    dict(item="2D anime cel look: crisp dark lines, additive glow", src="art_style", visual=True),
]
TARGET_CELL = None
VISUAL = {6: "pass: navy-black night, hot cyan bolt and white-hot burst vs a fiery orange orb with embers", 7: "partial: posterized bands and ink edges give a cel feel, but the bloom posterizes into garish rainbow rings across the sky, the cyan beam is short (clash sits close to Arjuna) and the tall rival under the orb barely reads as a figure (only the ridge reads)"}


def build(k):
    from mathutils import Vector
    import _agent1 as A
    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.005, 0.008, 0.03), horizon=(0.03, 0.05, 0.14), ground=(0.01, 0.01, 0.03), strength=0.8, stars=0.5)
    k.sun(azimuth=200, elevation=40, color=(0.4, 0.5, 1.0), strength=0.6)
    k.ground(c1=(0.03, 0.03, 0.06), c2=(0.07, 0.06, 0.1), scale=0.3, bump=0.3)
    rock = k.mat_noise("ridge", (0.03, 0.03, 0.05), (0.08, 0.07, 0.11), scale=1.0, rough=0.9, bump=0.6)
    ridge = k.cyl("ridge", 4.5, 3.2, (4.6, 8.5, 0), rock, seg=16, r2=2.2)
    k.displace(ridge, strength=0.8, size=1.0, seed=2)
    ridge.modifiers["sub"].levels = ridge.modifiers["sub"].render_levels = 3
    k.tag(ridge, "rival")
    h = k.hero("arjuna", (-1.7, 0.6, 0), face=65, pose_name="bow_full_draw", tag_name="arjuna")
    hand = A.bone_pt(h, ["hand_fk.L"], "tail") or Vector((-2.0, -0.2, 1.4))
    sil = k.silhouette_mat("rival_sil", (0.01, 0.008, 0.015))
    rv = A.raised_hands_figure(k, (4.6, 8.5, 3.1), sil, face=-110, h=3.2, seed=4, name="rival")
    k.tag(rv, "rival")
    orb_c = Vector((4.6, 8.5, 7.6))
    orb = [k.sphere("orb_core", 0.9, tuple(orb_c), k.emission("orb_m", (1.0, 0.55, 0.12), 30), seg=24),
           k.sphere("orb_glow", 1.8, tuple(orb_c), k.glow_falloff("orb_glow_m", (1.0, 0.45, 0.1), 4, 1.5), seg=24)]
    for o in orb:
        o.visible_shadow = False
        k.tag(o, "orb")
    k.light("POINT", tuple(orb_c), color=(1.0, 0.5, 0.15), energy=8000, size=1.0)
    clash = Vector((-0.2, 3.0, 2.6))
    cyan = k.emission("bolt_cyan", (0.35, 0.9, 1.0), 25)
    L = [A.bolt(k, hand, clash, cyan, width=0.35, jag=0.06, segs=18, seed=1, branches=4, name="indrastra"),
         A.bolt(k, hand, clash, cyan, width=0.12, jag=0.1, segs=14, seed=5, branches=2, name="indrastra2")]
    for o in L:
        k.tag(o, "lightning")
    k.light("POINT", tuple(hand + Vector((0.5, 0, 0.3))), color=(0.35, 0.85, 1.0), energy=600, size=0.3)
    cam = Vector((-2.2, -4.2, 1.2))
    B = [k.halo(tuple(clash), 0.9, color=(1.0, 0.95, 0.85), strength=8, face_to=tuple(cam), rings=2, rays=16, name="starburst")]
    B += k.shock_rings(tuple(clash), (0.8, 1.4), color=(0.5, 0.9, 1.0), strength=10, thick=0.04)
    for o in B:
        k.tag(o, "burst")
    k.light("POINT", tuple(clash), color=(1.0, 0.9, 0.8), energy=3000, size=0.5)
    A.embers(k, tuple(orb_c), (3, 2, 3), n=60, color=(1.0, 0.55, 0.15), strength=12, seed=3)
    k.camera(tuple(cam), (0.6, 4.0, 3.4), lens=26, roll=-6)
    k.post(bloom=0.5, bloom_threshold=1.0, posterize=11, ink=0.9, vignette=0.35, saturation=1.2)
