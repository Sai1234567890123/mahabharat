"""CON-0101 EP01 Arjuna vs Karna: the mercy beat after the fury. Arjuna kneels beside a fallen warrior on the smoking
battlefield, bow laid down, in warm golden-orange firelight and a low sunset rim through the battle smoke; copper,
amber-gold, smoky umber, deep shadow. Low angle closing to an empathetic eye-level medium shot."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "The Mercy Beat: Arjuna Kneels in the Smoke"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Arjuna in a medium heroic/mercy beat (kneeling, still)", src="original_shot_description / story_purpose", tags=["arjuna"],
         min=0.04),
    dict(item="The fallen warrior beside him", src="story_purpose (mercy beat)", tags=["fallen"], min=0.01),
    dict(item="Battle smoke drifting behind", src="lighting_plan", tags=["smoke"], min=0.1),
    dict(item="Battlefield fires (golden-orange firelight)", src="lighting_plan", tags=["fire"], min=0.004),
    dict(item="Wide battleground behind: wrecks and banners", src="original_shot_description", tags=["wrecks"], min=0.02),
    dict(item="Low angle easing to eye-level medium framing", src="camera_plan", cam=dict(z_max=1.4, lens_min=35)),
    dict(item="Warm firelight and sunset rim through smoke; copper, amber-gold, smoky umber, deep shadow", src="lighting_plan", visual=True),
    dict(item="Poignant battlefield stillness after the fury", src="story_purpose", visual=True),
]
VISUAL = {6: "partial: warm copper/amber firelight, smoky umber and deep shadow with a copper rim on Arjuna; the fires bloom into white pillars rather than flame shapes and the smoke bank reads a little solid, like dunes", 7: "pass: Arjuna kneels still beside a fallen warrior with wrecks, a leaning banner and embers behind, a quiet beat after battle"}


def build(k):
    from mathutils import Vector
    import _agent2 as A
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.12, 0.07, 0.05), horizon=(0.85, 0.42, 0.15), ground=(0.06, 0.04, 0.03), strength=1.0,
                sun_dir=(0.4, 1.0, 0.06), sun_color=(1.0, 0.5, 0.18), sun_glow=3.0, glow_size=0.12)
    k.sun(azimuth=200, elevation=7, color=(1.0, 0.5, 0.2), strength=4.0, angle=2)
    k.ground(size=400, c1=(0.12, 0.08, 0.05), c2=(0.22, 0.14, 0.08), scale=0.5, bump=0.4)
    # Arjuna kneeling, bow laid on the ground before him
    h = k.hero("arjuna", (0.3, 0.6, 0), face=-30, pose_name="kneel", scale=1.0)
    k.bow((0.9, -0.1, 0.05), h=1.8, m=k.mat("bow_m", (0.3, 0.16, 0.06), rough=0.4), rot=(90, 0, 70), name="laid_bow")
    # the fallen warrior lying beside him (kit soldier laid on his back)
    fm = k.mat("fallen_m", (0.25, 0.15, 0.1), rough=0.7)
    fl = A.airborne("krk_kaurava_soldier", (-1.2, 0.9, 0.25), (-90, 0, 75), 1.0, fm)
    k.tag(fl, "fallen")
    # broken shield / dropped sword at his side
    k.sword((-0.4, 0.1, 0.03), 1.0, k.mat("steel", (0.5, 0.48, 0.45), rough=0.3, metal=1.0), rot=(90, 0, 20))
    # battleground behind: wrecks, a leaning banner, fires, smoke lit from below
    sil = k.silhouette_mat(color=(0.05, 0.03, 0.02))
    w1 = k.kit("krk_chariot_wreck", (-6, 12, 0), 30, 1.0, sil); k.tag(w1, "wrecks")
    k.tag(k.instance(w1, (7, 16, 0), 200), "wrecks")
    bn = k.kit("krk_ape_banner", (3.5, 9, 0), 0, 1.0, sil); bn.rotation_euler.y = math.radians(14); k.tag(bn, "wrecks")
    for i, (x, y, s) in enumerate(((-4, 9, 1.0), (5, 13, 1.4), (-9, 18, 1.6), (1.5, 20, 1.2))):
        fire = A.flame_ribbon([Vector((x, y, 0)), Vector((x + 0.1, y, 0.6 * s)), Vector((x - 0.1, y, 1.3 * s)), Vector((x, y, 1.9 * s))],
                              0.9 * s, name=f"fire{i}", up=(0, 1, 0))
        for o in fire:
            k.tag(o, "fire")
        k.light("POINT", (x, y - 0.5, 1.0), color=(1.0, 0.5, 0.15), energy=900 * s, size=0.6)
    k.tag(A.solid_clouds((0, 26, 4), (22, 4, 3), n=20, r=(3, 6), c1=(0.12, 0.08, 0.06), c2=(0.35, 0.2, 0.1), seed=4, emit=0.35,
                         name="smoke"), "smoke")
    k.tag(A.embers((0, 8, 2), (8, 6, 2), n=150, color=(1.0, 0.5, 0.12), strength=20, seed=3), "fire")
    # warm firelight key on Arjuna and a copper rim from the low sun behind
    k.light("AREA", (2.5, -1.5, 1.2), color=(1.0, 0.55, 0.22), energy=180, size=1.5, target=(0.3, 0.6, 0.9))
    k.light("SPOT", (-1.5, 4.0, 2.2), color=(1.0, 0.55, 0.2), energy=1600, size=0.3, target=(0.3, 0.6, 1.0), spot=35)
    k.camera((1.2, -3.6, 0.85), (-0.2, 2.5, 1.0), lens=40)
    k.post(mist=(8, 50, (0.45, 0.25, 0.12), 0.5), bloom=0.6, saturation=1.1, contrast=10, vignette=0.4)
