"""CON-0150 Divine weapon awakening / Gandiva or Sudarshana Chakra hilt-summon insert shot & golden energy-trail VFX.
3D CG Donghua look (Tales of Herding Gods): diagonal close-up of reaching hand toward a spinning jade-and-gold
magical weapon hilt, radial golden light flares, crackling arcs, embers, and cool slate-blue temple architecture."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Jade-and-Gold Divine Weapon Hilt Awakening Insert"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Reaching warrior forearm and open hand reaching for the hilt", src="original_shot_description / animation_requirements", tags=["hand"], min=0.04, where="left"),
    dict(item="Ornate spinning jade-emerald and burnished gold weapon hilt", src="original_shot_description / lighting_plan", tags=["weapon"], min=0.03),
    dict(item="Radial golden energy trails, crackling arcs, and flare bursts", src="story_purpose / vfx_elements", tags=["weapon_fx"], min=0.025),
    dict(item="Floating golden sparks and dust embers", src="style vfx_elements", tags=["embers"], min=0.002),
    dict(item="Cool slate-blue stone temple courtyard architecture in DOF background", src="style art_style / palette", tags=["temple"], min=0.14),
    dict(item="Dynamic diagonal close-up framing with shallow DOF", src="camera_plan / lighting_plan", cam=dict(lens_min=36, dof=True)),
    dict(item="Warm golden specular weapon flares cutting through cool slate-blue stone shadows", src="style lighting / palette", visual=True),
]
VISUAL = {
    6: "pass: burnished gold hilt, jade core and gold flare rings glow against a blurred cool slate-blue temple; the reaching hand is a crude primitive (no hand rig) and reads pale",
}


def build(k):
    import random
    import _agent2 as A

    k.render_setup(samples=20, style="3d", exposure=0.05)
    k.world_sky(zenith=(0.08, 0.14, 0.24), horizon=(0.24, 0.32, 0.44), ground=(0.06, 0.08, 0.12), strength=1.0,
                sun_dir=(0.2, 0.9, 0.35), sun_color=(1.0, 0.82, 0.45), sun_glow=1.0, glow_size=0.02)
    k.sun(azimuth=145, elevation=32, color=(1.0, 0.86, 0.52), strength=2.2, angle=3.0)

    k.ground(size=120, c1=(0.08, 0.1, 0.15), c2=(0.14, 0.18, 0.24), scale=0.6, rough=0.6, bump=0.3)

    # Cool slate-blue temple courtyard background (soft DOF)
    slate = k.mat_noise("temple_slate", (0.12, 0.16, 0.24), (0.2, 0.26, 0.36), scale=0.8, rough=0.75, bump=0.4)
    TM = [
        k.pillar((-1.8, 4.2, 0.0), h=5.5, r=0.45, m=slate, bands=5, name="tc1"),
        k.pillar((1.8, 4.2, 0.0), h=5.5, r=0.45, m=slate, bands=5, name="tc2"),
        k.arch((-1.8, 4.2, 5.6), (1.8, 4.2, 5.6), rise=1.6, thick=0.55, m=slate, name="tarch", pointed=0.7),
        k.box("twall", (12.0, 0.5, 7.0), (0.0, 6.2, 3.5), slate),
    ]
    for o in TM:
        k.tag(o, "temple")

    # Reaching forearm & open fingers from lower-left toward weapon hilt
    skin = k.mat("hand_skin", (0.58, 0.38, 0.26), rough=0.42, spec=0.45)
    bronze = k.mat("bracer_b", (0.24, 0.18, 0.12), rough=0.35, metal=0.85)
    HN = [
        k.cyl("reach_arm", 0.072, 0.65, (-0.75, -0.35, 0.88), skin, seg=18, r2=0.052, rot=(0, 68, 12)),
        k.cyl("reach_bracer", 0.064, 0.16, (-0.42, -0.26, 1.02), bronze, seg=20, r2=0.056, rot=(0, 68, 12)),
        k.box("reach_palm", (0.13, 0.09, 0.04), (-0.16, -0.18, 1.12), skin, rot=(15, -22, 12)),
        k.cyl("reach_thumb", 0.015, 0.075, (-0.15, -0.23, 1.14), skin, seg=10, r2=0.011, rot=(-25, 45, 0)),
    ]
    for fi, (fy, pitch) in enumerate([(-0.04, 52), (-0.015, 46), (0.012, 48), (0.038, 54)]):
        HN.append(k.cyl(f"rf_{fi}", 0.012, 0.09, (-0.11, -0.18 + fy, 1.14), skin, seg=10, r2=0.008, rot=(0, pitch, 12)))
    hj = k.join(HN, "reaching_hand")
    k.tag(hj, "hand")

    # Ornate spinning jade-and-gold magical weapon hilt / chakra-pommel at center
    gold = k.mat("relic_gold", (0.98, 0.72, 0.18), rough=0.18, metal=0.95)
    jade = k.mat("jade_inlay", (0.08, 0.72, 0.42), rough=0.22, emit=(0.08, 0.85, 0.48), emit_strength=0.6)
    WP = [
        k.cyl("hilt_grip", 0.034, 0.36, (0.18, 0.0, 1.12), gold, seg=20, r2=0.032, rot=(15, -28, 0)),
        k.torus("guard_ring", 0.14, 0.022, (0.12, -0.02, 1.28), gold, rot=(72, 12, -25), seg=36, minor=8),
        k.sphere("jade_core", 0.068, (0.12, -0.02, 1.28), jade, seg=18),
        k.torus("pommel_ring", 0.065, 0.015, (0.26, 0.02, 1.02), gold, rot=(72, 12, -25), seg=28, minor=6),
        k.box("blade_base", (0.09, 0.018, 0.55), (0.02, -0.05, 1.56), gold, rot=(15, -28, 0)),
        k.box("blade_jade", (0.042, 0.022, 0.42), (0.03, -0.05, 1.54), jade, rot=(15, -28, 0)),
    ]
    wj = k.join(WP, "jade_gold_hilt")
    k.tag(wj, "weapon")

    # Radial golden energy trails, crackling arcs & embers
    cam = (-0.28, -1.52, 1.18)
    gold_em = k.emission("trail_gold", (1.0, 0.76, 0.2), 3.0)
    FX = [
        k.smear((0.12, -0.02, 1.28), 0.34, 20, 290, width=0.05, color=(1.0, 0.82, 0.28), strength=3, plane_rot=(72, 15, 0), name="spin_trail"),
        k.smear((0.12, -0.02, 1.28), 0.45, 140, 360, width=0.03, color=(0.25, 0.96, 0.62), strength=2.5, plane_rot=(65, -20, 10), name="jade_arc"),
    ]
    # thin flare rings facing the camera (a face-on k.halo renders as a solid white disc)
    from mathutils import Vector
    q = (Vector(cam) - Vector((0.12, -0.02, 1.28))).to_track_quat("Z", "Y").to_euler()
    for ri, rr in enumerate((0.3, 0.46)):
        ring = k.torus(f"flare_ring{ri}", rr, 0.006, (0.12, -0.02, 1.28), gold_em, seg=64, minor=6)
        ring.rotation_euler = q
        FX.append(ring)
    rnd = random.Random(150)
    for i in range(6):
        a = i * math.pi / 3
        FX.append(k.ribbon(f"arc_{i}", [(0.12, -0.02, 1.28), (0.12 + math.cos(a) * 0.25, -0.05, 1.28 + math.sin(a) * 0.25),
                                        (0.12 + math.cos(a + 0.3) * 0.48, -0.02, 1.28 + math.sin(a + 0.3) * 0.48)],
                           [0.015, 0.022, 0.0], gold_em, up=(0, 1, 0)))
    for o in FX:
        o.visible_shadow = False
        k.tag(o, "weapon_fx")

    emb = A.embers((0.1, -0.05, 1.25), (0.65, 0.35, 0.55), n=95, color=(1.0, 0.78, 0.25), strength=6, seed=150, streak=0.07)
    k.tag(emb, "embers")

    # cool slate fill on the backlit temple wall so the courtyard reads behind the DOF
    fill = k.light("AREA", (0.0, 1.0, 4.5), color=(0.55, 0.68, 1.0), energy=600, size=6.0, target=(0.0, 5.0, 2.5))
    fill.visible_camera = False
    k.light("POINT", (0.12, -0.18, 1.28), color=(1.0, 0.76, 0.24), energy=6, size=0.18)
    k.light("POINT", (-0.15, -0.35, 1.15), color=(0.2, 0.95, 0.55), energy=2, size=0.15)

    k.camera(cam, (0.04, 0.0, 1.24), lens=45, roll=14, dof_target=(0.12, -0.02, 1.28), fstop=2.2)
    k.post(mist=(6, 40, (0.16, 0.22, 0.32), 0.32), bloom=0.8, contrast=10, saturation=1.15, vignette=0.24)
