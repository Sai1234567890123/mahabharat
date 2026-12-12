"""REF-0267 impact-frame peak as a Mahabharata beat: the 2-frame inverted B&W/gold flash at the instant Arjuna's
Gandiva arrow pierces an enemy shield. Low dynamic angle; Arjuna (rigged hero) is a pure black ink silhouette at
full draw on a stark white field, a cyan flame aura licking up around him, the arrow streak to a round shield at
upper right that bursts into black and gold jagged starburst spikes and blood-maroon ink splatter, dark-teal jagged
ground-impact spikes along the bottom. Anime cel look (posterize + ink)."""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Gandiva Impact Frame: Inverted Flash"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Hero in stark black silhouette at the impact peak (Arjuna drawing Gandiva)", src="start_beats / mahabharata_application",
         tags=["arjuna"], min=0.03),
    dict(item="Shield pierced by the arrow at the clash point", src="end_beats / mahabharata_application", tags=["shield"],
         min=0.008),
    dict(item="Spiked jagged starburst radiating from the impact", src="middle_beats / vfx_elements", tags=["starburst"],
         min=0.06),
    dict(item="Blood-maroon / black ink-blot splatter", src="art_style / vfx_elements", tags=["ink_splatter"], min=0.01),
    dict(item="Flaming cyan aura around the hero", src="start_beats / vfx_elements", tags=["aura"], min=0.008),
    dict(item="Jagged ground-impact spikes", src="end_beats / vfx_elements", tags=["ground_spikes"], min=0.03, where="bottom"),
    dict(item="Dynamic low angle on the clash", src="camera_angle", cam=dict(pitch_min=3)),
    dict(item="Flat pure white / black / gold / cyan emissive flash-frame look; cyan, B&W, maroon, gold palette",
         src="lighting / palette", visual=True),
]
VISUAL = {
    7: "partial: flat black/white/gold/cyan flash frame with maroon splats and teal ground reads as an impact frame, but the white field renders light grey and the teal ground band is broad and flat; Arjuna's black silhouette is busy behind the cyan flame tongues",
}


def build(k):
    import bpy
    from mathutils import Vector
    import _agent1 as A1
    import _agent2 as A2
    import _agent4 as A4
    import _agent5 as A5
    rnd = random.Random(267)
    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(1, 1, 1), horizon=(1, 1, 1), ground=(1, 1, 1), strength=0.9)
    cam = Vector((0.3, -5.2, 0.45))
    # stark white flash field behind everything
    paper = k.emission("flash_white", (1.0, 1.0, 0.98), 1.6)
    k.plane("flash_field", 60, 40, (0, 8, 8), paper, rot=(90, 0, 0))
    k.plane("flash_floor", 60, 30, (0, 0, -0.01), paper)
    ink = k.emission("ink_black", (0.0, 0.0, 0.0), 1.0)
    # Arjuna: black ink silhouette at full draw, firing to screen right
    h = k.hero("arjuna", (-0.85, -0.9, 0), face=0, pose_name="bow_full_draw", tag_name="arjuna")
    A4.no_hero_subsurf()
    A2.reskin_hero(h, ink)
    grip, sp = A1.drawn_bow(k, h, tag_name="arjuna")
    gold = k.emission("gold_flash", (1.0, 0.78, 0.15), 2.2)
    for o in bpy.data.objects:
        if o.name.lower().startswith("bow") or "gandiva" in o.name.lower():
            if o.type == "MESH":
                o.data.materials.clear(); o.data.materials.append(gold)
    # arrow streak to the shield
    hit = Vector((2.0, 0.6, 2.4))
    a = A4.line_bar(k, sp, hit, 0.05, gold, "arrow_streak")
    k.tag(a, "arrow")
    # enemy shield (round, black with gold rim) being pierced
    sh = k.cyl("shield", 0.62, 0.08, (0, 0, 0), ink, seg=32)
    sh.rotation_euler = (cam - hit).to_track_quat("Z", "Y").to_euler()
    sh.location = hit + Vector((0.15, 0.1, 0))
    rim = k.torus("shield_rim", 0.62, 0.05, (0, 0, 0), gold, seg=48, minor=6)
    rim.rotation_euler = sh.rotation_euler; rim.location = sh.location
    k.tag(k.join([sh, rim], "shield"), "shield")
    # starburst: black outer spikes, gold inner spikes
    sb = [A5.starburst(k, "burst_black", hit + Vector((0, 0.4, 0)), cam, 26, 0.6, 5.5, 0.55, ink, seed=1, jitter=0.4),
          A5.starburst(k, "burst_gold", hit + Vector((0, 0.2, 0)), cam, 18, 0.4, 2.6, 0.35, gold, seed=2, jitter=0.3)]
    for o in sb:
        k.tag(o, "starburst")
    # maroon + black ink splatter
    maroon = k.emission("maroon_ink", (0.32, 0.01, 0.03), 1.0)
    sp1 = A2.ink_splats(hit + Vector((0.4, 1.0, 0.6)), (2.6, 0.1, 2.0), n=18, r=(0.08, 0.35), m=maroon, seed=3,
                        name="ink_maroon", face_to=cam)
    sp2 = A2.ink_splats(Vector((-0.5, 1.5, 3.2)), (3.0, 0.1, 1.2), n=14, r=(0.06, 0.28), m=ink, seed=4,
                        name="ink_black_splat", face_to=cam)
    for o in (sp1, sp2):
        k.tag(o, "ink_splatter")
    # flaming cyan aura: tongues of cyan ribbon rising around the silhouette
    cy = k.emission("aura_cyan", (0.0, 0.85, 1.0), 2.2)
    F = []
    base = Vector((-0.85, -0.2, 0))
    for i in range(16):
        x = rnd.choice((-1, 1)) * rnd.uniform(0.3, 0.8)
        z0 = rnd.uniform(0.0, 0.6)
        H = rnd.uniform(1.6, 2.6)
        pts = [base + Vector((x + 0.15 * math.sin(j * 1.4 + i), 0.05 * i % 0.3, z0 + H * j / 5)) for j in range(6)]
        F.append(k.ribbon(f"flame{i}", [tuple(p) for p in pts], [0.07, 0.09, 0.08, 0.06, 0.03, 0.004], cy, up=(0, 1, 0)))
    au = k.join(F, "aura"); au.visible_shadow = False
    k.tag(au, "aura")
    # jagged dark-teal ground impact spikes along the bottom
    teal = k.emission("teal_ink", (0.0, 0.3, 0.32), 1.0)
    S = []
    for i in range(22):
        x = -2.6 + i * 0.26 + rnd.uniform(-0.05, 0.05)
        hgt = rnd.uniform(0.25, 0.8) * (0.4 if abs(x + 0.9) < 0.5 else 1.0)
        S.append(k.cyl(f"spike{i}", rnd.uniform(0.1, 0.2), hgt, (x, -2.6 + rnd.uniform(-0.2, 0.2), -0.05), teal, seg=4,
                       r2=0.0, rot=(rnd.uniform(-15, 15), rnd.uniform(-20, 20), 0)))
    S.append(k.box("crack_band", (12, 2.4, 0.08), (0, -3.2, 0.0), teal))
    for i in range(9):
        a = math.radians(200 + i * 18)
        S.append(k.box(f"crack{i}", (2.4, 0.12, 0.05), (-1.0 + 1.2 * math.cos(a), 0.3 + 1.2 * math.sin(a) * 0.6, 0.0), teal,
                       rot=(0, 0, math.degrees(a))))
    k.tag(k.join(S, "ground_spikes"), "ground_spikes")
    k.camera(tuple(cam), (0.3, 0, 1.45), lens=24)
    k.post(posterize=6, ink=1.0, contrast=14, saturation=1.2, bloom=0.0)
