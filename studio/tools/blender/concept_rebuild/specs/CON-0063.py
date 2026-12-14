"""CON-0063 Warm Peach-Gold Subsurface Portrait Key: medium 65 mm bust of the poised royal hero turning his gaze toward
a drifting golden fish, a soft golden side-key wrapping cheek and crown, set in a cool teal underwater sanctuary with
slanting light shafts, gold fish and a translucent lotus-pink veil. Classical painterly (kuwahara)."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Warm Peach-Gold Subsurface Portrait Key"
CHECKLIST = [
    dict(item="Poised royal character in medium portrait", src="description / animation", tags=["hero"], min=0.10, where="center"),
    dict(item="Sculpted gold crown catching warm metallic highlight", src="lighting / assets", tags=["crown"], min=0.01, where="upper_half"),
    dict(item="Cool teal underwater sanctuary backdrop contrasting the warm key", src="lighting / style", tags=["backdrop"], min=0.25),
    dict(item="Translucent orange-gold fish drifting past the gaze", src="animation / vfx", tags=["fish"], min=0.004),
    dict(item="Medium 50-85 mm portrait camera with subtle DOF", src="camera", cam=dict(lens_min=50, lens_max=85, dof=True)),
    dict(item="Luminous soft golden side-key wrapping cheek & crown with peach skin warmth", src="lighting", visual=True),
    dict(item="Crimson, burnished gold, lotus pink against teal-indigo palette", src="palette", visual=True),
]
TARGET_CELL = None
VISUAL = {
    5: "partial: a soft golden side-key from frame right wraps cheek, crown and shoulder gold with no blow-out; the face reads warm ivory rather than a rich peach subsurface glow (rig skin and costume share one texture, tinted warm as a whole)",
    6: "pass: burnished gold crown and armour with red gems, lotus-pink veil at the left edge, glowing orange-gold fish and teal god-rays in a deep teal-indigo underwater sanctuary",
}


def poised_turn(h):
    """Calm poised portrait turn with lingering gaze toward the fish at frame left."""
    import moves
    moves.arm(h, "L", *moves.DOWN); moves.arm(h, "R", *moves.DOWN)
    h.turn("chest", "Z", -10)
    h.turn("head", "Z", 24)
    h.turn("head", "X", -5, keep=True)


def fish(k, name, loc, yaw, s, body_m, fin_m):
    P = [k.sphere(name + "_body", 1.0, (0, 0, 0), body_m, seg=20, scale=(0.11 * s, 0.035 * s, 0.045 * s))]
    P.append(k.ribbon(name + "_tail", [(-0.10 * s, 0, 0), (-0.16 * s, 0, 0), (-0.21 * s, 0, 0)], [0.02 * s, 0.07 * s, 0.11 * s], fin_m, up=(0, 1, 0)))
    P.append(k.ribbon(name + "_dorsal", [(-0.04 * s, 0, 0.04 * s), (0.02 * s, 0, 0.06 * s), (0.05 * s, 0, 0.04 * s)], [0.01 * s, 0.03 * s, 0.01 * s], fin_m, up=(0, 1, 0)))
    o = k.join(P, name)
    o.data.transform(__import__("mathutils").Matrix.Rotation(math.radians(yaw), 4, "Z"))
    o.location = loc
    return o


def build(k):
    import _agent1 as a1
    import _agent2 as a2
    import _agent5 as a5
    k.POSES["poised_turn"] = poised_turn
    k.render_setup(samples=20, style="painterly", exposure=0.0)
    k.world_sky(zenith=(0.02, 0.10, 0.14), horizon=(0.04, 0.16, 0.20), ground=(0.02, 0.06, 0.09), strength=0.6)

    # cool teal-indigo underwater sanctuary: graded backdrop, sunken pillars, soft slanting light shafts
    bg = k.plane("sanctum_bg", 14, 9, (0, 4.5, 1.8), a5.gradient_emit("sanctum_grad", (0.01, 0.05, 0.09), (0.06, 0.30, 0.34), 1.0,
                                                                   axis="Y", lo=-4.5, hi=4.5, noise=0.6, noise_scale=0.6), rot=(90, 0, 0))
    k.tag(bg, "backdrop")
    k.tag(k.plane("sanctum_floor", 20, 20, (0, 0, -0.01), k.mat("sanctum_floor_m", (0.03, 0.09, 0.11), rough=0.8)), "backdrop")
    pil_m = k.mat_noise("sunken_pillar", (0.03, 0.10, 0.12), (0.06, 0.16, 0.17), scale=3.0, rough=0.85, bump=0.3)
    for i, x in enumerate((-2.2, 2.4)):
        k.tag(k.cyl(f"sunken_pillar{i}", 0.28, 4.0, (x, 3.2, 0), pil_m, seg=16), "backdrop")
    shaft_m = k.emission("shaft_teal", (0.35, 0.85, 0.85), 0.45, alpha=0.35)
    for i, (x0, w) in enumerate(((-1.6, 0.35), (-0.6, 0.22), (1.3, 0.3))):
        r = k.ribbon(f"god_ray{i}", [(x0 + 0.9, 3.6, 3.8), (x0 + 0.45, 3.5, 2.2), (x0, 3.4, 0.6)], [w * 0.6, w, w * 1.5], shaft_m, up=(0, 1, 0))
        r.visible_shadow = False
        k.tag(r, "backdrop")
    k.motes((0.0, 1.6, 1.7), (1.2, 0.8, 0.5), n=30, r=(0.004, 0.008), color=(1.0, 0.8, 0.35), strength=2.0, seed=63, name="gold_dust")

    # translucent lotus-pink veil drifting across the left background
    veil_m = k.mat("pink_veil", (0.85, 0.30, 0.45), rough=0.7, alpha=0.22, emit=(0.8, 0.3, 0.45), emit_strength=0.08)
    veil = a5.drape(k, "pink_veil", 1.0, 2.6, (-1.25, 1.9, 0.4), 25, veil_m, folds=5, depth=0.10)
    k.tag(veil, "backdrop")

    # golden fish drifting at the left where his gaze falls
    body_m = k.mat("fish_gold", (1.0, 0.42, 0.08), rough=0.3, emit=(1.0, 0.45, 0.1), emit_strength=0.4)
    fin_m = k.mat("fish_fin", (1.0, 0.55, 0.2), rough=0.5, alpha=0.6, emit=(1.0, 0.5, 0.2), emit_strength=0.3)
    for i, (x, y, z, yaw, s) in enumerate(((0.42, -0.15, 1.66, 200, 0.55), (-0.85, 0.9, 1.75, 160, 0.9), (0.55, 1.2, 1.35, 20, 0.9))):
        k.tag(fish(k, f"gold_fish{i}", (x, y, z), yaw, s, body_m, fin_m), "fish")

    h = k.hero("krishna", (0.0, 0.0, 0.0), face=18, pose_name="poised_turn", tag_name="hero")
    a5.tint_hero(h, (1.0, 0.60, 0.42), fac=0.35, blend="COLOR")      # warm the lavender-grey skin toward peach (whole texture)
    hz = a2.head_pos(h).z
    gold_m = k.mat("portrait_gold", (0.95, 0.68, 0.22), rough=0.28, metal=0.95)
    gem_m = k.mat("portrait_gem", (0.80, 0.06, 0.10), rough=0.2)
    k.tag(a1.kiritamukuta_crown(k, (0.0, -0.01, hz + 0.22), gold_m, gem_m, scale=0.6, name="portrait_crown"), "crown")

    # soft golden window side-key (camera right), peach bounce fill, teal rim from behind
    key = k.light("AREA", (1.5, -1.1, 1.9), color=(1.0, 0.62, 0.36), energy=300, size=1.4, target=(0.0, 0.0, hz + 0.05))
    fill = k.light("AREA", (-1.3, -1.6, 1.3), color=(0.95, 0.62, 0.55), energy=35, size=2.0, target=(0.0, 0.0, hz))
    rim = k.light("AREA", (-0.6, 1.3, 2.3), color=(0.35, 0.85, 0.90), energy=120, size=1.0, target=(0.0, 0.0, hz + 0.05))
    bounce = k.light("POINT", (0.05, -0.25, hz + 0.32), color=(1.0, 0.75, 0.35), energy=4.0, size=0.05)
    for L in (key, fill, rim, bounce):
        L.visible_camera = False

    k.camera((-0.18, -2.25, hz + 0.06), (0.0, 0.0, hz + 0.1), lens=65, dof_target=(0.0, -0.05, hz + 0.05), fstop=2.4)
    k.post(kuwahara=4, bloom=0.25, bloom_threshold=0.92, vignette=0.3, saturation=1.1, contrast=8)
