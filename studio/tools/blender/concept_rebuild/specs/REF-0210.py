"""REF-0210 Arjuna's reluctant draw: on his chariot at Kurukshetra, Arjuna draws the Gandiva toward Karna in a medium
low shot, golden dusty backlight flaring behind him, the gilded chariot rail and banner pole beside him, battlefield smoke
drifting (start beats 017-033: tearful Arjuna drawing the bow)."""
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Arjuna Draws the Gandiva against Karna, Tears in the Dust"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Arjuna drawing the bow, medium framing", src="start_beats", tags=["arjuna"], min=0.12),
    dict(item="Gilded chariot rail / wheel behind him", src="start_beats / palette", tags=["chariot"], min=0.03),
    dict(item="Golden sun-flare bloom behind Arjuna", src="vfx_elements", tags=["sun"], min=0.005),
    dict(item="Drifting battlefield smoke / dust", src="vfx_elements", tags=["dust"], min=0.05),
    dict(item="War banner", src="start_beats", tags=["banner"], min=0.003),
    dict(item="Low heroic angle", src="camera_angle", cam=dict(pitch_min=3)),
    dict(item="Dusty golden-amber war backlight; bronze/gold armour, ochre dust, crimson accents; photoreal", src="lighting / palette", visual=True),
]
VISUAL = {6: "partial: warm golden backlight, gilded wheel, gold-silver armour and a crimson flag read photoreal, but the sky is a pale beige wash with little dusty amber drama, the purple dhoti outweighs the ochre palette and the oversized bow reads flat"}


def build(k):
    import _s5
    from mathutils import Vector
    k.render_setup(samples=20, style="photoreal", exposure=0.3)
    cam = Vector((0.9, -2.7, 1.15))
    k.world_sky(zenith=(0.35, 0.3, 0.25), horizon=(0.95, 0.72, 0.42), ground=(0.4, 0.3, 0.2), strength=1.4)
    k.ground(c1=(0.4, 0.3, 0.18), c2=(0.55, 0.42, 0.27), scale=0.5)
    gold = k.mat("chariot_gold", (0.75, 0.5, 0.2), 0.3, metal=1.0)
    ch = k.kit("krk_arjuna_chariot", (2.2, 4.0, 0), face=25)
    k.tag(ch, "chariot")
    k.tag(k.wheel((-1.5, 2.2, 1.2), r=1.2, spokes=12, m=gold, face=70, name="wheel"), "chariot")
    import bpy
    h = k.hero("arjuna", (0, 0, 0), face=-20, pose_name="bow_full_draw")
    k.tag(h.rig, "arjuna")
    bpy.context.view_layer.update()
    hp = (h.rig.matrix_world @ h.pb["hand_fk.L"].matrix).translation
    k.tag(k.bow(tuple(hp), h=1.9, m=k.mat("gandiva", (0.45, 0.25, 0.08), 0.35, metal=0.5), rot=(0, 0, -20), draw=0.5, name="gandiva"), "arjuna")
    pole = k.mat("pole", (0.25, 0.15, 0.06), 0.6)
    flag = k.mat("flag", (0.7, 0.08, 0.05), 0.8)
    k.tag(_s5.banner(k, (-0.6, 4.5, 0), h=5.0, w=1.0, flag_h=0.9, pole_m=pole, flag_m=flag, seed=3), "banner")
    sun_c = Vector((-2.5, 40, 12))
    _s5.tag_all(k, _s5.sun_disc(k, sun_c, 1.3, cam, color=(1.0, 0.85, 0.55), strength=40, glow=5.0), "sun")
    D = [k.sphere(f"dust{i}", 1.0, (x, 12 + i * 6, 1.5), k.glow_falloff(f"dust_m{i}", (0.95, 0.75, 0.5), 0.8, 1.2), seg=20,
                  scale=(10, 3, 3)) for i, x in enumerate((-4, 3, -2, 5))]
    for o in D:
        o.visible_shadow = False
    _s5.tag_all(k, D, "dust")
    k.sun(165, 20, color=(1.0, 0.78, 0.5), strength=5)
    k.light("AREA", (2.0, -2.5, 2.2), color=(1.0, 0.85, 0.7), energy=150, size=2, target=(0, 0, 1.5))
    k.camera(tuple(cam), (0, 0, 1.6), lens=32)
    k.post(mist=(5, 60, (0.85, 0.7, 0.5), 0.35), bloom=0.8, bloom_threshold=0.85, vignette=0.3, saturation=1.1, contrast=12)
