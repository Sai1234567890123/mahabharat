"""CON-0193 FX element study: one vertical licking flame tongue, centred and isolated over a dark charcoal alpha
checkerboard, straight-on orthographic sprite view. Flat cel flame in three luminance tiers (cream-white teardrop
core, sulfur-yellow body, translucent chartreuse-olive outer wisps) with crisp edges and a soft rim bloom, plus a few
detached ember triangles rising. Reusable recipe for yajna/havan altar flames and Agneyastra arrow-tip fire."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "FX: The Agni Flame Tongue Sprite"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Vertical licking flame tongue, tight and centred", src="description / camera", tags=["flame"], min=0.08,
         where="center"),
    dict(item="White-hot inner teardrop core", src="lighting / palette", tags=["core"], min=0.01, where="center"),
    dict(item="Floating detached ember triangles", src="vfx", tags=["embers"], min=0.001),
    dict(item="Dark charcoal alpha checkerboard backdrop", src="description / palette", tags=["checker"], min=0.4),
    dict(item="Straight-on locked-off orthographic sprite view", src="camera", cam=dict(pitch_min=-3, pitch_max=3)),
    dict(item="Three-tier luminance: cream-white core, sulfur-yellow body, chartreuse-olive wisps, crisp rim bloom",
         src="lighting / palette", visual=True),
    dict(item="Clean graphic cel-edged flame, zero noisy particle clutter", src="style / vfx", visual=True),
]
VISUAL = {5: "partial: cream-white core, sulfur-yellow body and olive-chartreuse wisps read as three tiers with a soft rim glow, but the outer wisp is a rounded blob more than licking tongues",
          6: "pass: flat cel-edged flame on a clean charcoal/grey checkerboard, a handful of detached ember triangles, no particle clutter"}


def build(k):
    import bpy
    import _agent3 as G
    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.02, 0.02, 0.02), horizon=(0.02, 0.02, 0.02), ground=(0.02, 0.02, 0.02), strength=0.2)
    # dark alpha checkerboard (self-lit so it stays a flat charcoal / grey grid)
    nt_m = G.checker_mat("alpha_grid", (0.09, 0.09, 0.095), (0.2, 0.2, 0.21), scale=14.0)
    b = nt_m.node_tree.nodes["Principled BSDF"]
    ck = [n for n in nt_m.node_tree.nodes if n.type == "TEX_CHECKER"][0]
    nt_m.node_tree.links.new(ck.outputs["Color"], b.inputs["Emission Color"])
    b.inputs["Emission Strength"].default_value = 1.0
    bg = k.plane("checker", 16, 9, (0, 0.5, 4.5), nt_m, rot=(90, 0, 0))
    k.tag(bg, "checker")
    # three cel tiers, each a flat flame silhouette slightly in front of the last
    outer = k.emission("flame_outer", (0.55, 0.62, 0.1), 2.0, alpha=0.75)
    mid = k.emission("flame_mid", (1.0, 0.88, 0.12), 4.0)
    core = k.emission("flame_core", (1.0, 0.97, 0.82), 9.0)
    F = [G.flame_shape(k, "wisp_outer", (0.0, 1.0), 5.6, 1.9, outer, sway=0.7, freq=2.4, phase=0.3, y=0.0),
         G.flame_shape(k, "wisp_l", (-0.55, 2.2), 3.4, 0.9, outer, sway=-0.6, freq=2.0, phase=1.4, lean=-0.4, y=0.01),
         G.flame_shape(k, "wisp_r", (0.6, 2.0), 3.0, 0.8, outer, sway=0.6, freq=1.8, phase=2.2, lean=0.5, y=0.01),
         G.flame_shape(k, "body", (0.0, 1.05), 4.6, 1.45, mid, sway=0.55, freq=2.2, phase=0.5, y=-0.02)]
    k.tag(k.join(F, "flame"), "flame")
    c = G.flame_shape(k, "core", (0.0, 1.1), 2.4, 0.85, core, sway=0.2, freq=1.5, phase=0.6, y=-0.04)
    k.tag(c, "core")
    # glow halo behind (rim bloom), and detached rising ember triangles
    halo = k.sphere("rim_glow", 1.0, (0, 0.3, 3.6), k.glow_falloff("rim_glow_m", (0.75, 0.8, 0.15), 0.3, 3.0), seg=24,
                    scale=(1.1, 0.2, 2.4))
    halo.visible_shadow = False
    k.tag(halo, "flame_glow")
    em = k.emission("ember_tri", (1.0, 0.85, 0.2), 6.0)
    k.tag(G.triangles(k, (0.0, 6.6), (1.5, 0.35), 7, (0.05, 0.12), em, seed=4, name="embers", y=-0.05), "embers")
    cam = k.camera((0, -12, 4.0), (0, 0, 4.0), lens=50)
    cam.data.type = "ORTHO"
    cam.data.ortho_scale = 11.0
    k.post(bloom=0.6, bloom_threshold=0.9, posterize=8, vignette=0.0, saturation=1.1, contrast=6)
