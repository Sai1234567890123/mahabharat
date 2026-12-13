"""CON-0304 Karna title-card bow-draw silhouette/portrait: slight low-angle framing of Karna drawing the luminous
solar-gold Vijaya bow, whose warm amber-gold radiance under-lights his face, indigo scarf, and bronze armor against
dark smoky charcoal shadows and drifting fiery embers."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))

TITLE = "Karna Title-Card Portrait: Luminous Solar-Gold Vijaya Bow Draw"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Karna in dramatic slight low-angle bow-draw portrait", src="original_shot_description / camera_plan", tags=["karna"], min=0.08),
    dict(item="Luminous curved golden Vijaya bow and arrow framing his face", src="story_purpose / lighting_plan", tags=["bow"], min=0.015),
    dict(item="Drifting fiery solar ember wisps across the dark background", src="style vfx_elements", tags=["embers"], min=0.003),
    dict(item="Dark smoky charcoal-bronze title backdrop", src="lighting_plan", tags=["backdrop"], min=0.25),
    dict(item="Slight low-angle heroic framing", src="camera_plan", cam=dict(z_max=1.5, pitch_min=5)),
    dict(item="Warm solar amber-gold under-key from Vijaya bow against deep charcoal-bronze shadows and indigo scarf accent", src="lighting_plan", visual=True),
]
VISUAL = {
    5: 'partial: amber-gold against charcoal-black with drifting embers is there, but the face-on bow glow floods the left two thirds pale cream, Karna shows only as fragments at the bottom and no indigo scarf reads',
}


def build(k):
    import _agent4 as a4
    k.render_setup(samples=20, style="anime", exposure=0.05)
    k.world_sky(zenith=(0.012, 0.01, 0.012), horizon=(0.06, 0.035, 0.018), ground=(0.01, 0.008, 0.008), strength=0.8)
    # dark smoky charcoal-bronze backdrop
    bg_m = k.mat_noise("title_smoke_bg", (0.015, 0.012, 0.01), (0.075, 0.045, 0.02), scale=1.2, rough=0.9)
    bk = [
        k.plane("smoke_wall", 14.0, 9.0, (0.0, 4.5, 2.0), bg_m, rot=(90, 0, 0)),
        k.plane("smoke_floor", 20.0, 20.0, (0.0, 2.0, 0.0), bg_m),
    ]
    for o in bk:
        k.tag(o, "backdrop")
    # Karna drawing bow (face=-55 aims his +X bow arm toward front-left)
    h = k.hero("karna", (0.15, 0.3, 0.0), -55, "bow_full_draw", scale=1.05, tag_name="karna")
    indigo_m = k.mat("indigo_scarf", (0.04, 0.06, 0.24), rough=0.65)
    scarf = k.ribbon("karna_scarf", [(0.25, 0.35, 1.48), (0.75, 0.75, 1.38), (1.35, 1.15, 1.15)], [0.16, 0.24, 0.08], indigo_m, up=(0, 0, 1))
    k.tag(scarf, "karna")
    # luminous solar-gold curved Vijaya bow & arrow framing his face
    vijaya_m = k.mat("vijaya_solar_gold", (1.0, 0.72, 0.16), rough=0.2, metal=0.9, emit=(1.0, 0.65, 0.12), emit_strength=7.5)
    str_m = k.emission("vijaya_string", (1.0, 0.85, 0.4), 5.0)
    bw = k.bow((-0.45, -0.35, 1.45), h=1.85, m=vijaya_m, rot=(8, 0, -55), string_m=str_m, name="vijaya_bow", draw=0.42)
    ar = k.arrow((0.1, 0.12, 1.48), (-0.82, -0.68, 1.48), r=0.015, m=vijaya_m, head_m=vijaya_m, name="vijaya_arrow")
    halo = k.halo((-0.35, -0.25, 1.48), 0.95, color=(1.0, 0.68, 0.16), strength=5.0, face_to=(0.65, -2.6, 1.05), rings=1, rays=8, name="bow_aura")
    halo.visible_shadow = False
    for o in (bw, ar, halo):
        k.tag(o, "bow")
    # drifting fiery ember wisps
    em = k.motes((0.0, 0.8, 1.4), (2.4, 1.8, 1.3), n=160, r=(0.008, 0.022), color=(1.0, 0.52, 0.08), strength=14.0, seed=304)
    k.tag(em, "embers")
    # warm solar amber-gold under-key radiating off Vijaya onto cheeks and forearm
    k.light("POINT", (-0.42, -0.45, 1.25), color=(1.0, 0.68, 0.18), energy=220, size=0.35)
    k.light("AREA", (-1.5, 2.2, 2.4), color=(0.85, 0.2, 0.08), energy=280, size=2.0, target=(0.15, 0.3, 1.45))
    k.camera((0.65, -2.55, 1.05), (-0.05, 0.3, 1.48), lens=36, dof_target=(0.15, 0.3, 1.52), fstop=4.0)
    k.post(posterize=10, ink=0.6, ink_color=(0.02, 0.01, 0.01), bloom=0.7, bloom_threshold=1.0,
           vignette=0.38, contrast=14, saturation=1.18)
