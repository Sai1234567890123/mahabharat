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
    5: "pass: blood-crimson rim on the braced warrior and the dragon's wings, dark chiaroscuro foreground crag and smoke, sky fading from crimson to a pale slate-teal horizon",
    6: "partial: kuwahara smoothing and ink edges give a painted dark-fantasy look, but there is no hand-made miniature or frame-by-frame texture; peaks are smooth cones",
}


def build(k):
    import bpy
    import _agent2 as A
    import _agent3
    import _w19_C as W
    k.render_setup(samples=20, style="painterly", exposure=-0.05)
    # blood-crimson upper sky breaking to pale slate-teal at the horizon
    k.world_sky(zenith=(0.3, 0.025, 0.035), horizon=(0.42, 0.55, 0.55), ground=(0.03, 0.035, 0.045), strength=0.9)

    # Dark rocky ground, foreground crag & jagged charcoal smoky peaks
    k.ground(size=260, c1=(0.04, 0.035, 0.04), c2=(0.11, 0.075, 0.065), scale=1.5, rough=0.92, bump=0.5)
    pk_m = k.mat_noise("smoky_peaks", (0.035, 0.035, 0.045), (0.11, 0.075, 0.075), scale=0.4, rough=0.9, bump=0.6)
    PK = W.peaks(k, [(-84, 95, 14, 34), (-50, 112, 16, 50), (-18, 128, 17, 62), (14, 106, 13, 42), (42, 120, 15, 54),
                     (74, 96, 13, 36), (104, 82, 11, 26), (-112, 76, 11, 24), (-32, 80, 9, 22), (28, 78, 9, 20)],
                 pk_m, seed=205, sharp=0.04, disp=0.07)
    for o in PK:
        k.tag(o, "peaks")
    crag_m = k.mat_noise("crag_rock", (0.05, 0.045, 0.05), (0.14, 0.1, 0.09), scale=1.2, rough=0.9, bump=0.7)
    crag = _agent3.crag(k, (1.8, -0.9, -0.55), (1.9, 1.5, 1.05), crag_m, seed=21, strength=0.2)
    k.tag(crag, "peaks")

    # Swooping bat-winged dragon plunging from the upper-left toward the warrior
    dr_body = k.mat_noise("dragon_paint", (0.035, 0.025, 0.03), (0.13, 0.035, 0.04), scale=4.0, rough=0.6, bump=0.4)
    dr_wing = k.mat("dragon_wing", (0.2, 0.03, 0.035), rough=0.7)
    dr = W.dragon(k, (-2.4, 9.0, 6.0), (24, 14, 38), dr_body, dr_wing, s=0.9, name="dragon",
                  horn_m=k.mat("dragon_horn", (0.55, 0.48, 0.4), rough=0.5))
    k.tag(dr, "dragon")

    # Braced warrior on the foreground crag, sword drawn, looking up at the dragon
    kar = k.hero("karna", (1.7, -1.0, 0.42), face=-105, pose_name="sword_draw", tag_name="warrior")
    kar.turn("head", "X", -18)
    kar.key_all(bpy.context.scene.frame_current)
    bpy.context.view_layer.update()
    _agent3.no_hero_subsurf()

    # Drifting battle smoke banks low over the field & winged swarm silhouettes against the sky
    sm_m = k.mat_noise("battle_smoke", (0.16, 0.1, 0.1), (0.3, 0.2, 0.19), scale=0.2, rough=1.0, bump=0.2)
    smk = A.cloud_bank((0, 32, 1.5), (26, 6, 1.0), n=14, r=(3, 6), m=sm_m, seed=205, name="smoke_bank", squash=0.45)
    k.tag(smk, "smoke")
    sw = A.wing_swarm((4, 34, 15), (14, 6, 5), n=22, span=(0.5, 1.1), m=k.emission("swarm_ink", (0.02, 0.012, 0.015), 1.0),
                      seed=205, name="swarm", face_to=(0.3, -5.0, 0.9))
    k.tag(sw, "smoke")

    # Blood-crimson battle rim light vs pale slate-teal sky fill
    k.sun(azimuth=150, elevation=18, color=(1.0, 0.22, 0.12), strength=5.0, angle=4.0)
    k.light("AREA", (4.0, -3.0, 4.0), color=(0.4, 0.66, 0.7), energy=380, size=3.5, target=(1.5, -1.0, 1.4))
    k.light("AREA", (-3.0, 4.0, 2.0), color=(1.0, 0.2, 0.12), energy=500, size=3.0, target=(-2.0, 9.0, 6.0))

    k.camera((0.3, -5.2, 0.7), (-0.2, 4.0, 3.2), lens=24)
    k.post(mist=(30, 160, (0.36, 0.44, 0.44), 0.38), bloom=0.4, bloom_threshold=0.85, kuwahara=4, ink=0.6, contrast=10, vignette=0.32)
