"""CON-0231 B&W ink-engraving two-shot: Satyavati's pleading gesture beside Bhishma's stoic armor column in palace chamber."""
import math
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Satyavati Pleading Beside Stoic Bhishma (B&W Ink)"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Pleading Satyavati looking up with raised hand", src="description / camera_plan", tags=["satyavati"], min=0.04, where="left"),
    dict(item="Stoic armored Bhishma standing tall beside her", src="description / camera_plan", tags=["bhishma"], min=0.07, where="right"),
    dict(item="Pillared Hastinapur palace chamber with dark left foreground column", src="description / lighting_plan", tags=["chamber"], min=0.35),
    dict(item="Subtle upward gaze two-shot framing", src="camera_plan", cam=dict(lens_min=32, pitch_min=4)),
    dict(item="Dark cross-hatched left pillar contrast against sunlit parchment back wall", src="lighting_plan", visual=True),
    dict(item="Strict B&W ink comic/engraving look (Satyavati from primitives; no female rig)", src="style / palette", visual=True),
]
VISUAL = {
    4: 'fail: the pillar stands on the right and is pale grey, not dark cross-hatched; the back wall is flat light grey with no sunlit parchment tone',
    5: 'partial: greyscale with ink outlines reads B&W comic, but shading is soft render grey with no hatching; primitive Satyavati reads as a mannequin (no female rig)',
}


def _satyavati(k, loc, sari_m, skin_m):
    parts = [
        k.cyl("st_sari", 0.32, 0.72, (0, 0, 0.0), sari_m, seg=14, r2=0.16),
        k.cyl("st_torso", 0.14, 0.42, (0, 0, 0.68), sari_m, seg=14, r2=0.12),
        k.sphere("st_head", 0.12, (0, 0, 1.24), skin_m, seg=14, scale=(0.9, 0.95, 1.1)),
        k.sphere("st_bun", 0.08, (-0.08, 0.06, 1.28), sari_m, seg=10),
        k.cyl("st_armR", 0.04, 0.45, (0.18, -0.14, 1.05), skin_m, seg=8, rot=(45, -35, 0)),
        k.cyl("st_armL", 0.04, 0.42, (-0.18, -0.05, 0.85), skin_m, seg=8, rot=(15, 18, 0)),
    ]
    s = k.join(parts, "satyavati")
    s.location = loc
    s.rotation_euler = (0, 0, math.radians(-58))
    return s


def build(k):
    import bpy
    import _agent3
    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.62, 0.62, 0.60), horizon=(0.76, 0.75, 0.72), ground=(0.24, 0.24, 0.23), strength=0.75)

    # Off-white paper chamber + dark hatched foreground left column
    paper_m = k.mat_noise("parchment_wall", (0.64, 0.62, 0.58), (0.76, 0.74, 0.70), scale=3.5, rough=0.92, bump=0.2)
    dark_col = k.mat_noise("hatched_col", (0.05, 0.05, 0.055), (0.12, 0.12, 0.13), scale=5.0, rough=0.85, bump=0.4)
    ch_objs = [
        k.plane("pal_floor", 24, 24, (0, 6, 0), paper_m),
        k.plane("pal_back", 20, 12, (0, 6.5, 4.5), paper_m, rot=(90, 0, 0)),
        k.pillar((-1.45, 0.35, 0.0), h=5.5, r=0.42, m=dark_col, bands=4, name="fg_pillar"),
        k.pillar((2.1, 3.2, 0.0), h=5.5, r=0.38, m=paper_m, bands=4, name="bg_pillar"),
        k.arch((-1.45, 0.35, 6.2), (2.1, 3.2, 6.2), 1.4, 0.5, dark_col, name="pal_arch", pointed=1.0),
    ]
    for o in ch_objs:
        k.tag(o, "chamber")

    # Pleading Satyavati left-center + stoic Bhishma right-center
    sari_m = k.mat("sari_ink", (0.36, 0.35, 0.34), rough=0.8)
    skin_m = k.mat("skin_paper", (0.68, 0.66, 0.64), rough=0.65)
    k.tag(_satyavati(k, (-0.42, 1.25, 0.0), sari_m, skin_m), "satyavati")

    bhishma = k.hero("karna", (0.68, 1.55, 0.0), face=24, pose_name="stand", tag_name="bhishma")
    bhishma.turn("head", "X", 8)
    bhishma.key_all(bpy.context.scene.frame_current)
    bpy.context.view_layer.update()
    _agent3.no_hero_subsurf()

    k.sun(azimuth=-48, elevation=42, color=(1.0, 0.98, 0.94), strength=3.2, angle=4.0)
    k.light("AREA", (0.5, -1.8, 2.2), color=(0.95, 0.95, 0.92), energy=260, size=3.0, target=(0.1, 1.4, 1.3))

    k.camera((-0.2, -2.0, 1.05), (0.2, 1.5, 1.38), lens=42)
    k.post(bloom=0.15, bloom_threshold=0.95, posterize=8, ink=1.0, ink_color=(0.015, 0.015, 0.015),
           saturation=0.0, contrast=16, vignette=0.28)
