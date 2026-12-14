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
    5: "pass: black night lane between charcoal walls, lit almost only by the green lightning cards; the crouched Arjuna catches green wrap from his raised hand and a ground-bounce fill, bloom on the bolts",
    6: "partial: charcoal, slate and neon green read with white snow cards drifting through the depth; the snow-dusted paving turns green under the bolt light (little snow-white on the ground) and the near-left foreground bolt is thick",
}


def build(k):
    import bpy
    import _agent1 as a1
    from moves import arm
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.008, 0.01, 0.02), horizon=(0.02, 0.025, 0.04), ground=(0.01, 0.01, 0.012), strength=0.35)

    g, walls = a1.snow_lane(k, y0=-4.0, y1=22.0, half_w=2.8, seed=70)
    k.tag(g, "lane")
    for o in walls:
        k.tag(o, "lane")

    h = k.hero("arjuna", (0.0, 2.6, 0.0), face=-10, pose_name="sword_draw", tag_name="hero")
    arm(h, "R", (0.35, -0.45, 0.8), (0.25, -0.35, 0.9), (0.15, -0.3, 0.95))
    h.fingers("R", 10, spread=12)
    h.key_all(bpy.context.scene.frame_current)
    bpy.context.view_layer.update()
    hand = a1.bone_pt(h, ["DEF-hand.R", "ORG-hand.R", "hand_fk.R"], end="tail")

    green = k.emission("astra_green", (0.22, 1.0, 0.32), 5.0)
    core = k.emission("astra_core", (0.75, 1.0, 0.8), 5.5)
    rnd = random.Random(70)
    bolts = [
        a1.lightning_bolt(k, hand, (1.6, 7.0, 9.5), core, segments=14, jitter=0.55, width=0.09, seed=1, forks=4, name="bolt_cast"),
        a1.lightning_bolt(k, (-1.7, 0.8, 3.6), (-1.1, 1.0, 0.0), green, segments=10, jitter=0.4, width=0.04, seed=2, forks=3, name="bolt_fg"),
        a1.lightning_bolt(k, (2.0, 6.0, 6.0), (1.4, 6.4, 0.0), green, segments=12, jitter=0.5, width=0.08, seed=3, forks=3, name="bolt_mg"),
        a1.lightning_bolt(k, (-0.8, 15.0, 8.5), (0.4, 15.0, 0.0), green, segments=14, jitter=0.6, width=0.12, seed=4, forks=4, name="bolt_bg"),
    ]
    for o in bolts:
        k.tag(o, "fxcards")
    sp = a1.embers(k, tuple(hand), (0.5, 0.5, 0.5), n=40, color=(0.35, 1.0, 0.4), strength=4.0, seed=70, name="astra_sparks",
                   length=(0.04, 0.12))
    for o in (sp if isinstance(sp, (list, tuple)) else [sp]):
        k.tag(o, "sparks")
    k.tag(a1.snow_flakes(k, (0, 9.0, 3.0), (3.0, 6.5, 3.0), n=500, seed=70, size=(0.012, 0.025), streak=0.05, strength=0.7), "sparks")
    k.tag(a1.snow_flakes(k, (0, 0.0, 1.0), (1.2, 0.8, 0.8), n=50, seed=71, size=(0.006, 0.012), streak=0.025, strength=0.6, name="snow_fg"), "sparks")

    for loc, e in ((tuple(hand), 160), ((-1.4, 0.9, 1.2), 70), ((1.6, 6.2, 1.5), 120), ((0.0, 14.5, 3.0), 300), ((0.5, 1.2, 0.5), 70)):
        L = k.light("POINT", loc, color=(0.25, 1.0, 0.35), energy=e, size=0.3)
        L.visible_camera = False

    k.camera((0.25, -2.0, 0.5), (0.0, 2.6, 1.5), lens=30)
    k.post(bloom=0.7, bloom_threshold=1.0, vignette=0.4, contrast=12, grain=0.02)
