"""REF-0207 Vishwaroopa Darshan moodboard (reel rebuild, original scene): front-facing iconic painted portrait of
Krishna's cosmic form, celestial-blue multi-armed torso with golden inner radiance, fanned rows of golden-crowned heads
behind, an outer ring of dark fiery-eyed heads with blazing jagged mouths devouring tiny warriors, against an obsidian
void; floating gold embers. Painterly (kuwahara) Indian devotional-painting look. No text overlays."""
import math
import pathlib
import random
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Vishwaroopa: the Many-Headed Cosmic Form in the Void"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Celestial-blue multi-armed cosmic Krishna, front-facing", src="middle_beats / camera_angle", tags=["vishvarupa", "vr_arms"], min=0.03),
    dict(item="Fanned rows of golden-crowned divine heads", src="middle_beats (048-066)", tags=["crowned_heads"], min=0.03),
    dict(item="Fiery-eyed heads with blazing jagged mouths", src="end_beats (073-090)", tags=["fire_mouths"], min=0.01),
    dict(item="Tiny warriors being devoured", src="end_beats", tags=["warriors"], min=0.002),
    dict(item="Golden radiance halo rings behind the head", src="lighting", tags=["halo"], min=0.004),
    dict(item="Floating golden embers / dust", src="vfx_elements", tags=["embers"], min=0.002),
    dict(item="Golden inner radiance against a pitch-black cosmic void, blazing mouth interiors", src="lighting / atmosphere", visual=True),
    dict(item="Saffron/gold, Vishnu blue, crimson, hellfire orange over obsidian black; painted brushwork", src="palette / art_style", visual=True),
]
VISUAL = {6: "partial: golden radiance glows behind the blue multi-armed form with black starry void at the sides and a blazing orange maw at the bottom; the outer ring of dark fierce heads mostly falls outside the 9:16 crop (only fiery eyes and mouths at the top corners), so the 'cosmic terror' beat is weaker than the awe beat",
          7: "partial: Vishnu blue, saffron/gold and hellfire orange over black read clearly with kuwahara brush smoothing; crowned heads are simple onion-like spheres with cone crowns, and the helper's re-skinned rig is one flat blue emission (no painted ornament detail)"}
CAM = (0.0, -3.6, 1.45)


def build(k):
    import bpy
    from mathutils import Vector
    import _agent2
    import _agent5
    rnd = random.Random(207)
    k.render_setup(samples=20, style="painterly", exposure=-0.4)
    k.world_sky(zenith=(0.004, 0.003, 0.006), horizon=(0.02, 0.008, 0.006), ground=(0.0, 0.0, 0.0), strength=1.0, stars=0.4)
    blue = _agent5.rim_emit("vr_blue", base=(0.03, 0.12, 0.55), rim=(1.0, 0.7, 0.22), strength=1.1, rim_strength=2.4, blend=0.3)
    gold_e = k.emission("vr_gold", (1.0, 0.68, 0.2), 3.0)
    h, parts = _agent5.vishvarupa(k, (0, 0, 0), 1.0, blue, arms=4, ring_m=gold_e, chakra_m=gold_e)
    for o in parts["arms"]:
        k.tag(o, "vr_arms")
    for o in parts["halo"]:
        k.tag(o, "halo")
    hp = _agent2.head_pos(h)
    # inner golden radiance disc behind the body
    rad = k.disc("radiance", 0.95, (hp.x, hp.y + 0.6, hp.z - 0.1), k.glow_falloff("radiance_m", (1.0, 0.6, 0.15), 0.7, 2.4),
                 rot=(90, 0, 0))
    rad.visible_shadow = False
    k.tag(rad, "halo")
    # rows of golden-crowned heads fanned in arcs behind and above the central head
    skin = [k.mat("head_blue", (0.05, 0.16, 0.6), 0.5), k.mat("head_gold", (0.8, 0.5, 0.15), 0.4, metal=0.5),
            k.mat("head_ochre", (0.6, 0.3, 0.1), 0.5)]
    crown = k.mat("crown_gold", (1.0, 0.7, 0.2), 0.25, metal=1.0, emit=(1.0, 0.6, 0.15), emit_strength=0.6)
    eye_gold = k.emission("eye_gold", (1.0, 0.85, 0.5), 6)
    C = []
    for row, (R, n, s, a0, a1) in enumerate(((0.55, 7, 0.13, 25, 155), (0.95, 11, 0.15, 10, 170))):
        for i in range(n):
            a = math.radians(a0 + (a1 - a0) * i / (n - 1))
            c = Vector((hp.x + math.cos(a) * R, hp.y + 0.15 + 0.15 * row, hp.z + 0.05 + math.sin(a) * R * 0.85))
            m = skin[(i + row) % 3]
            C.append(k.sphere(f"ch{row}_{i}", s, tuple(c), m, seg=16, scale=(0.85, 0.85, 1.0)))
            C.append(k.cyl(f"chc{row}_{i}", s * 0.7, s * 1.3, tuple(c + Vector((0, 0, s * 0.7))), crown, seg=10, r2=s * 0.15))
            for sx in (-1, 1):
                C.append(k.sphere(f"che{row}_{i}{sx}", s * 0.12, tuple(c + Vector((sx * s * 0.35, -s * 0.8, s * 0.15))), eye_gold, seg=6))
    for o in C:
        k.tag(o, "crowned_heads")
    # outer ring: dark fierce heads with fiery eyes and blazing jagged mouths
    dark = k.mat("fierce", (0.05, 0.02, 0.03), 0.6)
    fire_e = k.emission("eye_fire", (1.0, 0.3, 0.05), 14)
    mouth_m = k.emission("mouth_fire", (1.0, 0.38, 0.06), 4)
    tooth = k.mat("teeth", (0.9, 0.85, 0.7), 0.4)
    F, M = [], []
    for i in range(13):
        a = math.radians(-20 + 220 * i / 12)
        c = Vector((hp.x + math.cos(a) * 1.5, hp.y + 0.5, hp.z - 0.1 + math.sin(a) * 1.3))
        s = 0.24
        F.append(k.sphere(f"fh{i}", s, tuple(c), dark, seg=16, scale=(1.0, 0.8, 1.05)))
        for sx in (-1, 1):
            M.append(k.sphere(f"fe{i}{sx}", s * 0.13, tuple(c + Vector((sx * s * 0.38, -s * 0.78, s * 0.25))), fire_e, seg=6))
        # jagged mouth: glowing slot ringed by white fangs
        mc = c + Vector((0, -s * 0.8, -s * 0.35))
        M.append(k.sphere(f"fm{i}", s * 0.45, tuple(mc), mouth_m, seg=10, scale=(1.0, 0.3, 0.55)))
        for t in range(5):
            x = (t - 2) * s * 0.18
            for up in (1, -1):
                F.append(k.cyl(f"ft{i}_{t}{up}", s * 0.05, s * 0.2, tuple(mc + Vector((x, -0.03, up * s * 0.24))), tooth, seg=4,
                               r2=0.002, rot=(0 if up < 0 else 180, 0, 0)))
    for o in F:
        k.tag(o, "fierce_heads")
    for o in M:
        k.tag(o, "fire_mouths")
    # a great blazing maw below the chest, tiny warrior silhouettes tumbling into it
    maw = k.sphere("maw", 0.55, (hp.x, hp.y - 0.2, 0.35), k.emission("maw_fire", (1.0, 0.3, 0.04), 2.2), seg=24, scale=(1.3, 0.35, 0.5))
    k.tag(maw, "fire_mouths")
    for t in range(9):
        a = math.radians(t * 40)
        x = hp.x + math.cos(a) * 0.62
        z = 0.35 + math.sin(a) * 0.25
        k.tag(k.cyl(f"fang{t}", 0.05, 0.22, (x, hp.y - 0.32, z), tooth, seg=4, r2=0.003,
                    rot=(0, 0, 0) if math.sin(a) < 0 else (180, 0, 0)), "fierce_heads")
    sil = k.emission("warrior_sil", (0.0, 0.0, 0.0), 0.0)
    W = []
    for t in range(7):
        x, z = rnd.uniform(-0.75, 0.75), rnd.uniform(0.2, 0.75)
        s = rnd.uniform(0.09, 0.15)
        P = [k.cyl(f"w{t}_body", s * 0.18, s * 0.6, (0, 0, 0), sil, seg=6), k.sphere(f"w{t}_head", s * 0.12, (0, 0, s * 0.72), sil, seg=6),
             k.cyl(f"w{t}_armL", s * 0.06, s * 0.45, (0, 0, s * 0.5), sil, seg=4, rot=(0, 140, 0)),
             k.cyl(f"w{t}_armR", s * 0.06, s * 0.45, (0, 0, s * 0.5), sil, seg=4, rot=(0, -140, 0))]
        w = k.join(P, f"warrior{t}")
        w.location = (x, hp.y - 0.45, z)
        w.rotation_euler = (0, math.radians(rnd.uniform(-70, 70)), 0)
        W.append(w)
    for o in W:
        k.tag(o, "warriors")
    # golden embers
    k.tag(k.motes((0, -0.3, 1.4), (1.6, 0.6, 1.4), n=220, r=(0.004, 0.012), color=(1.0, 0.75, 0.3), strength=10, seed=5,
                  name="embers"), "embers")
    # warm gold key on the heads so crowns catch light
    k.light("AREA", (0, -2.5, 3.0), color=(1.0, 0.75, 0.4), energy=120, size=2, target=(0, 0, 1.8))
    k.light("POINT", (0, -0.8, 0.4), color=(1.0, 0.4, 0.08), energy=40, size=0.3)
    k.camera(CAM, (0.0, 0.0, 1.5), lens=40)
    k.post(bloom=0.5, bloom_threshold=1.0, kuwahara=5, vignette=0.35, saturation=1.2, contrast=10)
