"""REF-0351 as a Mahabharata frame (9:16): the budget anime 'impact frame' for a Kurukshetra sword duel. Two warriors
(Arjuna and his mirrored opponent) reduced to flat black mono-colour silhouettes clash blades on a saturated red
colour-block background; a stark white impact starburst bursts at the crossed swords, black-and-white speed lines
converge on it, and a neon cyan energy trail arcs off the blade. Eye-level flat 2D framing, cel/posterized post."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))
from mathutils import Vector

TITLE = "Kurukshetra impact frame: red mono-colour clash"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Two duelling warriors as black mono-colour silhouettes", src="lighting / mahabharata_application",
         tags=["duelists"], min=0.06),
    dict(item="Stark white impact starburst at the blade clash", src="vfx_elements / lighting", tags=["impact"], min=0.01),
    dict(item="Converging speed lines", src="vfx_elements", tags=["speed"], min=0.02),
    dict(item="Neon cyan energy trail off the blade", src="vfx_elements / palette", tags=["trail"], min=0.004),
    dict(item="Flat red colour-block background swap", src="vfx_elements / palette", tags=["wash"], min=0.3),
    dict(item="Eye-level 2D anime framing", src="camera_angle", cam=dict(pitch_min=-6, pitch_max=6)),
    dict(item="Flat cel look: neon red/cyan mono-colour wash, stark black/white impact contrast", src="lighting / palette / art_style",
         visual=True),
]
VISUAL = {6: "pass: flat red colour block, pure black silhouettes, stark white starburst and black/white speed lines with one neon cyan trail; the two duelists are one baked pose mirrored, so they read as twins"}


def build(k):
    import bpy
    import _agent4 as a4
    rnd = random.Random(351)
    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.6, 0.02, 0.02), horizon=(0.6, 0.02, 0.02), ground=(0.2, 0.0, 0.0), strength=0.5)
    ink = k.emission("ink", (0.0, 0.0, 0.0), 0.0)
    # flat red colour block + darker red ground band
    red = k.emission("red_block", (0.85, 0.03, 0.03), 1.2)
    bg = k.plane("red_wash", 30, 30, (0, 6, 4), red, rot=(90, 0, 0))
    bg.visible_shadow = False
    k.tag(bg, "wash")
    band = k.emission("red_ground", (0.35, 0.0, 0.01), 1.0)
    k.tag(k.plane("ground_band", 30, 12, (0, 0, 0.0), band), "wash")
    # warrior A (Arjuna rig, black), sword raised; warrior B = A baked and mirrored (one-rig rule)
    h = k.hero("arjuna", (-0.8, 0, 0), face=90, pose_name="sword_draw", silhouette=ink, tag_name="duelists")
    s, grip, tip = a4.hold_sword(k, h, "R", 1.1, ink, name="swordA")
    k.tag(s, "duelists")
    meshes = a4.bake_hero(h)
    mirror = bpy.data.objects.new("mirror", None)
    bpy.context.scene.collection.objects.link(mirror)
    mirror.scale = (-1, 1, 1)
    root = a4.place_baked(meshes, (-0.8, 0, 0), name="warriorB")
    root.parent = mirror
    for o in root.children:
        o.data.materials.clear()
        o.data.materials.append(ink)
    s2 = s.copy()
    bpy.context.scene.collection.objects.link(s2)
    s2.parent = mirror
    k.tag(root, "duelists")
    k.tag(s2, "duelists")
    # impact point between the two blades
    ip = Vector((0.0, tip.y - 0.02, (tip.z + grip.z) / 2 + 0.25))
    white = k.emission("impact_white", (1.0, 1.0, 1.0), 2.5)
    st = []
    for i in range(14):
        a = 2 * math.pi * i / 14 + rnd.uniform(-0.1, 0.1)
        d = Vector((math.cos(a), 0, math.sin(a)))
        L = rnd.uniform(0.6, 1.4)
        st.append(k.ribbon(f"burst{i}", [tuple(ip - Vector((0, 0.1, 0))), tuple(ip + d * L - Vector((0, 0.1, 0)))],
                           [0.16, 0.0], white, up=(0, 1, 0)))
    st.append(k.disc("burst_core", 0.22, tuple(ip - Vector((0, 0.12, 0))), white, rot=(90, 0, 0), seg=24))
    for o in st:
        o.visible_shadow = False
        k.tag(o, "impact")
    # converging speed lines (black and white tapered wedges on the red block, pointing at the impact)
    for i in range(60):
        a = 2 * math.pi * i / 60 + rnd.uniform(-0.03, 0.03)
        d = Vector((math.cos(a), 0, math.sin(a)))
        r0 = rnd.uniform(1.6, 2.6)
        r1 = r0 + rnd.uniform(2.0, 4.0)
        c = Vector((ip.x, 5.9, ip.z))
        m = white if i % 3 == 0 else ink
        k.tag(k.ribbon(f"speed{i}", [tuple(c + d * r1), tuple(c + d * r0)], [rnd.uniform(0.08, 0.2), 0.0], m, up=(0, 1, 0)),
              "speed")
    # neon cyan energy trail arcing off A's blade
    cyan = k.emission("cyan_trail", (0.0, 0.9, 1.0), 2.5)
    pts, ws = [], []
    for i in range(25):
        t = i / 24
        a = math.radians(200 - 150 * t)
        pts.append((ip.x - 0.3 + math.cos(a) * 1.1, ip.y - 0.2, ip.z - 0.2 + math.sin(a) * 1.1))
        ws.append(0.14 * math.sin(math.pi * t) ** 0.6 + 0.01)
    tr = k.ribbon("trail", pts, ws, cyan, up=(0, 1, 0))
    tr.visible_shadow = False
    k.tag(tr, "trail")
    k.camera((0, -5.0, 1.0), (0, 0, 1.3), lens=36)
    k.post(posterize=8, ink=0.8, contrast=12, saturation=1.2)
