"""REF-0150 Temple dance close-up, over the shoulder (reel 9:16, stylised 3D lookdev, letterboxed): in a dim temple
mandapa, Krishna in his gold mukut and an emerald tulsi garland turns mid-dance toward a dark, defocused dancer's
shoulder in the left foreground (primitive figure; Arjuna as Brihannala would be the partner). Warm golden volumetric
rim/key from upper left, olive-sepia shadows, drifting gold motes, shallow depth of field. Original staging."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Krishna's Temple Dance, Over the Shoulder"
CHECKLIST = [
    dict(item="Krishna in gold crown, medium close-up", src="shot_scale / start_beats", tags=["krishna"], min=0.06),
    dict(item="Emerald garland on the dancer", src="palette", tags=["garland"], min=0.004),
    dict(item="Dark silhouetted foreground figure (over-the-shoulder)", src="lighting / camera_angle", tags=["fg_figure"],
         min=0.04, where="left"),
    dict(item="Drifting golden dust motes", src="vfx_elements", tags=["motes"], min=0.0005),
    dict(item="Temple pillars in warm haze behind", src="start_beats", tags=["temple"], min=0.05),
    dict(item="Shallow depth of field", src="vfx_elements", cam=dict(dof=True)),
    dict(item="Warm golden volumetric rim/key, dark silhouetted foreground", src="lighting", visual=True),
    dict(item="Palette temple gold, peach skin, olive-sepia shadows, emerald garland", src="palette", visual=True),
]
TARGET_CELL = (4, 6)
VISUAL = {
    6: "pass: dark sepia mandapa, warm gold key from upper left, defocused dark shoulder at left, gold motes, bloom; "
       "matches the cell's brightness layout (letterboxed band). The foreground figure was moved after preview 2 "
       "(was blocking the centre), checked with --check-only only",
    7: "partial: gold crown, olive-sepia shadows and emerald garland read; Krishna's costume carries more orange than "
       "the reel's white/peach dancer",
}


def build(k):
    import math
    import _s2
    from mathutils import Vector
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.03, 0.025, 0.015), horizon=(0.08, 0.06, 0.03), ground=(0.03, 0.025, 0.02), strength=0.5)
    k.ground(size=60, c1=(0.08, 0.06, 0.035), c2=(0.14, 0.1, 0.05), scale=0.5)
    stone = k.mat_noise("stone_m", (0.18, 0.13, 0.07), (0.3, 0.22, 0.11), scale=0.6)
    T = [k.pillar((x, y, 0), h=7, r=0.45, m=stone, name=f"pillar{i}")
         for i, (x, y) in enumerate([(-2.2, 4.0), (1.8, 4.5), (-3.5, 8), (3.2, 9)])]
    T.append(_s2.grad_card(k, "haze", (0, 14, 4), (60, 20), (0.35, 0.26, 0.1), (0.08, 0.06, 0.03), strength=1.0))
    _s2.tag_all(k, T, "temple")
    h = k.hero("krishna", (0.15, 0, 0), face=-25, pose_name="mudra", tag_name="krishna")
    # emerald tulsi garland: bead chain in a U over the chest
    gm = k.mat("garland_m", (0.04, 0.35, 0.1), 0.6)
    nk = _s2.bone(h, "neck")
    G = []
    for i in range(23):
        t = i / 22
        a = math.pi * t
        p = nk + Vector((math.cos(a) * 0.17, -0.13 - 0.05 * math.sin(a), -0.05 - 0.38 * math.sin(a)))
        G.append(k.sphere(f"garland{i}", 0.035, tuple(p), gm, seg=8))
    _s2.tag_all(k, [k.join(G, "garland")], "garland")
    # dark partner's shoulder in the left foreground (defocused)
    dark = k.mat("fg_m", (0.02, 0.018, 0.012), 0.8)
    fg = _s2.figure(k, (0.02, -2.15, -0.25), dark, face=160, h=1.8, pose="stand", name="fg_figure")
    k.tag(fg, "fg_figure")
    # warm golden key / rim from upper left, faint fill
    k.light("SPOT", (-2.5, 1.5, 4.0), color=(1.0, 0.72, 0.35), energy=2500, size=0.6, target=(0.15, 0, 1.4), spot=35)
    k.light("AREA", (1.5, 2.5, 2.5), color=(1.0, 0.65, 0.3), energy=150, size=2, target=(0.15, 0, 1.4))
    _s2.tag_all(k, k.light_rays((-3.5, 3, 6), (0.5, -1, 0), n=4, length=8, spread=8, width=(0.3, 0.8),
                                color=(1.0, 0.75, 0.35), strength=0.25, seed=2, name="rays"), "rays")
    mo = k.motes((0, -0.6, 1.5), (1.3, 1.0, 0.6), n=120, r=(0.004, 0.01), color=(1.0, 0.8, 0.4), strength=12, seed=5)
    k.tag(mo, "motes")
    camo = k.camera((0.35, -3.3, 1.55), (0.05, 0, 1.4), lens=50, dof_target=(0.15, 0, 1.5), fstop=2.0)
    blk = k.emission("bar_m", (0, 0, 0), 0.0)
    for nm, sy in (("bar_top", 0.088), ("bar_bot", -0.088)):    # letterbox: frame half-height 0.108 at 0.3 m
        b = k.plane(nm, 0.3, 0.08, (0, sy, -0.3), blk)
        b.parent = camo
        k.tag(b, "letterbox")
    k.post(bloom=0.6, bloom_threshold=0.8, vignette=0.3, contrast=6, tint=(1.0, 0.85, 0.55, 0.12))
