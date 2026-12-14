"""REF-0408 as a Mahabharata frame (9:16): Kurukshetra night, the fourteenth-night battle. Karna (rig) stands braced
in dark armour, seen from a low angle, with two burnished-gold chakra mandalas blazing behind him like a halo.
Behind, a misty blue-grey battlefield: carved stone toranas loom out of cold teal fog and ranks of Kaurava soldiers
march away into the dark. Heavy chiaroscuro, cold cyan fog against antique gold."""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Karna before the golden mandalas, night war"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Dark armoured warrior reveal, low angle, centred", src="end_beats / mahabharata_application", tags=["karna"],
         min=0.04, where="center"),
    dict(item="Glowing golden circular mandalas behind the warrior", src="end_beats / vfx_elements", tags=["mandala"],
         min=0.02),
    dict(item="Marching army ranks receding in the misty battlefield", src="end_beats / mahabharata_application",
         tags=["army"], min=0.03),
    dict(item="Stone gateways looming in the fog", src="end_beats", tags=["torana"], min=0.01),
    dict(item="Low-angle hero framing", src="camera_angle", cam=dict(pitch_min=3, z_max=1.5)),
    dict(item="Heavy chiaroscuro: cold cyan/steel-blue fog, wet rim highlights, rich gold mandala backlight",
         src="lighting / atmosphere", visual=True),
    dict(item="Obsidian black, teal fog, gunmetal, burnished antique gold", src="palette", visual=True),
]
VISUAL = {
    5: "partial: strong chiaroscuro, Karna a dark silhouette rimmed by the gold mandala backlight over cold teal fog and a wet reflective floor; the fog is a flat teal wash (no depth layers) and the cyan key barely lifts his armour",
    6: "pass: obsidian black floor and figure, teal fog, gunmetal ranks, saturated antique-gold mandalas",
}


def build(k):
    import _agent4 as A4
    k.render_setup(samples=20, style="photoreal", exposure=0.0)
    k.world_sky(zenith=(0.004, 0.01, 0.014), horizon=(0.03, 0.08, 0.1), ground=(0.005, 0.01, 0.012), strength=1.0)
    k.sun(azimuth=170, elevation=35, color=(0.55, 0.8, 0.9), strength=0.6)
    wet = k.mat_noise("wet_ground", (0.006, 0.008, 0.01), (0.03, 0.035, 0.04), scale=2, rough=0.25, bump=0.4)
    k.tag(k.plane("battlefield", 300, 300, (0, 120, -0.01), wet), "ground")
    gunmetal = k.mat("army_gunmetal", (0.03, 0.04, 0.045), 0.45)
    for i, y in enumerate((10, 15, 21, 28, 36)):
        k.soldier_line(-4 - i * 3, 4 + i * 3, y, 8 + i * 3, kind="krk_kaurava_soldier", m=gunmetal, seed=i, face=180,
                       jitter=0.5, tag_name="army")
    stone = k.mat_noise("torana_stone", (0.05, 0.06, 0.065), (0.1, 0.11, 0.115), scale=3, rough=0.7, bump=0.5)
    for j, (x, y, s) in enumerate(((-6.5, 18, 1.0), (7.0, 26, 1.1))):
        P = [k.box(f"tor{j}_pl", (0.8 * s, 0.8 * s, 9 * s), (x - 2.6 * s, y, 4.5 * s), stone),
             k.box(f"tor{j}_pr", (0.8 * s, 0.8 * s, 9 * s), (x + 2.6 * s, y, 4.5 * s), stone)]
        for b, z in enumerate((6.6, 7.9, 9.2)):
            P.append(k.box(f"tor{j}_b{b}", ((7.4 - b * 0.4) * s, 0.6 * s, 0.45 * s), (x, y, z * s), stone))
        k.tag(k.join(P, f"torana{j}"), "torana")
    # gold mandalas behind the hero
    cam = (0.0, -4.6, 0.85)
    k.tag(A4.chakra(k, (0, 2.6, 1.95), 0.95, cam, color=(1.0, 0.5, 0.1), strength=1.4, teeth=24, name="mandala_in"), "mandala")
    k.tag(A4.chakra(k, (0, 3.0, 1.95), 1.6, cam, color=(0.9, 0.45, 0.08), strength=1.0, teeth=36, name="mandala_out"), "mandala")
    k.light("POINT", (0, 1.4, 2.2), color=(1.0, 0.65, 0.25), energy=250, size=0.5)            # gold backlight rim
    k.light("SPOT", (2.5, -2.5, 6.0), color=(0.5, 0.85, 1.0), energy=700, size=0.4, target=(0, 0, 1.4), spot=22)  # cold key
    h = k.hero("karna", (0, 0, 0), face=0, pose_name="braced", tag_name="karna")
    k.camera(cam, (0, 0, 1.75), lens=35)
    k.post(mist=(6, 45, (0.12, 0.25, 0.3), 0.6), bloom=0.2, bloom_threshold=1.5, vignette=0.4, saturation=1.05, contrast=12)
