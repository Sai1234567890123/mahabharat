"""CON-0131 Karna's inner monologue: eye-level medium close-up of Karna as a deep charcoal silhouette raising his right
hand, gold bangles at the wrist, framed inside a fiery solar ring of light; saturated orange volumetric haze, ember
sparks drifting, a shallow depth of field. Surya-lineage motif, mythic-noir mood."""
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Karna in the Ring of Surya"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Karna medium close-up silhouette, centred", src="original_shot_description", tags=["karna"], min=0.08, where="center"),
    dict(item="Raised hand with gold bangles", src="original_shot_description", tags=["bangles"], min=0.002),
    dict(item="Glowing fiery solar ring framing him", src="original_shot_description / vfx_elements", tags=["ring"], min=0.02),
    dict(item="Glowing ember sparks drifting through the haze", src="palette / atmosphere", tags=["embers"], min=0.002),
    dict(item="Eye-level shallow-DOF framing", src="camera_plan", cam=dict(pitch_min=-6, pitch_max=6, z_min=1.3, z_max=1.9, dof=True)),
    dict(item="Saturated orange volumetric haze with fiery ring backlight; neon-orange, amber, charcoal palette", src="lighting_plan / palette", visual=True),
    dict(item="Introspective mythic-noir mood (Blade Runner 2049 x 300 hybrid chiaroscuro)", src="story_purpose / art_style", visual=True),
]
VISUAL = {
    5: "pass: saturated orange haze filling the frame with a fiery double solar ring behind Karna; amber and neon-orange dominate, charcoal only in his silhouette",
    6: "partial: the raised hand with gold bangles and backlit silhouette give a quiet mythic mood, but the haze lifts the blacks so the noir chiaroscuro is soft; embers read as large bright hexagon bokeh",
}


def _p_hand_raise(h):
    """right hand raised before the face, palm out, left arm low"""
    from moves import arm, DOWN
    arm(h, "R", (0.45, -0.35, 0.55), (0.05, -0.35, 0.95), (0.0, -0.25, 1.0))
    arm(h, "L", *DOWN)
    h.fingers("R", 10, spread=20); h.fingers("L", 60)
    h.turn("head", "X", 8)


def build(k):
    import bpy
    from mathutils import Vector
    import _agent2 as A
    k.POSES["hand_raise"] = _p_hand_raise
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.35, 0.1, 0.02), horizon=(1.0, 0.42, 0.08), ground=(0.15, 0.06, 0.02), strength=1.2)
    cam = Vector((0.15, -2.6, 1.6))
    sil = k.mat("charcoal", (0.03, 0.025, 0.022), 0.45, spec=0.6)
    h = k.hero("karna", (0, 0, 0), face=0, pose_name="hand_raise", silhouette=sil, tag_name="karna")
    bpy.context.view_layer.update()
    # gold bangles stacked on the raised wrist
    wp, wd = A.hand_pos(h, "R")
    gold = k.mat("bangle_m", (1.0, 0.7, 0.3), 0.2, metal=1.0, emit=(1.0, 0.6, 0.2), emit_strength=1.5)
    B = []
    for i in range(3):
        p = wp - wd * (0.03 + 0.035 * i)
        t = k.torus(f"bangle{i}", 0.045, 0.008, tuple(p), gold, seg=32, minor=6)
        t.rotation_euler = wd.to_track_quat("Z", "Y").to_euler()
        B.append(t)
    k.tag(k.join(B, "bangles"), "bangles")
    # fiery solar ring behind him (thin hot rings, not a filled disc) and a soft sun glow far behind
    ring_c = (0.0, 2.2, 1.75)
    R = [k.torus("ring_a", 1.05, 0.045, ring_c, k.emission("ring_m", (1.0, 0.62, 0.2), 9.0), rot=(90, 0, 0), seg=128, minor=8),
         k.torus("ring_b", 1.2, 0.018, (0, 2.25, 1.75), k.emission("ring2_m", (1.0, 0.4, 0.08), 6.0), rot=(90, 0, 0), seg=128, minor=6)]
    ro = k.join(R, "ring"); ro.visible_shadow = False
    k.tag(ro, "ring")
    k.tag(k.disc("sun_glow", 2.6, (0, 6.0, 1.75), k.glow_falloff("glow_m", (1.0, 0.45, 0.1), 1.4, 1.4), rot=(90, 0, 0), seg=64), "glow")
    # charred field behind, out of focus
    k.ground(size=300, c1=(0.12, 0.05, 0.02), c2=(0.2, 0.09, 0.04), scale=0.5, bump=0.3)
    k.tag(A.embers((0, 0.5, 1.6), (1.6, 2.0, 1.0), n=140, color=(1.0, 0.55, 0.15), strength=14, seed=31, name="embers"), "embers")
    # backlight rims from behind on both sides + faint warm bounce on the front
    k.light("SPOT", (1.2, 2.0, 2.2), color=(1.0, 0.55, 0.2), energy=1500, size=0.3, target=(0, 0, 1.6), spot=35)
    k.light("SPOT", (-1.2, 2.0, 2.0), color=(1.0, 0.45, 0.15), energy=1200, size=0.3, target=(0, 0, 1.6), spot=35)
    k.light("POINT", (0, -1.5, 0.6), color=(1.0, 0.5, 0.2), energy=15, size=0.5)
    k.camera(tuple(cam), (0, 0, 1.68), lens=42, dof_target=(0, 0, 1.6), fstop=2.0)
    k.post(mist=(3, 20, (1.0, 0.45, 0.12), 0.4), bloom=0.5, grain=0.05, vignette=0.35, saturation=1.15, contrast=12)
