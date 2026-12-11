"""CON-0193 Tight centered FX element study: stylized 3-tier vertical licking flame tongue over dark checkerboard."""
import math
import pathlib
import random
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Stylized Vertical Flame Tongue FX Study"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Centered 3-tier vertical licking flame tongue (core, body, outer wisps)", src="description / lighting", tags=["flame"], min=0.05, where="center"),
    dict(item="Floating detached triangular ember sparks rising above flame", src="story_purpose / vfx", tags=["embers"], min=0.002),
    dict(item="Altar/emitter base beneath the flame tongue", src="story_purpose", tags=["base"], min=0.008),
    dict(item="Dark charcoal alpha-style checkerboard backdrop", src="description / palette", tags=["backdrop"], min=0.40),
    dict(item="Static centered orthographic-like FX framing", src="camera", cam=dict(lens_min=45)),
    dict(item="Self-emissive 3-tier cream-white, sulfur-yellow, and chartreuse-olive luminance", src="lighting", visual=True),
    dict(item="Crisp cel-edged stylized 2D vector/anime flame silhouette", src="style / palette", visual=True),
]
VISUAL = {5: "pending: ready for L4 render", 6: "pending: ready for L4 render"}


def _flame_layer(k, name, h, max_w, y_off, phase, amp, color, strength):
    n = 28
    pts, ws = [], []
    for i in range(n + 1):
        t = i / n
        wave = math.sin(t * 7.5 + phase) * amp * (t ** 1.1) + math.sin(t * 14.0 + phase * 1.7) * amp * 0.25 * t
        pts.append((wave, y_off, 0.16 + t * h))
        env = math.sin(math.pi * (t ** 0.65)) * (1.0 - 0.35 * t)
        ws.append(max(0.01, max_w * env))
    m = k.emission(name + "_m", color, strength)
    o = k.ribbon(name, pts, ws, m, up=(0, -1, 0))
    o.visible_shadow = False
    return o


def build(k):
    import bpy
    import bmesh
    import _agent3
    rnd = random.Random(93)
    k.render_setup(samples=20, style="anime", exposure=-0.1)
    k.world_sky(zenith=(0.04, 0.04, 0.045), horizon=(0.06, 0.06, 0.065), ground=(0.03, 0.03, 0.035), strength=0.35)

    # Dark charcoal alpha-style checkerboard backdrop & plinth floor
    chk = _agent3.checker_mat("alpha_grid", (0.045, 0.045, 0.05), (0.105, 0.105, 0.115), scale=10.0, rough=0.95, spec=0.05)
    bg = k.plane("fx_backdrop", 12, 8, (0.0, 2.5, 1.3), chk, rot=(90, 0, 0))
    fl = k.plane("fx_floor", 12, 12, (0.0, 0.0, 0.0), k.mat("dark_floor", (0.035, 0.035, 0.04), rough=0.95))
    k.tag(bg, "backdrop")
    k.tag(fl, "backdrop")

    # Small dark ritual altar / emitter base
    base_m = k.mat("altar_base", (0.08, 0.075, 0.07), rough=0.7, metal=0.3)
    base = k.cyl("emitter_base", 0.38, 0.16, (0.0, 0.0, 0.0), base_m, seg=24, r2=0.28)
    k.tag(base, "base")

    # 3-tier cel-edged vertical licking flame tongue (outer chartreuse-olive -> mid sulfur-yellow -> inner cream-white)
    outer_main = _flame_layer(k, "flame_outer", h=1.88, max_w=0.68, y_off=0.04, phase=0.2, amp=0.14,
                              color=(0.56, 0.86, 0.14), strength=4.5)
    outer_wisp_l = _flame_layer(k, "wisp_l", h=1.45, max_w=0.24, y_off=0.03, phase=1.4, amp=0.22,
                                color=(0.52, 0.80, 0.12), strength=4.2)
    outer_wisp_l.location.x = -0.18
    outer_wisp_r = _flame_layer(k, "wisp_r", h=1.35, max_w=0.22, y_off=0.03, phase=-1.1, amp=0.20,
                                color=(0.52, 0.80, 0.12), strength=4.2)
    outer_wisp_r.location.x = 0.17
    mid_body = _flame_layer(k, "flame_mid", h=1.48, max_w=0.46, y_off=0.0, phase=0.35, amp=0.10,
                            color=(0.95, 0.94, 0.18), strength=7.5)
    inner_core = _flame_layer(k, "flame_core", h=0.98, max_w=0.24, y_off=-0.03, phase=0.5, amp=0.05,
                              color=(1.0, 0.98, 0.82), strength=13.0)
    for o in (outer_main, outer_wisp_l, outer_wisp_r, mid_body, inner_core):
        k.tag(o, "flame")

    # Floating detached triangular ember flecks
    em_y = k.emission("ember_tri_y", (0.96, 0.95, 0.22), 10.0)
    em_c = k.emission("ember_tri_c", (0.62, 0.90, 0.18), 7.5)
    for i in range(14):
        bm = bmesh.new()
        s = rnd.uniform(0.03, 0.065)
        v0 = bm.verts.new((-s * 0.5, 0, 0))
        v1 = bm.verts.new((s * 0.5, 0, 0))
        v2 = bm.verts.new((rnd.uniform(-0.02, 0.02), 0, s * 1.9))
        bm.faces.new((v0, v1, v2))
        tri = k.mesh_obj(f"ember_tri_{i}", bm, em_y if i % 2 == 0 else em_c)
        tri.location = (rnd.uniform(-0.48, 0.48), -0.04, rnd.uniform(1.15, 2.22))
        tri.rotation_euler = (0, math.radians(rnd.uniform(-22, 22)), 0)
        tri.visible_shadow = False
        k.tag(tri, "embers")

    # Subtle bounce light on base
    k.light("POINT", (0.0, -0.35, 0.85), color=(0.92, 0.95, 0.28), energy=45, size=0.3)

    k.camera((0.0, -6.2, 1.25), (0.0, 0.0, 1.25), lens=55)
    k.post(bloom=0.75, bloom_threshold=0.85, posterize=8, ink=0.7, ink_color=(0.04, 0.05, 0.02), contrast=10, vignette=0.25)
