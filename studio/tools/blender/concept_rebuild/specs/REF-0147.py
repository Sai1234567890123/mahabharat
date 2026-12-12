"""REF-0147 Brihannala's fierce dance (reel rebuild, original Mahabharata scene): Arjuna as Brihannala (rig, dance
mudra) ignites into a fierce Rudra form before a vermilion jungle shrine at night; a fiery red-gold circular Theyyam
crown halo flares behind his head, red-orange fire uplight from shrine lamps, rising sparks; teal moonlit emerald
forest around; a diagonal multi-pass breakdown wipe turns the lower-left corner into the raw grey clay pass."""
import math
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Brihannala Ignites: Fire Dance Breakdown"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Dancer in a classical mudra pose (Arjuna as Brihannala)", src="mahabharata_application / middle_beats", tags=["dancer"], min=0.03),
    dict(item="Fiery red-gold circular Theyyam crown behind the dancer", src="blender_tasks / middle_beats", tags=["crown"], min=0.02),
    dict(item="Red fire-lit shrine with arches and lamps", src="end_beats / lighting", tags=["shrine"], min=0.1),
    dict(item="Rising fire embers / sparks", src="vfx_elements", tags=["embers"], min=0.004),
    dict(item="Misty teal-emerald jungle around the shrine", src="start_beats / palette", tags=["forest"], min=0.06),
    dict(item="Low-angle imposing shrine framing", src="camera_angle", cam=dict(z_max=1.4, pitch_min=0)),
    dict(item="Crimson-orange fire uplight against teal moonlight; emerald, crimson, gold palette", src="lighting / palette", visual=True),
    dict(item="Multi-pass breakdown overlay (clay pass wipe)", src="art_style / vfx_elements / blender_tasks", visual=True),
]
VISUAL = {6: "pass: red-orange fire uplight on the dancer, crimson shrine pillars and brass lamps, fiery red-gold mudi rings and sparks against teal-lit roof and jungle canopy; lower frame falls quite dark", 7: "partial: a diagonal clay-pass wipe with a bright seam turns the lower-left corner grey clay, but only one pass (no wireframe / ID / glitch layers) and it lands mostly on dark ferns; the mudra pose reads as a calm stance rather than a dance"}
CAM = (0.3, -3.4, 0.8)


def build(k):
    import bpy
    import _agent1, _agent3 as A3, _agent4 as A4, _agent5 as A5
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.01, 0.05, 0.06), horizon=(0.08, 0.3, 0.28), ground=(0.01, 0.02, 0.02), strength=1.4)
    k.sun(azimuth=200, elevation=30, color=(0.4, 0.85, 0.9), strength=2.0)
    k.ground(size=200, c1=(0.04, 0.07, 0.05), c2=(0.08, 0.12, 0.08), scale=0.5, loc=(0, 0, -0.01))
    verm = k.mat_noise("shrine_red", (0.45, 0.05, 0.03), (0.65, 0.12, 0.05), scale=3, rough=0.8, bump=0.3)
    stone = k.mat_noise("plat_stone", (0.2, 0.17, 0.14), (0.32, 0.27, 0.22), scale=2, rough=0.9, bump=0.4)
    roof = k.mat_noise("shrine_roof", (0.15, 0.04, 0.03), (0.28, 0.08, 0.04), scale=4, rough=0.8, bump=0.3)
    gold = k.mat("shrine_gold", (1.0, 0.65, 0.2), 0.3, metal=1.0)
    # dance platform + shrine behind
    k.tag(k.box("platform", (7, 5, 0.4), (0, 1.0, 0.2), stone), "shrine")
    k.tag(_agent1.hip_roof(k, (0, 5.2, 0.4), 7.0, 3.5, 3.6, 3.2, verm, roof, name="shrine"), "shrine")
    for x in (-2.6, -0.9, 0.9, 2.6):
        k.tag(k.pillar((x, 3.2, 0.4), h=3.6, r=0.2, m=verm, bands=3, name=f"sp{x}"), "shrine")
    for i in range(3):
        k.tag(k.arch((-2.6 + i * 1.73, 3.2, 3.2), (-0.9 + i * 1.73, 3.2, 3.2), 0.5, 0.15, m=gold, name=f"sarch{i}"), "shrine")
    k.tag(k.box("sanctum_dark", (5.2, 0.2, 2.8), (0, 3.45, 1.8), k.mat("sanc_dark", (0.03, 0.005, 0.005), 0.9)), "shrine")
    # lamps: nilavilakku brass stands with flames
    fl = k.emission("lamp_fire", (1.0, 0.45, 0.06), 12)
    for x in (-2.8, 2.8, -1.8, 1.8):
        y = 0.2 if abs(x) > 2 else 2.4
        k.tag(k.cyl(f"lamp{x}", 0.08, 1.1, (x, y, 0.4), gold, seg=10, r2=0.04), "shrine")
        k.tag(k.cyl(f"lampdish{x}", 0.22, 0.06, (x, y, 1.5), gold, seg=16), "shrine")
        f = A3.flame_shape(k, f"lampf{x}", (0, 0), 0.4, 0.16, fl, phase=x)
        f.location = (x, y, 1.55)
        k.tag(f, "embers")
        k.light("POINT", (x, y - 0.3, 1.6), color=(1.0, 0.4, 0.08), energy=120, size=0.15)
    # fire uplight on the dancer
    k.light("SPOT", (0.2, -1.0, 0.2), color=(1.0, 0.3, 0.05), energy=2500, target=(0, 0.8, 1.6), spot=50)
    k.light("SPOT", (-3.5, 3.5, 3.5), color=(0.2, 0.95, 1.0), energy=700, target=(0, 0.8, 1.6), spot=35)
    # forest: teal-emerald banyans and palms, both sides and behind
    leaf = k.mat("jungle_leaf", (0.04, 0.16, 0.12), 0.7)
    bark = k.mat("jungle_bark", (0.05, 0.04, 0.03), 0.9)
    for i, (x, y, h) in enumerate([(-6.5, 4, 13), (6.8, 5, 14), (-4.5, 11, 15), (5, 12, 15), (0, 16, 16)]):
        o = k.tree((x, y, 0), h=h, trunk_r=0.8, canopy_r=6, bark=bark, leaf=leaf, seed=i, name=f"jt{i}")
        for p in (o if isinstance(o, (list, tuple)) else [o]):
            k.tag(p, "forest")
    for i, x in enumerate((-4.2, 4.4, -5.6, 5.8)):
        k.tag(A4.palm(k, (x, -0.5 + i, 0), h=9 + i, m=leaf, lean=8 * (-1 if x > 0 else 1), seed=i, name=f"jp{i}"), "forest")
    for i in range(8):
        f = k.fern_card((-3.8 + i * 1.1 + (0.5 if i > 3 else 0), -2.2 + (i % 3) * 0.6, 0), size=1.4, m=leaf, rot=(0, 0, i * 25), seed=i, name=f"fern{i}")
        k.tag(f, "forest")
    k.light("SPOT", (0, -5, 9), color=(0.15, 0.9, 0.8), energy=5000, target=(0, 9, 8), spot=70)
    k.tag(k.plane("teal_mist", 30, 14, (0, 9.0, 6.0), k.emission("teal_mist_m", (0.1, 0.45, 0.42), 0.6, alpha=0.45), rot=(90, 0, 0)), "forest")
    # dancer: Arjuna as Brihannala, mudra pose
    h = k.hero("arjuna", (0, 0.8, 0.4), face=0, pose_name="mudra", scale=1.0, tag_name="dancer")
    A3.no_hero_subsurf()
    bpy.context.view_layer.update()
    head = (h.rig.matrix_world @ h.pb["head"].matrix).translation
    crown_m = k.emission("crown_fire", (1.0, 0.35, 0.05), 3.0)
    k.tag(A3.sigil(k, (head.x, head.y + 0.25, head.z + 0.1), 0.85, crown_m, face_to=CAM, spokes=20, poly=10, name="mudi"), "crown")
    for r, w in ((1.05, 0.03), (1.2, 0.02)):
        t = k.torus(f"mudi_ring{r}", r, w, (head.x, head.y + 0.3, head.z + 0.1), k.emission(f"mr{r}", (1.0, 0.6, 0.15), 4.0), rot=(90, 0, 0), seg=96, minor=6)
        t.visible_shadow = False
        k.tag(t, "crown")
    _agent1.embers(k, (0, 0.6, 1.4), (2.6, 1.0, 1.6), n=220, color=(1.0, 0.5, 0.12), strength=10, seed=3, name="sparks", length=(0.04, 0.12), width=(0.008, 0.02))
    for o in bpy.data.objects:
        if o.name.startswith("sparks"):
            k.tag(o, "embers")
    # multi-pass breakdown: lower-left corner shows the raw clay pass
    A5.clay_wipe(k, a=-1.0, b=-0.7, c=-0.42, clay=(0.55, 0.55, 0.55),
                 skip=("crown_fire", "lamp_fire", "sparks_m", "mr1.05", "mr1.2"))
    k.camera(CAM, (0, 1.0, 1.75), lens=24)
    k.post(bloom=0.7, vignette=0.35, saturation=1.2, contrast=12)
