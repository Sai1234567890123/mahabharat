"""CON-0205 Mixed-media dark fantasy: painterly swooping dragon over smoky peaks and braced warrior under crimson sky."""
import math
import pathlib
import random
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Painterly Swooping Dragon & Blood-Crimson Sky"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Swooping winged dragon plunging from upper-left sky", src="description / style", tags=["dragon"], min=0.05, where="upper_half"),
    dict(item="Warrior braced on foreground crag facing the swooping dragon", src="style (shot_scale)", tags=["warrior"], min=0.03),
    dict(item="Jagged charcoal mountain peaks across blood-crimson horizon", src="style (palette/atmosphere)", tags=["peaks"], min=0.14),
    dict(item="Drifting battle smoke and winged swarm silhouettes", src="style (vfx_elements)", tags=["smoke"], min=0.02),
    dict(item="Dynamic low-angle upward fantasy swoop framing", src="camera", cam=dict(lens_max=34, z_max=1.2, pitch_min=8)),
    dict(item="Moody chiaroscuro with pale teal sky break and blood-crimson battle rim light", src="lighting", visual=True),
    dict(item="Tactile mixed-media dark-fantasy painterly look", src="style / palette", visual=True),
]
VISUAL = {
    5: "partial: deep chiaroscuro with a blood-crimson sky and black silhouettes, but there is no pale teal sky break and the dragon reads as a flat black cut-out shape",
    6: "partial: flat dark silhouettes over a smooth crimson gradient read as dark-fantasy graphic, but no painterly or mixed-media texture shows",
}


def _swoop_dragon(k, loc, body_m, wing_m):
    parts = [
        k.sphere("dr_body", 0.55, (0, 0, 0), body_m, seg=14, scale=(0.8, 1.9, 0.7)),
        k.cyl("dr_neck", 0.25, 1.35, (0, -0.85, 0.1), body_m, seg=12, r2=0.18, rot=(-72, 0, 0)),
        k.sphere("dr_head", 0.28, (0, -2.15, -0.32), body_m, seg=14, scale=(0.75, 1.4, 0.7)),
        k.cyl("dr_tail", 0.22, 2.2, (0, 0.95, 0.15), body_m, seg=10, r2=0.04, rot=(78, 0, 0)),
    ]
    for side in (-1, 1):
        pts = [(side * 0.35, -0.2, 0.15), (side * 1.85, 0.1, 0.95), (side * 3.4, 0.55, 0.55), (side * 4.4, 1.1, -0.2)]
        parts.append(k.ribbon(f"dr_wing_{side}", pts, [0.8, 1.35, 0.95, 0.22], wing_m, up=(0, -1, 0)))
    d = k.join(parts, "dragon")
    d.location = loc
    d.rotation_euler = (math.radians(24), math.radians(18), math.radians(-32))
    return d


def build(k):
    import bpy
    import _agent3
    rnd = random.Random(205)
    k.render_setup(samples=20, style="painterly", exposure=-0.12)
    k.world_sky(zenith=(0.24, 0.03, 0.04), horizon=(0.56, 0.16, 0.12), ground=(0.03, 0.035, 0.045),
                strength=0.85, sun_dir=(-0.3, 0.95, 0.15), sun_color=(0.95, 0.35, 0.18), sun_glow=1.4, glow_size=0.25)

    # Dark rocky crag ground & jagged smoky peaks
    k.ground(size=220, c1=(0.04, 0.035, 0.04), c2=(0.10, 0.07, 0.06), scale=1.5, rough=0.92, bump=0.5)
    pk_m = k.mat_noise("smoky_peaks", (0.04, 0.04, 0.05), (0.12, 0.08, 0.08), scale=0.4, rough=0.9, bump=0.5)
    k.tag(k.mountains((0, 42, 0), 120, 20, depth=20, m=pk_m, seed=6, peaks=9), "peaks")

    # Swooping dark-fantasy dragon plunging from upper-left
    dr_body = k.mat_noise("dragon_paint", (0.04, 0.03, 0.035), (0.14, 0.04, 0.04), scale=4.0, rough=0.65, bump=0.4)
    dr_wing = k.mat("dragon_wing", (0.12, 0.025, 0.03), rough=0.72)
    k.tag(_swoop_dragon(k, (-0.85, 3.0, 4.1), dr_body, dr_wing), "dragon")

    # Braced warrior on foreground crag facing the swooping dragon
    kar = k.hero("karna", (1.25, 0.0, 0.0), face=35, pose_name="sword_draw", tag_name="warrior")
    kar.turn("head", "X", -18)
    kar.key_all(bpy.context.scene.frame_current)
    bpy.context.view_layer.update()
    _agent3.no_hero_subsurf()

    # Drifting battle smoke & distant winged swarm silhouettes
    sm_m = k.mat("battle_smoke", (0.14, 0.09, 0.09), rough=0.95)
    for i in range(10):
        k.tag(k.sphere(f"smoke_{i}", rnd.uniform(0.7, 1.5), (rnd.uniform(-6, 6), rnd.uniform(8, 18), rnd.uniform(0.4, 2.2)),
                       sm_m, seg=10, scale=(1.5, 0.8, 0.7)), "smoke")
    sw_m = k.silhouette_mat("swarm", (0.025, 0.015, 0.02))
    for i in range(12):
        sx, sy, sz = rnd.uniform(-5.5, 5.5), rnd.uniform(10, 20), rnd.uniform(3.8, 7.5)
        k.tag(k.ribbon(f"swarm_{i}", [(sx - 0.25, sy, sz + 0.08), (sx, sy, sz), (sx + 0.25, sy, sz + 0.08)],
                       [0.02, 0.07, 0.02], sw_m, up=(0, -1, 0)), "smoke")

    # Blood-crimson battle rim light vs pale slate-teal sky fill
    k.sun(azimuth=155, elevation=15, color=(1.0, 0.24, 0.14), strength=4.5, angle=4.0)
    k.light("AREA", (3.5, -2.5, 3.8), color=(0.35, 0.62, 0.68), energy=420, size=3.5, target=(0.0, 1.5, 2.2))

    k.camera((0.3, -4.8, 0.85), (0.0, 2.0, 2.5), lens=26)
    k.post(mist=(12, 65, (0.42, 0.12, 0.10), 0.45), bloom=0.5, bloom_threshold=0.85, kuwahara=4, ink=0.65, contrast=10, vignette=0.32)
