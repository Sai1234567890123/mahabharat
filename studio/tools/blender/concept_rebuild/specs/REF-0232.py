"""REF-0232 Astra invocation: dormant jade-gold weapon erupting in crackling golden orb & solar light beams in courtyard."""
import math
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Astra Invocation: Golden Orb & Solar Radiance"
TARGET_CELL = (4, 0)
TARGET_ROWS = 10
CHECKLIST = [
    dict(item="Hero channeling dormant divine Astra weapon in courtyard", src="start_beats / mahabharata_application", tags=["arjuna"], min=0.04),
    dict(item="Blazing floating golden-jade orb erupting with light beams", src="middle_beats / vfx_elements", tags=["orb"], min=0.03),
    dict(item="Radial golden light rays and crackling electric arcs", src="vfx_elements", tags=["rays"], min=0.02),
    dict(item="Shadowed slate-blue traditional courtyard pillars and chains", src="art_style / lighting", tags=["courtyard"], min=0.25),
    dict(item="Flying golden embers and dust motes", src="vfx_elements / atmosphere", tags=["embers"], min=0.002),
    dict(item="Heroic low-angle tilt-up during energy release", src="camera_angle", cam=dict(lens_max=34, pitch_min=4)),
    dict(item="Warm golden weapon flares cutting through cool slate-blue temple shadows", src="lighting / palette", visual=True),
]
VISUAL = {6: "pending: ready for L4 render"}


def build(k):
    import bpy
    import _agent3
    k.render_setup(samples=20, style="3d", exposure=-0.1)
    k.world_sky(zenith=(0.04, 0.08, 0.16), horizon=(0.12, 0.20, 0.32), ground=(0.02, 0.03, 0.05), strength=0.55)

    # Cool slate-blue courtyard & temple roof silhouettes
    slate = k.mat_noise("donghua_slate", (0.04, 0.07, 0.12), (0.09, 0.13, 0.20), scale=2.0, rough=0.72, bump=0.25)
    ct = k.hall(length=28, width=9.0, h=6.5, spacing=5.0, m=slate, wall_m=slate, arches=True, back_wall=True, roof=False, name="courtyard")
    for o in ct:
        k.tag(o, "courtyard")
    k.tag(k.plane("ct_floor", 36, 40, (0, 10, 0), slate), "courtyard")

    # Hero invoking Astra in mudra pose
    arj = k.hero("arjuna", (-0.35, 1.4, 0.0), face=-22, pose_name="mudra", tag_name="arjuna")
    arj.key_all(bpy.context.scene.frame_current)
    bpy.context.view_layer.update()
    _agent3.no_hero_subsurf()

    # Floating blazing jade-gold Astra orb + radial golden rays & electric arcs
    cam_pos = (0.3, -4.2, 1.15)
    orb_c = (0.32, 0.75, 1.62)
    jade_ring = k.torus("jade_relic", 0.26, 0.03, orb_c, k.mat("jade_gold", (0.12, 0.65, 0.42), 0.22, metal=0.6), rot=(72, 18, 0), seg=32, minor=6)
    orb_core = k.halo(orb_c, 0.68, (1.0, 0.84, 0.32), strength=18.0, face_to=cam_pos, rings=2, rays=14, name="astra_orb")
    k.tag(jade_ring, "orb"); k.tag(orb_core, "orb")

    for r in k.light_rays(orb_c, (0.2, 2.5, 2.2), n=12, length=5.5, spread=42, width=(0.08, 0.38),
                          color=(1.0, 0.82, 0.28), strength=5.0, seed=32, name="orb_rays"):
        k.tag(r, "rays")
    for i in range(4):
        ang = i * math.pi / 2 + 0.4
        b = _agent3.lightning_bolt(k, orb_c, (orb_c[0] + math.cos(ang) * 1.4, orb_c[1] + 0.4, orb_c[2] + math.sin(ang) * 1.4),
                                   width=0.03, jitter=0.14, segs=10, color=(1.0, 0.88, 0.35), strength=15.0, up=(0, -1, 0), seed=i + 10, name=f"arc_{i}")
        k.tag(b, "rays")

    k.tag(k.motes(orb_c, (1.8, 1.5, 1.4), n=140, r=(0.008, 0.022), color=(1.0, 0.80, 0.28), strength=12.0, seed=5), "embers")
    k.light("POINT", (orb_c[0], orb_c[1] - 0.15, orb_c[2]), color=(1.0, 0.78, 0.28), energy=1400, size=0.3)
    k.light("AREA", (-3.0, -2.5, 4.5), color=(0.24, 0.45, 0.82), energy=360, size=4.0, target=(0, 1.4, 1.4))

    k.camera(cam_pos, (0.0, 1.2, 1.55), lens=28)
    k.post(mist=(6, 36, (0.10, 0.18, 0.28), 0.42), bloom=0.85, bloom_threshold=0.78, contrast=10, vignette=0.35)
