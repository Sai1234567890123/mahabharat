"""REF-0150 dance-reference reel as a Mahabharata frame (9:16): over-the-shoulder medium close-up in a golden-lit
temple hall. A dark, out-of-focus devotee in the foreground faces Krishna, gold-crowned and garlanded with an emerald
flower mala, caught mid-step in an Odissi-style tribhanga with one hand raised in a mudra. Warm golden rim/key light from
behind and above, olive-sepia shadows, oil lamps on the floor, drifting gold dust motes and soft haze."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Krishna's temple dance, seen over a devotee's shoulder"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Gold-crowned deity (Krishna) mid-dance with a raised mudra", src="middle_beats / animation_style", tags=["krishna"], min=0.05),
    dict(item="Dark silhouetted foreground figure facing the deity", src="middle_beats / lighting", tags=["devotee"], min=0.05),
    dict(item="Emerald flower garland on the deity", src="middle_beats / palette", tags=["garland"], min=0.002),
    dict(item="Golden temple hall interior (pillars, shrine niche)", src="start_beats / atmosphere", tags=["temple"], min=0.12),
    dict(item="Drifting golden dust motes", src="vfx_elements", tags=["motes"], min=0.0008),
    dict(item="Intimate over-the-shoulder medium close-up, eye level, shallow depth of field", src="camera_angle / vfx_elements",
         cam=dict(lens_min=45, z_max=2.0, dof=True)),
    dict(item="Warm golden volumetric rim/key light, dark foreground silhouette, soft haze", src="lighting / vfx_elements", visual=True),
    dict(item="Warm temple gold, soft peach skin, deep olive-sepia shadows, emerald garland green; serene devotional mood", src="palette / atmosphere", visual=True),
]
VISUAL = {6: "partial: warm gold light from the glowing shrine niche behind rims Krishna and the out-of-focus devotee reads dark at frame left; the haze is weak (mist only) and the key is more frontal than a true volumetric rim", 7: "pass: temple gold, warm peach skin, olive-sepia dark foreground and the emerald mala read; serene, though the jali backdrop reads as a busy grid of lights"}


def register_dance(k):
    def tribhanga(h):
        from moves import arm
        h.move("torso", (0.05, 0, -0.05))
        h.turn("chest", "Y", -9, keep=True)
        h.move("foot_ik.L", (0.14, -0.16, 0)); h.move("foot_ik.R", (-0.05, 0.08, 0))
        arm(h, "R", (0.75, -0.25, 0.45), (0.25, -0.35, 0.9), (-0.15, -0.35, 0.92))   # raised hand, alapadma mudra
        arm(h, "L", (0.55, -0.45, -0.55), (-0.35, -0.9, 0.05), (-0.35, -0.7, 0.45))  # across the body
        h.fingers("R", 15, spread=14); h.fingers("L", 30)
        h.turn("head", "Z", 10, keep=True)

    k.POSES["tribhanga"] = tribhanga


def build(k):
    import math
    import bpy
    import _agent4 as S
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.03, 0.022, 0.01), horizon=(0.06, 0.045, 0.02), strength=0.3)
    sepia = k.mat_noise("sepia_wall", (0.05, 0.045, 0.02), (0.12, 0.09, 0.04), scale=5, rough=0.8)
    gold = k.mat("temple_gold", (0.85, 0.58, 0.2), 0.3, metal=1.0)
    stone = k.mat_noise("pillar_stone", (0.32, 0.22, 0.09), (0.5, 0.36, 0.15), scale=7, rough=0.55)
    floor = k.mat("floor_polish", (0.12, 0.08, 0.035), 0.25)
    k.tag(k.plane("floor", 20, 24, (0, 4, -0.01), floor), "temple")
    k.tag(k.box("back_wall", (12, 0.4, 9), (0, 9.5, 4.5), sepia), "temple")
    for sx in (-1, 1):
        k.tag(k.box(f"side_wall{sx}", (0.4, 16, 9), (sx * 5.5, 3.5, 4.5), sepia), "temple")
    k.tag(k.box("ceiling", (12, 16, 0.4), (0, 3.5, 7.2), sepia), "temple")
    # shrine niche behind the dancer: gold arch, glowing inner wall
    k.tag(k.box("niche_glow", (3.2, 0.1, 4.5), (0, 9.25, 2.6), k.emission("niche_m", (1.0, 0.62, 0.22), 2.5)), "temple")
    k.tag(k.box("niche_jali", (2.4, 0.06, 3.4), (0, 9.0, 1.9), S.jali_mat("niche_jali_m", (0.55, 0.36, 0.12), scale=5.0, hole=0.3)), "temple")
    k.tag(k.arch((-1.25, 8.95, 3.6), (1.25, 8.95, 3.6), 0.8, 0.22, m=gold, name="niche_arch"), "temple")
    for j, x in enumerate((-2.2, 2.2)):
        k.tag(k.box(f"wall_band{j}", (1.4, 0.1, 6.0), (x, 9.25, 3.0), k.mat_noise(f"band_m{j}", (0.06, 0.05, 0.02), (0.16, 0.11, 0.04), scale=14, rough=0.7, bump=0.8)), "temple")
    for sx in (-1, 1):
        k.tag(k.pillar((sx * 1.35, 8.9, 0), h=3.6, r=0.17, m=gold, name=f"niche_pil{sx}"), "temple")
        for i, y in enumerate((1.5, 5.0, 8.0)):
            k.tag(k.pillar((sx * 3.3, y, 0), h=7.0, r=0.38, m=stone, name=f"pil{sx}_{i}"), "temple")
    # Krishna dancing (rig is warm-skinned with a gold mukut: matches "peach skin")
    register_dance(k)
    h = k.hero("krishna", (0.25, 4.2, 0), face=-8, pose_name="tribhanga", tag_name="krishna")
    S.no_hero_subsurf()
    bpy.context.view_layer.update()
    n = S.head_point(h, 0.0)
    em = k.mat("emerald_leaf", (0.02, 0.32, 0.08), 0.5)
    fl = k.mat("mala_flower", (0.95, 0.75, 0.2), 0.5, emit=(1.0, 0.7, 0.2), emit_strength=0.3)
    beads = []
    N = 44
    for i in range(N + 1):
        t = i / N
        a = math.pi * t
        x = n.x - 0.19 * math.cos(a)
        z = n.z - 0.04 - 0.62 * math.sin(a)
        y = n.y - 0.12 - 0.06 * math.sin(a)
        beads.append(k.sphere(f"mala{i}", 0.026, (x, y, z), em if i % 4 else fl, seg=8))
    k.tag(k.join(beads, "garland"), "garland")
    # dark devotee in the foreground (primitives, out of focus): head and shoulders at frame left
    dark = k.mat("devotee_dark", (0.012, 0.009, 0.006), 0.8)
    dv = [k.sphere("dev_head", 0.12, (0.33, 1.3, 1.42), dark, scale=(0.9, 1.0, 1.15)),
          k.sphere("dev_bun", 0.07, (0.33, 1.4, 1.53), dark),
          k.sphere("dev_shoulders", 0.28, (0.36, 1.32, 1.12), dark, scale=(1.3, 0.6, 0.8)),
          k.cyl("dev_torso", 0.24, 1.3, (0.36, 1.32, 0.0), dark, r2=0.28)]
    k.tag(k.join(dv, "devotee"), "devotee")
    # oil lamps on the floor around the dancer
    brass = k.mat("brass", (0.7, 0.45, 0.15), 0.3, metal=1.0)
    flame = k.emission("lamp_flame", (1.0, 0.62, 0.2), 10)
    for i, (x, y) in enumerate(((-1.6, 3.3), (1.9, 3.5), (-1.2, 5.6), (1.6, 5.8))):
        k.tag(k.cyl(f"diya{i}", 0.1, 0.06, (x, y, 0), brass, r2=0.14), "temple")
        k.sphere(f"flame{i}", 0.03, (x, y, 0.12), flame, seg=8, scale=(1, 1, 2))
        k.light("POINT", (x, y, 0.3), color=(1.0, 0.6, 0.25), energy=25, size=0.1)
    # golden rim/key from above and behind, soft warm fill from the front
    k.light("SPOT", (2.6, 8.0, 6.4), color=(1.0, 0.66, 0.28), energy=9000, size=0.5, target=(0.2, 4.2, 1.4), spot=30, blend=0.6)
    k.light("SPOT", (-2.8, 7.5, 5.5), color=(1.0, 0.7, 0.35), energy=5000, size=0.5, target=(0.2, 4.2, 1.6), spot=30, blend=0.6)
    k.light("AREA", (0.6, 0.5, 3.0), color=(1.0, 0.75, 0.5), energy=180, size=2.0, target=(0.2, 4.2, 1.3))
    k.motes((0.2, 4.0, 2.0), (2.2, 2.5, 1.8), n=260, r=(0.004, 0.01), color=(1.0, 0.7, 0.3), strength=2, seed=150, name="motes")
    k.tag(bpy.data.objects["motes"], "motes")
    cam = k.camera((0.6, 0.0, 1.65), (0.2, 4.2, 1.35), lens=75, dof_target=(0.25, 4.2, 1.4), fstop=2.2)
    k.post(mist=(4.5, 9, (0.4, 0.25, 0.08), 0.18), bloom=0.7, bloom_threshold=0.9, vignette=0.4, saturation=1.05,
           contrast=8, tint=(1.0, 0.82, 0.55, 0.1))
