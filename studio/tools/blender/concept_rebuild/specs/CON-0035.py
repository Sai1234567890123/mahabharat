"""CON-0035 Symmetrical Multi-Arm Vishwaroopa Unfold: locked symmetrical medium-wide of a single silhouette smoothly
unfolding six luminous arms against stark vertical pillars of light. 3D Lookdev."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Symmetrical Multi-Arm Vishwaroopa Unfold"
CHECKLIST = [
    dict(item="Central symmetrical silhouette with six unfolded arms", src="description / assets", tags=["deity"], min=0.055, where="center"),
    dict(item="Stark vertical pillars of light behind the deity", src="description / assets", tags=["lightbars"], min=0.09),
    dict(item="Dark reflective floor grounding the silhouette", src="set", tags=["floor"], min=0.03, where="bottom"),
    dict(item="Locked symmetrical medium-wide camera", src="camera", cam=dict(lens_min=28, lens_max=45)),
    dict(item="Crisp monochrome backlight with subtle atmospheric fog", src="lighting / palette", visual=True),
    dict(item="Ascetic stillness unfolding into intimidating divine symmetry", src="story / vfx", visual=True),
]
TARGET_CELL = (13, 5)
VISUAL = {
    4: "pending: ready for L4 render",
    5: "pending: ready for L4 render",
}


def build_extra_arms(k, center, arm_m, glow_m):
    """Add 4 symmetrical sculpted luminous arms (upper & lower pairs) around the central 2-arm hero for 6 arms total."""
    cx, cy, cz = center
    parts = []
    # 2 extra pairs fanning symmetrically out from shoulders: (z_sh, upper_dir, fore_dir, tag_id)
    configs = [
        (1.48, (0.72, -0.08, 0.68), (0.35, -0.12, 0.92), "hi"),
        (1.36, (0.94, -0.10, -0.15), (0.85, -0.25, 0.35), "mid"),
    ]
    for z_sh, udir, fdir, label in configs:
        for sx in (-1, 1):
            from mathutils import Vector
            sh = Vector((cx + sx * 0.22, cy + 0.04, z_sh))
            u = Vector((sx * udir[0], udir[1], udir[2])).normalized()
            f = Vector((sx * fdir[0], fdir[1], fdir[2])).normalized()
            el = sh + u * 0.34
            wr = el + f * 0.32
            uarm = k.cyl(f"xarm_u_{label}_{sx}", 0.052, 0.34, (0, 0, 0), arm_m, seg=10, r2=0.042)
            uarm.location = sh; uarm.rotation_euler = u.to_track_quat("Z", "Y").to_euler()
            farm = k.cyl(f"xarm_f_{label}_{sx}", 0.042, 0.32, (0, 0, 0), arm_m, seg=10, r2=0.030)
            farm.location = el; farm.rotation_euler = f.to_track_quat("Z", "Y").to_euler()
            hand = k.sphere(f"xarm_h_{label}_{sx}", 0.05, tuple(wr + f * 0.05), glow_m, seg=10, scale=(0.7, 0.4, 1.3))
            bangle = k.torus(f"xarm_b_{label}_{sx}", 0.04, 0.008, tuple(wr), glow_m, rot=(90, 0, 0), seg=20, minor=6)
            parts.extend([uarm, farm, hand, bangle])
    return k.join(parts, "vishwaroopa_extra_arms")


def build(k):
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.015, 0.018, 0.022), horizon=(0.05, 0.06, 0.07), ground=(0.01, 0.01, 0.015), strength=0.6)

    floor_m = k.mat("mono_floor", (0.015, 0.018, 0.022), rough=0.14, metal=0.1, spec=0.85)
    k.tag(k.plane("temple_floor", 120, 120, (0, 20, 0), floor_m), "floor")

    # Central silhouette deity with 6 unfolded luminous-edged arms
    deity_m = k.mat("deity_charcoal", (0.025, 0.028, 0.032), rough=0.35, metal=0.6, spec=0.8)
    luminous_hand = k.mat("deity_luminous", (0.78, 0.88, 0.95), rough=0.25, emit=(0.82, 0.92, 1.0), emit_strength=3.5)
    k.hero("krishna", (0.0, 2.0, 0.0), face=0, pose_name="arms_raised", tag_name="deity", silhouette=deity_m)
    extra = build_extra_arms(k, (0.0, 2.0, 0.0), deity_m, luminous_hand)
    k.tag(extra, "deity")

    # Stark vertical pillars of light symmetrically behind the deity
    bar_m = k.emission("light_pillar_m", (0.88, 0.94, 1.0), 11.0)
    bars = []
    for i, (bx, by, bw) in enumerate((
        (-5.2, 11.5, 0.55), (-3.4, 10.5, 0.42), (-1.8, 9.8, 0.32), (0.0, 12.5, 0.65),
        (1.8, 9.8, 0.32), (3.4, 10.5, 0.42), (5.2, 11.5, 0.55),
        (-7.2, 13.0, 0.70), (7.2, 13.0, 0.70),
    )):
        b = k.box(f"lightbar{i}", (bw, 0.15, 16.0), (bx, by, 7.5), bar_m)
        b.visible_shadow = False
        bars.append(b)
    k.tag(k.join(bars, "vertical_light_bars"), "lightbars")

    # Crisp monochrome backlight & bilateral rim lights
    k.light("AREA", (0.0, 6.0, 2.6), color=(0.92, 0.96, 1.0), energy=1400, size=2.2, target=(0.0, 2.0, 1.35))
    k.light("AREA", (-2.2, 4.0, 2.0), color=(0.85, 0.92, 1.0), energy=450, size=1.0, target=(0.0, 2.0, 1.4))
    k.light("AREA", (2.2, 4.0, 2.0), color=(0.85, 0.92, 1.0), energy=450, size=1.0, target=(0.0, 2.0, 1.4))

    k.camera((0.0, -4.4, 1.25), (0.0, 2.0, 1.38), lens=35)
    k.post(mist=(6, 36, (0.08, 0.09, 0.11), 0.45), bloom=0.75, bloom_threshold=0.85, vignette=0.45, contrast=16, saturation=0.05)
