"""CON-0327 Astra-physics lore explainer card (Agneyastra): flat black silhouette of Arjuna, arms spread, a glowing
cyan energy line drawn between his hands, against a saturated crimson radial backdrop with fire arcs licking the top."""
import math
TITLE = "Astra explainer: black silhouette channels a cyan energy line on crimson"
CHECKLIST = [
    dict(item="Pure black character silhouette centre stage, arms spread", src="lighting / style", tags=["silhouette"], min=0.01, where="center"),
    dict(item="Glowing electric-cyan energy line between his hands", src="vfx", tags=["beam"], min=0.004),
    dict(item="Saturated crimson radial backdrop glow", src="lighting / palette", tags=["backdrop"], min=0.3),
    dict(item="Flame arcs (fiery orange-yellow) along the top", src="vfx", tags=["flames"], min=0.02),
    dict(item="Black jagged ground silhouette band", src="style", tags=["ground"], min=0.15),
    dict(item="Flat straight-on 2D theatre staging", src="camera", cam=dict(lens_min=40, pitch_min=-6, pitch_max=6)),
    dict(item="Stark backlight: black silhouette vs red radial glow, crisp 2D elemental overlays, colour-coded flat look", src="lighting / style", visual=True),
]
TARGET_CELL = (2, 7)
VISUAL = {6: "pass: black silhouette with arms spread and a thin cyan line through his hands on a saturated crimson field, black jagged ground band, flat posterized flame tongues at the top; flames read as soft blobs rather than crisp 2D arcs, no captions (text not built); target cell is ~60% black letterbox so vs_target_cell stays ~40"}


def build(k):
    import sys, pathlib, random
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    from mathutils import Vector
    import _agent5 as A
    rnd = random.Random(327)

    def arms_wide(h):
        from moves import arm
        arm(h, "L", (1, 0, 0.08), (1, 0, 0.12), (1, 0, 0.12))
        arm(h, "R", (1, 0, 0.08), (1, 0, 0.12), (1, 0, 0.12))
        h.fingers("L", 20); h.fingers("R", 20)
    k.POSES["arms_wide"] = arms_wide
    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.0, 0.0, 0.0), horizon=(0.0, 0.0, 0.0), strength=0.0)
    cam = Vector((0, -8.5, 1.0))
    # crimson radial backdrop: dark red flat plane + big radial glow disc behind the figure
    bg = A.facing_plane(k, "red_bg", 60, 30, (0, 12, 6), cam, A.paper_mat("red_flat", (0.5, 0.012, 0.006), 1.0, grain=0.05))
    k.tag(bg, "backdrop")
    glow = k.disc("red_glow", 9, (0, 11.8, 2.0), k.glow_falloff("red_glow_m", (0.9, 0.05, 0.015), 0.5, 1.6), rot=(90, 0, 0))
    k.tag(glow, "backdrop")
    # black jagged ground band (rock silhouettes)
    blk = k.emission("black", (0, 0, 0), 0.0)
    k.tag(k.plane("ground", 80, 40, (0, 8, 0), blk), "ground")
    R = []
    for i in range(40):
        x = rnd.uniform(-22, 22)
        R.append(k.cyl(f"rock{i}", rnd.uniform(0.3, 1.0), rnd.uniform(0.2, 0.9), (x, rnd.uniform(3, 9), 0), blk, seg=4, r2=0.02,
                       rot=(rnd.uniform(-15, 15), rnd.uniform(-15, 15), rnd.uniform(0, 90))))
    k.tag(k.join(R, "rocks"), "ground")
    # the silhouette
    h = k.hero("arjuna", (0, 0, 0), face=0, pose_name="arms_wide", scale=1.0, silhouette=k.silhouette_mat("sil", (0.005, 0.003, 0.003)))
    A.slim(h, 0)
    k.tag(h.rig, "silhouette")
    hl = A.bone_world(h, "hand_fk.L", tail=True); hr = A.bone_world(h, "hand_fk.R", tail=True)
    cyan = k.emission("cyan_beam", (0.1, 0.55, 1.0), 8)
    beam = k.cyl("beam", 0.014, 30, (-15, hl.y - 0.05, (hl.z + hr.z) / 2), cyan, seg=8, rot=(0, 90, 0))
    beam.visible_shadow = False
    core = k.sphere("beam_core", 0.1, (0, hl.y - 0.1, (hl.z + hr.z) / 2 + 0.05), k.glow_falloff("core_m", (0.3, 0.7, 1.0), 5, 1.5))
    for hand in (hl, hr):
        k.tag(k.sphere(f"hand_glow{hand.x:.1f}", 0.08, tuple(hand), k.glow_falloff(f"hg{hand.x:.1f}", (0.3, 0.7, 1.0), 4, 1.5)), "beam")
    k.tag(beam, "beam"); k.tag(core, "beam")
    # flame arcs along the top edge: flat orange/yellow tongue shapes
    fo = k.emission("flame_o", (1.0, 0.22, 0.0), 1.6); fy = k.emission("flame_y", (1.0, 0.6, 0.08), 2.2)
    F = []
    for i in range(26):
        x = rnd.uniform(-9, 9)
        if abs(x) < 2.5:
            x += 4 * (1 if x >= 0 else -1)
        z = rnd.uniform(3.6, 4.6)
        F.append(k.sphere(f"fl{i}", rnd.uniform(0.25, 0.6), (x * 0.7, 8, z), fy if rnd.random() < 0.4 else fo, seg=8,
                          scale=(0.6, 0.3, rnd.uniform(1.4, 2.6))))
    fl = k.join(F, "flames"); fl.visible_shadow = False
    k.tag(fl, "flames")
    k.camera(tuple(cam), (0, 0, 1.35), lens=45)
    k.post(bloom=0.4, bloom_threshold=1.2, posterize=10, ink=0.6, contrast=10, saturation=1.2)
