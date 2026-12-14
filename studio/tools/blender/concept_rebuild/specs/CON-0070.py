"""CON-0070 Card-Based Astra & Ember Layering: angled 2D emissive alpha cards (lightning, sparks, snow) at several
depths around a crouched hero casting an Astra in a snow-dusted night lane. Stylized 3D lookdev."""
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Card-Based Astra & Ember Layering"
CHECKLIST = [
    dict(item="Hero crouched centre frame, casting the Astra", src="description / shot_scale", tags=["hero"], min=0.04, where="center"),
    dict(item="Jagged neon-green lightning cards at foreground, mid and back depths", src="description / vfx", tags=["fxcards"], min=0.012),
    dict(item="Drifting spark and snow video cards", src="animation / vfx", tags=["sparks"], min=0.003),
    dict(item="Snow-dusted night lane: slate paving and charcoal walls", src="atmosphere / palette", tags=["lane"], min=0.2),
    dict(item="Low-angle hero camera, medium full shot", src="camera_angle", cam=dict(lens_min=24, lens_max=42, z_max=1.0)),
    dict(item="Dark cool night lit almost entirely by the green cards, heavy green bloom", src="lighting", visual=True),
    dict(item="Charcoal, slate grey, snow white and radioactive green palette", src="palette", visual=True),
]
TARGET_CELL = None
VISUAL = {
    5: "pass: black night lane between charcoal stone walls, lit almost only by the three green lightning cards and the discharge at Arjuna's raised hand; green wrap and bloom on him, a faint cool moon keeps the walls readable",
    6: "partial: charcoal, slate and neon green read, fine white snow drifts through every depth and the paving is snow-covered; under the bolt light the near snow turns pale mint rather than pure white, and the far torana gate is lost in the dark",
}


def build(k):
    import bpy
    import _agent1 as a1
    import _agent2  # noqa: F401  (registers crouch_cast)
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.008, 0.01, 0.02), horizon=(0.02, 0.025, 0.04), ground=(0.01, 0.01, 0.012), strength=0.35)

    g, walls = a1.snow_lane(k, y0=-4.0, y1=22.0, half_w=2.8, seed=70)
    g.data.materials[0] = a1.snow_ground_mat("lane_snow2", slate=(0.06, 0.065, 0.075), snow=(0.8, 0.83, 0.88), cover=0.4, scale=1.5)
    k.tag(g, "lane")
    # far gateway: carved stone torana pillars and arch closing the lane (old hill-fort town)
    gate_m = k.mat_noise("gate_stone", (0.05, 0.05, 0.055), (0.12, 0.12, 0.13), scale=4, rough=0.9, bump=0.5)
    for x in (-2.1, 2.1):
        walls.append(k.pillar((x, 19.5, 0), 4.6, 0.32, gate_m, name=f"gate_p{x:+.0f}"))
    walls.append(k.arch((-2.1, 19.5, 4.6), (2.1, 19.5, 4.6), 1.3, 0.45, gate_m, name="torana", pointed=0.4))
    for o in walls:
        k.tag(o, "lane")

    h = k.hero("arjuna", (0.0, 2.6, 0.0), face=-10, pose_name="crouch_cast", tag_name="hero")
    h.key_all(bpy.context.scene.frame_current)
    bpy.context.view_layer.update()
    hand = a1.bone_pt(h, ["DEF-hand.R", "ORG-hand.R", "hand_fk.R"], end="tail")

    green = k.emission("astra_green", (0.22, 1.0, 0.32), 5.0)
    core = k.emission("astra_core", (0.75, 1.0, 0.8), 5.5)
    rnd = random.Random(70)
    bolts = [
        a1.lightning_bolt(k, hand, (1.6, 7.0, 9.5), core, segments=14, jitter=0.55, width=0.09, seed=1, forks=4, name="bolt_cast"),
        a1.lightning_bolt(k, (-2.2, 2.2, 3.8), (-1.7, 2.4, 0.0), green, segments=10, jitter=0.4, width=0.03, seed=2, forks=3, name="bolt_fg"),
        a1.lightning_bolt(k, (2.0, 6.0, 6.0), (1.4, 6.4, 0.0), green, segments=12, jitter=0.5, width=0.08, seed=3, forks=3, name="bolt_mg"),
        a1.lightning_bolt(k, (-0.8, 15.0, 8.5), (0.4, 15.0, 0.0), green, segments=14, jitter=0.6, width=0.12, seed=4, forks=4, name="bolt_bg"),
    ]
    for o in bolts:
        k.tag(o, "fxcards")
    sp = a1.embers(k, tuple(hand), (0.3, 0.3, 0.35), n=28, color=(0.35, 1.0, 0.4), strength=4.0, seed=70, name="astra_sparks",
                   length=(0.02, 0.06))
    for o in (sp if isinstance(sp, (list, tuple)) else [sp]):
        k.tag(o, "sparks")
    k.tag(a1.snow_flakes(k, (0, 9.0, 3.0), (3.0, 6.5, 3.0), n=1400, seed=70, size=(0.006, 0.013), streak=0.025, strength=0.55), "sparks")
    k.tag(a1.snow_flakes(k, (0, 0.0, 1.0), (1.2, 0.8, 0.8), n=60, seed=71, size=(0.004, 0.008), streak=0.015, strength=0.5, name="snow_fg"), "sparks")

    for loc, e in ((tuple(hand), 160), ((-1.8, 2.0, 1.2), 50), ((1.6, 6.2, 1.5), 120), ((0.0, 14.5, 3.0), 300), ((0.5, 1.2, 0.5), 30)):
        L = k.light("POINT", loc, color=(0.25, 1.0, 0.35), energy=e, size=0.3)
        L.visible_camera = False

    k.sun(170, 30, color=(0.55, 0.65, 0.9), strength=0.35)   # faint cool moon: slate walls and snow read, green still dominates
    k.camera((0.25, -2.0, 0.45), (0.0, 2.6, 1.3), lens=30)
    k.post(bloom=0.7, bloom_threshold=1.0, vignette=0.4, contrast=12, grain=0.02)
