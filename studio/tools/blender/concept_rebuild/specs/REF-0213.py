"""REF-0213 Indrastra vs the violet astra in the ruined temple arena: low heroic 9:16 angle from the crater rim.
Arjuna stands braced in a slash follow-through with a cyan-glowing blade, a cyan spiral ribbon trail wrapping down
around him from his dive; behind him a dark-armoured Kaurava sorcerer-warrior (primitive figure, obsidian armour,
violet eyes) hovers above the circular runic arena and calls down a colossal violet lightning pillar that cracks the
floor into glowing ember-orange fissures. Broken fluted pillars of a ruined colonnade ring the arena, stone debris
hangs in the air, moody twilight slate sky. Stylized 3D donghua look (gloss + bloom)."""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Indrastra Duel in the Runic Arena"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Arjuna with a cyan-glowing blade in the crater", src="end_beats / palette", tags=["arjuna"], min=0.025),
    dict(item="Dark-armoured antagonist hovering above the arena", src="end_beats", tags=["villain"], min=0.004,
         where="upper_half"),
    dict(item="Colossal vertical violet lightning pillar", src="end_beats / vfx_elements", tags=["lightning"], min=0.02),
    dict(item="Runic arena floor cracked into glowing lava fissures", src="end_beats / vfx_elements", tags=["fissures"],
         min=0.01),
    dict(item="Ruined pillared colonnade around the arena", src="start_beats / blender_tasks", tags=["pillars"], min=0.06),
    dict(item="Cyan spiral ribbon trail and sword arc", src="end_beats / vfx_elements", tags=["trail"], min=0.006),
    dict(item="Low heroic angle under the beam drop", src="camera_angle", cam=dict(pitch_min=8)),
    dict(item="Twilight charcoal stone overpowered by neon cyan / violet light and ember-orange cracks",
         src="lighting / palette", visual=True),
]
VISUAL = {
    7: "pass: charcoal-violet twilight stone lit almost only by the violet lightning column, the cyan spiral and blade arc, and ember-orange floor cracks; the villain is a small dark shape inside the violet glow and the blade core blooms nearly white",
}
# arjuna min 0.025: the cyan spiral trail deliberately wraps in front of him and hides part of the rig
# villain = primitive obsidian-armoured figure (no rig; one rigged hero per scene); obsidian armour reads dark, not detailed


def build(k):
    import bpy
    from mathutils import Vector
    import _agent2 as A2
    import _agent3 as A3
    import _agent4 as A4
    rnd = random.Random(213)
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.03, 0.035, 0.07), horizon=(0.2, 0.18, 0.28), ground=(0.04, 0.04, 0.05), strength=0.8)
    cam = Vector((0.6, -8.6, 0.9))
    C = Vector((0.0, 4.0, 0.0))                                  # arena centre
    stone = k.mat_noise("stone", (0.08, 0.08, 0.09), (0.2, 0.2, 0.21), scale=1.5, rough=0.75, bump=0.5)
    # arena floor: stone disc + rune rings (violet) + radial lava fissures
    floor = k.cyl("arena", 14.0, 0.3, (C.x, C.y, -0.3), stone, seg=64)
    k.tag(floor, "arena")
    rune = k.emission("rune", (0.6, 0.2, 1.0), 2.5)
    R = [k.torus(f"rune{i}", r, 0.05, (C.x, C.y, 0.02), rune, seg=96, minor=4) for i, r in enumerate((4.5, 6.0, 9.5))]
    for i in range(24):
        a = 2 * math.pi * i / 24
        R.append(k.box(f"glyph{i}", (0.5, 0.12, 0.02), (C.x + math.cos(a) * 5.25, C.y + math.sin(a) * 5.25, 0.02), rune,
                       rot=(0, 0, math.degrees(a) + 90)))
    k.tag(R, "runes")
    lava = k.emission("lava", (1.0, 0.35, 0.06), 6.0)
    k.tag([A2.radial_lines((C.x, C.y, 0.0), n=22, r0=0.8, r1=13.0, width=0.5, m=lava, z=0.03, seed=2),
           A2.radial_lines((C.x, C.y, 0.0), n=14, r0=2.0, r1=11.0, width=0.3, m=lava, z=0.035, seed=5, name="cracks2")],
          "fissures")
    # ruined colonnade: broken fluted pillars on a ring, a couple fallen
    P = []
    for i in range(10):
        a = math.radians(30 + i * 13.5)
        x, y = C.x + math.cos(a) * 11.5, C.y + math.sin(a) * 9.5
        hh = rnd.choice((9.0, 7.5, 5.0, 10.0, 3.5))
        P.append(A2.fluted_pillar((x, y, 0), h=hh, r=0.6, m=stone, name=f"col{i}"))
        P.append(k.box(f"cap{i}", (1.7, 1.7, 0.5), (x, y, hh + 0.25), stone))
    for i, (x, y) in enumerate(((-4, -10), (4, -10.5))):
        P.append(A2.fluted_pillar((x, C.y + y + 4, 0), h=9.5, r=0.62, m=stone, name=f"front{i}"))
    fall = A2.fluted_pillar((0, 0, 0), h=7.0, r=0.55, m=stone, name="fallen")
    fall.location = (4.5, C.y - 1.5, 0.55)
    fall.rotation_euler = (math.radians(86), 0, math.radians(70))
    P.append(fall)
    P.append(k.box("lintel", (9, 1.4, 1.0), (C.x - 2, C.y + 10.5, 9.6), stone, rot=(0, -4, 0)))
    k.tag(P, "pillars")
    # floating debris
    D = [k.box(f"deb{i}", (s, s * 0.8, s * 0.6), (C.x + rnd.uniform(-7, 7), C.y + rnd.uniform(-4, 4), rnd.uniform(0.5, 7)),
               stone, rot=(rnd.uniform(0, 90), rnd.uniform(0, 90), rnd.uniform(0, 90)))
         for i, s in enumerate([rnd.uniform(0.2, 0.7) for _ in range(30)])]
    k.tag(D, "debris")
    # villain hovering above the arena: obsidian armour, violet eyes, arms raised calling the bolt
    obs = k.mat("obsidian", (0.02, 0.015, 0.03), 0.25, metal=0.6)
    vio = k.emission("vio_eye", (0.8, 0.3, 1.0), 8.0)
    J = {"pelvis": (0, 0, 1.0), "chest": (0, 0, 1.45), "head": (0, 0, 1.78), "sL": (0.22, 0, 1.55), "eL": (0.45, 0, 1.9),
         "hL": (0.5, 0, 2.3), "sR": (-0.22, 0, 1.55), "eR": (-0.45, 0, 1.9), "hR": (-0.5, 0, 2.3),
         "pL": (0.12, 0, 0.98), "kL": (0.2, -0.15, 0.55), "fL": (0.18, 0.1, 0.1), "pR": (-0.12, 0, 0.98),
         "kR": (-0.15, -0.25, 0.6), "fR": (-0.2, 0.0, 0.15)}
    vil = A4.figure(k, J, obs, armor=obs, name="villain", s=1.4, muscle=1.2)
    V = Vector((-0.6, C.y + 2.5, 9.2))
    vil.location = V
    cape = k.ribbon("cape", [V + Vector((0, 0.15, 2.1)), V + Vector((0.4, 0.6, 1.2)), V + Vector((0.9, 1.0, 0.2))],
                    [1.0, 1.4, 1.6], k.mat("cape_m", (0.12, 0.02, 0.15), 0.6), up=(0, -1, 0.2))
    eyes = [k.sphere(f"veye{s}", 0.04, tuple(V + Vector((s * 0.06, -0.16, 2.5))), vio, seg=8) for s in (-1, 1)]
    horns = [k.cyl(f"vhorn{s}", 0.06, 0.4, tuple(V + Vector((s * 0.12, 0, 2.6))), obs, seg=8, r2=0.0, rot=(0, s * 25, 0))
             for s in (-1, 1)]
    k.tag([vil, cape] + eyes + horns, "villain")
    # violet lightning pillar from his raised hands down to the arena centre
    bm = k.emission("vbolt", (0.75, 0.35, 1.0), 6.0)
    hands = V + Vector((0, 0, 3.2))
    L = [A4.zigzag_bolt(k, tuple(hands + Vector((dx, 0, 0))), (C.x - 0.4 + dx * 2, C.y + 2.5, 0.0), bm, n=16, jitter=0.45,
                        w=0.45, seed=i, name=f"vbolt{i}") for i, dx in enumerate((-0.2, 0.0, 0.25))]
    L.append(A4.zigzag_bolt(k, tuple(hands + Vector((0, 0, 14))), tuple(hands), bm, n=10, jitter=0.6, w=0.35, seed=9,
                            name="sky_bolt"))
    k.tag(L, "lightning")
    col = k.cyl("pillar_glow", 1.3, 12.0, (C.x - 0.4, C.y + 2.5, 0), k.glow_falloff("colm", (0.6, 0.3, 1.0), 1.4, 1.5), seg=24)
    col.visible_shadow = False
    k.tag(col, "lightning")
    k.tag(k.sphere("strike", 1.3, (C.x - 0.4, C.y + 2.5, 0.2), k.emission("strike_m", (0.95, 0.85, 1.0), 6.0), seg=16,
                   scale=(1.6, 1.6, 0.5)), "lightning")
    # Arjuna braced in the slash follow-through, cyan blade + spiral trail
    h = k.hero("arjuna", (0.9, C.y - 8.2, 0.0), face=-15, pose_name="slash_up", tag_name="arjuna")
    A3.no_hero_subsurf()
    cyan = k.emission("cyan", (0.35, 0.95, 1.0), 5.0)
    sw, grip, tip = A2.hold_sword(h, "R", length=1.1, m=cyan, name="blade")
    k.tag(sw, "arjuna")
    hp = Vector((0.9, C.y - 8.2, 0.0))
    sp = []
    for i in range(48):
        t = i / 47
        a = 5.0 * math.pi * t
        r = 1.6 - 0.6 * t
        sp.append(hp + Vector((math.cos(a) * r, math.sin(a) * r * 0.6, 7.0 - 6.5 * t)))
    trail = A3.streak(k, "spiral", sp, [0.02 + 0.22 * (i / 47) for i in range(48)], k.emission("trail", (0.4, 0.95, 1.0), 4.0),
                      tuple(cam))
    arc = k.smear(tuple(hp + Vector((0, -0.2, 1.3))), 1.25, -40, 120, width=0.35, color=(0.45, 0.95, 1.0), strength=1.5,
                  plane_rot=(90, 0, -15), name="sword_arc")
    k.tag([trail, arc], "trail")
    # light: cool dim twilight, violet strike key from behind, cyan from the blade, orange from the cracks
    k.sun(azimuth=200, elevation=12, color=(0.5, 0.55, 0.8), strength=0.6)
    k.light("POINT", (C.x - 0.4, C.y + 2.5, 3.0), color=(0.7, 0.35, 1.0), energy=40000, size=1.5)
    k.light("POINT", tuple(hp + Vector((0.6, -1.2, 1.6))), color=(0.35, 0.95, 1.0), energy=700, size=0.4)
    k.light("POINT", (C.x, C.y, 0.6), color=(1.0, 0.4, 0.1), energy=6000, size=3.0)
    k.light("POINT", (0.0, -6.5, 0.5), color=(1.0, 0.4, 0.1), energy=800, size=2.0)
    k.camera(tuple(cam), (0.2, C.y, 4.2), lens=20)
    k.post(bloom=0.6, bloom_threshold=1.0, saturation=1.1, contrast=10, vignette=0.3)
