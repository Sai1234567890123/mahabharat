"""REF-0215 Maya warfare in a rain-soaked palace lane: low symmetrical street-level 9:16 duel. Karna, spear braced
with a violet-glowing blade, stands over-the-shoulder at lower right; down the lane the rakshasa sorcerer Alambusha
hovers amid neon-purple talisman cards and golden ground seals, and behind him rises his Maya summon: a towering
translucent cyan rakshasa spirit lunging a clawed hand. Crimson lacquered lattice screens and red lanterns line both
sides, wet slate paving mirrors the crimson / teal / violet light, thin rain falls. Stylized painted 3D (Arcane-like)."""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Karna against Alambusha's Maya Spirit"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Spear warrior (Karna) braced with a glowing purple blade", src="end_beats / start_beats", tags=["karna"],
         min=0.03),
    dict(item="Towering translucent cyan spirit summon behind the sorcerer", src="middle_beats / vfx_elements",
         tags=["spirit"], min=0.08),
    dict(item="Hovering sorcerer forming seals", src="middle_beats", tags=["sorcerer"], min=0.004),
    dict(item="Glowing purple talisman cards and golden seals", src="vfx_elements / start_beats", tags=["talismans"],
         min=0.003),
    dict(item="Crimson lattice screens and lanterns lining the lane", src="start_beats / lighting", tags=["street"],
         min=0.12),
    dict(item="Wet slate stone paving reflecting the light", src="lighting / palette", tags=["paving"], min=0.08),
    dict(item="Upward street-level angle on the giant summon", src="camera_angle", cam=dict(pitch_min=6)),
    dict(item="Wet night: warm crimson lantern glow vs cold teal spirit light and violet rims, in rain",
         src="lighting / palette / atmosphere", visual=True),
]
VISUAL = {
    7: "partial: crimson lattice screens and red lanterns vs a cold teal spirit glow mirrored in the wet paving, with violet talismans and thin rain; the spirit reads as a glowing cyan mass more than a clear rakshasa, Karna is mostly a backlit silhouette, and the violet spear blade is small",
}
# spirit = _agent1.rakshasa bust re-skinned with _agent4.spectral_mat; sorcerer (Alambusha) = primitive figure, no rig


def build(k):
    import bpy
    from mathutils import Vector
    import _agent1 as A1
    import _agent2 as A2
    import _agent3 as A3
    import _agent4 as A4
    import _agent5 as A5
    rnd = random.Random(215)
    k.render_setup(samples=20, style="painterly", exposure=0.0)
    k.world_sky(zenith=(0.01, 0.015, 0.03), horizon=(0.05, 0.07, 0.1), ground=(0.02, 0.02, 0.03), strength=0.8)
    cam = Vector((0.9, -7.0, 0.8))
    # wet slate paving
    pav = A5.wet_mat("paving", color=(0.03, 0.04, 0.06), rough=0.12, puddle=True, scale=0.3)
    k.tag(k.plane("paving", 14, 60, (0, 14, 0.0), pav), "paving")
    # lane buildings: dark wood walls, crimson glowing screens behind dark lattice, eaves, lanterns
    wood = k.mat("wood", (0.05, 0.025, 0.02), 0.6)
    red = k.emission("shoji", (0.9, 0.1, 0.05), 1.3)
    lan = k.emission("lantern", (1.0, 0.25, 0.08), 4.0)
    S = []
    for side in (-1, 1):
        x = side * 4.2
        S.append(k.box(f"wall{side}", (0.6, 44, 4.6), (x + side * 0.3, 16, 2.3), wood))
        S.append(k.box(f"eave{side}", (2.2, 44, 0.25), (x - side * 0.4, 16, 4.7), wood, rot=(0, side * 12, 0)))
        S.append(k.box(f"upper{side}", (0.6, 44, 3.0), (x + side * 0.8, 16, 6.3), wood))
        for i in range(9):
            y = -3 + i * 4.0
            S.append(k.box(f"panel{side}{i}", (0.05, 3.0, 2.6), (x - side * 0.02, y, 1.9), red))
            lat = A3.lattice(k, (x - side * 0.1, y - 1.5), (x - side * 0.1, y + 1.5), 2.6, wood, cell=0.45, bar=0.05,
                             depth=0.06, base=0.6, name=f"lat{side}{i}")
            S.append(lat)
            S.append(k.box(f"post{side}{i}", (0.25, 0.25, 4.6), (x - side * 0.15, y + 2.0, 2.3), wood))
            l = k.sphere(f"lan{side}{i}", 0.28, (x - side * 0.9, y + 2.0, 3.6), lan, seg=12, scale=(1, 1, 1.3))
            S.append(l)
    k.tag(S, "street")
    for i, y in enumerate((-1, 7, 15)):
        for side in (-1, 1):
            k.light("POINT", (side * 3.2, y, 3.4), color=(1.0, 0.2, 0.08), energy=350, size=0.3)
    # Karna braced at lower right, spear angled up the lane
    h = k.hero("karna", (1.3, -3.0, 0.0), face=160, pose_name="braced", tag_name="karna")
    A3.no_hero_subsurf()
    bpy.context.view_layer.update()
    hr, _ = A2.hand_pos(h, "R")
    hl, _ = A2.hand_pos(h, "L")
    g = (hr + hl) / 2
    d = (Vector((-0.2, 6.0, 2.6)) - g).normalized()
    shaft = k.cyl("spear_shaft", 0.03, 2.6, (0, 0, 0), k.mat("spear_wood", (0.12, 0.06, 0.03), 0.5), seg=8)
    shaft.location = g - d * 0.8
    shaft.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    vio = k.emission("spear_blade", (0.75, 0.3, 1.0), 6.0)
    blade = k.cyl("spear_blade", 0.07, 0.6, (0, 0, 0), vio, seg=8, r2=0.0)
    blade.location = g + d * 1.8
    blade.rotation_euler = shaft.rotation_euler
    trail = A3.streak(k, "blade_trail", [g + d * 1.9 + Vector((0.8, -0.2, -0.9)), g + d * 2.0 + Vector((0.3, 0, -0.2)),
                                         g + d * 2.1], [0.02, 0.12, 0.05], k.emission("vtrail", (0.7, 0.3, 1.0), 2.5), tuple(cam))
    k.tag([shaft, blade, trail], "karna")
    # sorcerer hovering mid-lane, hands up in a seal
    robe = k.mat("robe", (0.04, 0.04, 0.05), 0.7)
    skin = k.mat("rk_skin", (0.12, 0.2, 0.17), 0.6)
    J = {"pelvis": (0, 0, 1.0), "chest": (0, 0, 1.45), "head": (0, 0, 1.78), "sL": (0.22, 0, 1.55), "eL": (0.3, -0.25, 1.4),
         "hL": (0.05, -0.35, 1.65), "sR": (-0.22, 0, 1.55), "eR": (-0.3, -0.25, 1.4), "hR": (-0.05, -0.35, 1.68)}
    so = A4.figure(k, J, skin, cloth=robe, armor=robe, name="sorcerer", s=1.1)
    SP = Vector((-0.2, 7.0, 1.2))
    so.location = SP
    skirt = k.cyl("sorc_robe", 0.55, 1.2, tuple(SP + Vector((0, 0, -0.1))), robe, seg=16, r2=0.22)
    hat = k.cyl("sorc_hat", 0.55, 0.3, tuple(SP + Vector((0, 0, 2.02))), k.mat("hat", (0.35, 0.28, 0.15), 0.8), seg=16, r2=0.05)
    eyes = [k.sphere(f"seye{s}", 0.03, tuple(SP + Vector((s * 0.05, -0.13, 1.98))), k.emission("seye_m", (0.4, 1.0, 1.0), 8.0),
                     seg=6) for s in (-1, 1)]
    k.tag([so, skirt, hat] + eyes, "sorcerer")
    # talisman cards (neon purple) swirling and flying at Karna; golden seals on the paving
    tal = k.emission("talisman", (0.85, 0.3, 1.0), 4.0)
    T = []
    for i in range(14):
        t = i / 13
        p = SP + Vector((0, 0, 1.4)) + (Vector((1.3, -3.0 - 6 * t, 0.2)) * t) + Vector((rnd.uniform(-1.2, 1.2), rnd.uniform(-1, 1),
                                                                                       rnd.uniform(-0.6, 0.9)))
        T.append(k.plane(f"tal{i}", 0.22, 0.42, tuple(p), tal, rot=(90 + rnd.uniform(-30, 30), rnd.uniform(-30, 30),
                                                                     rnd.uniform(-40, 40))))
    gold = k.emission("seal", (1.0, 0.72, 0.2), 3.0)
    for i, r in enumerate((0.9, 1.5, 2.2)):
        T.append(k.torus(f"seal{i}", r, 0.035, (SP.x, SP.y, 0.03), gold, seg=64, minor=4))
    for i in range(8):
        a = 2 * math.pi * i / 8
        T.append(k.box(f"seal_glyph{i}", (0.4, 0.06, 0.02), (SP.x + math.cos(a) * 1.85, SP.y + math.sin(a) * 1.85, 0.03), gold,
                       rot=(0, 0, math.degrees(a) + 90)))
    k.tag(T, "talismans")
    # Maya summon: giant translucent cyan rakshasa bust lunging a claw toward Karna
    sp_m = A4.spectral_mat("spirit", color=(0.1, 0.9, 1.0), strength=4.0, base=0.06, blend=0.35)
    g1 = A1.rakshasa(k, (0.0, 13.0, -0.5), s=2.6, face=0, name="spirit", reach=(0.9, -1.8, 0.9))
    k.set_mat(g1, sp_m)
    k.tag(g1, "spirit")
    k.light("POINT", (0.0, 11.0, 6.0), color=(0.2, 0.9, 1.0), energy=9000, size=2.0)
    k.light("POINT", (0.6, 3.0, 2.0), color=(0.7, 0.3, 1.0), energy=600, size=0.5)
    # rain
    k.tag(A2.rain((0.5, 4.0, 4.0), (4.5, 10.0, 4.0), n=450, length=(0.3, 0.8), slant=(0.06, 0, -1),
                  color=(0.7, 0.85, 0.95), strength=1.2, width=0.01, seed=3), "rain")
    for o in bpy.data.objects:
        if o.type == "LIGHT" and o.data.type == "POINT":
            o.visible_camera = False
            o.visible_glossy = False
    k.camera(tuple(cam), (0.0, 10.0, 4.6), lens=22)
    k.post(kuwahara=4, bloom=0.5, bloom_threshold=1.0, saturation=1.15, contrast=8, vignette=0.3)
