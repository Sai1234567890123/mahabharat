"""REF-0216 Brahmashira fracture test (clay lookdev): a war chariot in flat grey clay shading sits in a neutral grey
viewport-like studio while a glowing cyan-white planar seam slices through it and rigid-body debris bursts off the
cut (middle/end beats: fracture seam + debris on the grey hull). The reel is landscape (Houdini screen capture);
TARGET_CELL (2, 4) is a 9:16 strip of grey viewport frames, so its score is rough. No UI, logos or ship designs."""
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
TITLE = "Brahmashira Slice Test: Clay Chariot Fractured by a Cyan Seam"
TARGET_CELL = (2, 4)
CHECKLIST = [
    dict(item="Grey clay war chariot (the fractured hull)", src="middle_beats / mahabharata_application", tags=["chariot"], min=0.08),
    dict(item="Emissive cyan-white fracture seam slicing through it", src="vfx_elements", tags=["seam"], min=0.004),
    dict(item="Rigid-body debris chunks bursting off the cut", src="end_beats / vfx", tags=["debris"], min=0.01),
    dict(item="Neutral grey viewport studio floor/backdrop", src="palette", tags=["backdrop"], min=0.3),
    dict(item="Low belly / 3-4 orbit view", src="camera_angle", cam=dict(z_max=3.0)),
    dict(item="Flat clay/matcap lighting, charcoal + neutral grey with a cyan plasma accent", src="lighting / palette", visual=True),
]
VISUAL = {
    5: 'fail: matte clay shading reads, but the frame washes pale grey-cyan with no charcoal mass and the cyan seam does not stand out as an accent',
}


def build(k):
    import random
    import _s5
    from mathutils import Vector
    k.render_setup(samples=20, style="3d", exposure=0.0, look="AgX - Base Contrast")
    cam = Vector((5.5, -6.5, 1.6))
    k.world_sky(zenith=(0.2, 0.2, 0.21), horizon=(0.22, 0.22, 0.23), ground=(0.2, 0.2, 0.2), strength=1.0)
    grey = k.mat("viewport_grey", (0.22, 0.22, 0.23), 1.0, spec=0.0)
    k.tag(k.box("backdrop_floor", (200, 200, 0.1), (0, 0, -0.05), grey), "backdrop")
    k.tag(k.box("backdrop_wall", (200, 1, 80), (0, 60, 40), grey), "backdrop")
    clay = k.mat("clay", (0.55, 0.55, 0.56), 0.55)
    ch = k.kit("krk_rank_chariot", (0, 0, 0), face=-35, m=clay)
    k.tag(ch, "chariot")
    seam_m = k.emission("seam", (0.5, 0.97, 1.0), 25)
    S = [k.box("seam", (0.03, 7, 4.5), (0.3, -0.5, 2.2), seam_m, rot=(0, 0, -35)),
         k.sphere("seam_glow", 1.0, (0.3, -0.5, 2.5), k.glow_falloff("seam_glow_m", (0.4, 0.9, 1.0), 1.2, 2.0), seg=24, scale=(0.35, 4.5, 3.5))]
    S[1].rotation_euler = (0, 0, -0.61)
    for o in S:
        o.visible_shadow = False
    _s5.tag_all(k, S, "seam")
    rnd = random.Random(6)
    D = []
    for i in range(40):
        p = (0.3 + rnd.uniform(-1.5, 2.5), -0.5 + rnd.uniform(-3, 3), rnd.uniform(0.5, 4.5))
        s = rnd.uniform(0.08, 0.35)
        D.append(k.box(f"chunk{i}", (s, s * rnd.uniform(0.5, 1.5), s * rnd.uniform(0.3, 1.0)), p, clay,
                       rot=(rnd.uniform(0, 90), rnd.uniform(0, 90), rnd.uniform(0, 90))))
    D.append(k.motes((0.8, -0.5, 2.5), (2, 3, 2), n=150, r=(0.02, 0.05), color=(0.6, 0.95, 1.0), strength=15, seed=2, name="debris_sparks"))
    _s5.tag_all(k, D, "debris")
    k.light("AREA", (5, -8, 10), color=(1, 1, 1), energy=900, size=10, target=(0, 0, 1))
    k.light("POINT", (0.6, -1.2, 2.5), color=(0.4, 0.9, 1.0), energy=200, size=0.5)
    k.camera(tuple(cam), (0, 0, 2.0), lens=28)
    k.post(bloom=0.5, bloom_threshold=0.9, saturation=0.9, contrast=4)
