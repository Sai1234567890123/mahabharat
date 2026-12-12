"""REF-0381 Karna's Surya-tej awakening (reel rebuild, original scene, 9:16 anime): tight straight-on eye-level close-up
of young Karna against a deep crimson backdrop, his face lit red from below, stylised orange-red fire trails streaming
horizontally from both eyes, a faint golden sun aura behind his head and a crisp gold rim on crown and earrings; violet-
black falloff at the edges."""
import math
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Karna's eyes take fire"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Karna close-up portrait, face filling the frame", src="middle_beats / shot_scale", tags=["karna"], min=0.18),
    dict(item="Orange-red fire trails streaming from both eyes", src="vfx_elements / middle_beats", tags=["flames"], min=0.01),
    dict(item="Deep red backdrop", src="middle_beats / lighting", tags=["backdrop"], min=0.2),
    dict(item="Golden sun aura behind his head", src="lighting / vfx_elements", tags=["aura"], min=0.01),
    dict(item="Straight-on eye-level close-up", src="camera_angle", cam=dict(pitch_min=-8, pitch_max=8)),
    dict(item="Dramatic red-lit face, self-illuminated eye flames, gold rim light", src="lighting", visual=True),
    dict(item="Crimson, fiery orange, metallic gold, violet-black; smoldering wrath", src="palette / atmosphere", visual=True),
]
VISUAL = {5: "partial: face hard-lit crimson against a red backdrop, self-lit eye glows with trails streaming sideways, gold aura and rim on the crown; the trails read as smooth peach beams (bloom + posterize flatten them), not ragged flame wisps",
          6: "pass: crimson, fiery orange and metallic gold with violet-black falloff at the frame edges; smouldering wrath reads (series Karna model, bearded rather than young)"}


def build(k):
    import bpy
    import random
    from mathutils import Vector
    import _agent5 as A
    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.02, 0.0, 0.02), horizon=(0.05, 0.0, 0.02), ground=(0.01, 0.0, 0.01), strength=0.3)
    kr = k.hero("karna", (0, 0, 0), face=0, pose_name="stand")
    bpy.context.view_layer.update()
    a = A.bone_world(kr, "head")
    b = A.bone_world(kr, "head", tail=True)
    hv = b - a
    eye_c = a + hv * 0.42 + Vector((0, -0.085, -0.03))   # preview 1: 0.42 alone sat on the brow
    cam = Vector((0, eye_c.y - 0.95, eye_c.z - 0.02))
    # crimson backdrop with a darker violet-black edge falloff
    bg = A.gradient_emit("red_bg", (0.08, 0.0, 0.03), (0.55, 0.03, 0.02), strength=1.2, axis="Z", lo=-1.5, hi=1.5)
    k.tag(k.plane("backdrop", 4, 4, (0, 1.2, eye_c.z), bg, rot=(90, 0, 0)), "backdrop")
    # golden sun aura behind the head
    au = k.disc("aura", 0.26, (0, 0.9, eye_c.z + 0.14), k.glow_falloff("aura_m", (1.0, 0.62, 0.15), 1.1, 2.5), rot=(90, 0, 0))
    au.visible_shadow = False
    k.tag(au, "aura")
    # fire trails: wavy tapered ribbons streaming outward and slightly up from each eye
    core = k.emission("fire_core", (1.0, 0.7, 0.2), 2.5)
    outer = k.emission("fire_outer", (1.0, 0.28, 0.02), 2.2)
    rnd = random.Random(5)
    for sx in (-1, 1):
        e = eye_c + Vector((sx * 0.033, -0.01, 0.0))
        for j, (m, w0, amp, ln) in enumerate(((outer, 0.013, 0.02, 0.42), (outer, 0.01, 0.03, 0.34), (core, 0.006, 0.012, 0.3))):
            ph = rnd.uniform(0, 6)
            pts, ws = [], []
            n = 14
            for i in range(n + 1):
                t = i / n
                pts.append((e.x + sx * ln * t, e.y - 0.02 + 0.05 * t, e.z + 0.05 * t * t + amp * t * math.sin(ph + t * 9)))
                ws.append(w0 * (0.35 + 1.0 * math.sin(math.pi * min(1.0, t * 1.4 + 0.15))) + 0.003)
            f = k.ribbon(f"flame{sx}_{j}", pts, ws, m, up=(0, 1, 0))
            f.visible_shadow = False
            k.tag(f, "flames")
        g = k.sphere(f"eyeglow{sx}", 0.008, tuple(e), core, seg=10)
        k.tag(g, "flames")
        k.light("POINT", tuple(e + Vector((0, -0.06, 0))), (1.0, 0.4, 0.1), 0.6, 0.02)
    # red key from below-front, gold rim from behind
    k.light("AREA", (0.3, eye_c.y - 0.8, eye_c.z - 0.5), (1.0, 0.12, 0.06), 40, 0.6, target=tuple(eye_c))
    for sx in (-1, 1):
        k.light("AREA", (sx * 0.6, eye_c.y + 0.6, eye_c.z + 0.4), (1.0, 0.7, 0.3), 30, 0.4, target=tuple(eye_c))
    k.camera(tuple(cam), tuple(eye_c + Vector((0, 0, -0.06))), lens=60)
    k.post(bloom=0.5, bloom_threshold=0.9, posterize=10, ink=0.8, vignette=0.4, saturation=1.15)
