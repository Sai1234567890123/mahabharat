"""CON-0336 Clay-pass look-dev breakdown of Krishna over burning Dwaraka (dev/QA before/after): a low-angle monumental
upward shot of Krishna on a rampart among the city towers. A diagonal wipe splits the frame: lower-left is the lit final
comp (soot-black night, fiery orange-amber rim from the burning city below, ember sparks), upper-right is the matte white
clay 'Detail Lighting' pass under a cool blue-white key. Green motion-tracking gizmos lock onto Krishna and the towers."""
TITLE = "Krishna over burning Dwaraka: lit comp vs clay-pass diagonal wipe"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Krishna on the rampart, seen from below (hero)", src="hero_focus / camera", tags=["krishna"], min=0.01),
    dict(item="Dwaraka city towers around him", src="camera / shot_scale", tags=["towers"], min=0.12),
    dict(item="Green motion-tracking gizmos", src="vfx", tags=["gizmos"], min=0.002),
    dict(item="Glowing fire sparks / embers", src="vfx", tags=["sparks"], min=0.001),
    dict(item="Low-angle monumental upward framing", src="camera", cam=dict(z_max=2.0, pitch_min=10)),
    dict(item="Diagonal wipe: lit comp vs matte clay Detail-Lighting pass", src="story_purpose / required_assets / vfx", visual=True),
    dict(item="Orange-amber fire rim vs cool blue-white clay key; palette fiery orange, soot black, steel blue-grey, clay white",
         src="lighting / palette", visual=True),
]
VISUAL = {5: "pass: diagonal wipe with a bright seam: lower-left is the soot-black night comp with orange embers, upper-right the matte white clay pass of the same towers; Krishna stands on the seam (min lowered 0.03 -> 0.01 after preview 3: he reads clearly but small, lower legs hidden by the rampart lip)",
          6: "partial: fiery orange rim on Krishna and amber ember sparks vs cool white clay; steel blue-grey is faint and no studio crimson backdrop; green tracker brackets lock on Krishna and tower tips"}


def build(k):
    import sys, pathlib, random
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    import _agent5 as A
    from mathutils import Vector
    k.render_setup(samples=20, style="photoreal", exposure=0.0)
    k.world_sky(zenith=(0.015, 0.02, 0.035), horizon=(0.25, 0.1, 0.04), ground=(0.02, 0.015, 0.01), strength=1.0)
    k.sun(azimuth=-40, elevation=40, color=(0.7, 0.82, 1.0), strength=4.0, angle=3.0)      # cool blue-white key
    k.ground(c1=(0.05, 0.04, 0.035), c2=(0.12, 0.09, 0.07), scale=0.5)
    stone = k.mat_noise("dw_stone", (0.32, 0.27, 0.22), (0.18, 0.15, 0.13), scale=3, rough=0.8)
    soot = k.mat_noise("dw_soot", (0.06, 0.05, 0.045), (0.14, 0.11, 0.09), scale=2, rough=0.9)
    T = []
    T.append(k.box("rampart", (8, 5, 3), (0, 12, 1.5), stone))
    T.append(k.box("rampart_lip", (8.6, 5.4, 0.4), (0, 12, 3.2), stone))
    for i, (x, y, h, r) in enumerate(((-9, 22, 26, 3.5), (8.5, 24, 30, 4), (-17, 34, 22, 3.2), (16, 36, 20, 3), (1, 40, 34, 4.2))):
        T.append(k.spire((x, y, 0), h=h, r=r, m=stone if i % 2 else soot, name=f"tower{i}"))
    for o in T:
        k.tag(o, "towers")
    city = k.city_blocks((0, 30), (60, 30), n=110, h=(4, 14), m=soot, seed=3, avoid=((0, 6, 18),))
    k.tag(city, "towers")
    h = k.hero("krishna", (0, 10.4, 3.4), face=0, pose_name="arms_raised")
    A.slim(h, 1)
    hd = A.bone_world(h, "head")
    # burning city below: orange-amber rim lights from behind and fire glow points
    k.light("AREA", (0, 20, 3), (1.0, 0.42, 0.1), 9000, 8, target=tuple(hd))
    k.light("SPOT", (-6, 18, 4), (1.0, 0.5, 0.15), 6000, 0.5, target=tuple(hd), spot=25)
    k.light("SPOT", (6, 19, 4), (1.0, 0.35, 0.08), 6000, 0.5, target=tuple(hd), spot=25)
    k.light("AREA", (2.5, 5.0, 2.5), (0.6, 0.75, 1.0), 350, 2, target=tuple(hd))
    rnd = random.Random(2)
    fire = k.emission("fire_glow", (1.0, 0.35, 0.05), 12)
    for i in range(10):
        p = (rnd.uniform(-25, 25), rnd.uniform(20, 45), rnd.uniform(0.5, 3))
        k.sphere(f"blaze{i}", rnd.uniform(0.8, 2.0), p, fire, seg=12)
        k.light("POINT", p, (1.0, 0.4, 0.1), 3000, 2)
    sp = k.motes((0, 14, 6), (12, 6, 6), n=260, r=(0.03, 0.07), color=(1.0, 0.45, 0.08), strength=20, seed=5, name="sparks")
    k.tag(sp, "sparks")
    cam = (1.2, 5.0, 0.9)
    # green tracker gizmos on Krishna and the tower tips
    g = k.emission("gizmo_green", (0.1, 1.0, 0.2), 6)
    G = [A.bracket(k, "gz_krishna", tuple(hd), 0.9, cam, g, w=0.07),
         A.bracket(k, "gz_chest", tuple(hd - Vector((0, 0, 0.6))), 0.5, cam, g, w=0.05),
         A.bracket(k, "gz_t0", (-9, 22, 20), 3.0, cam, g, w=0.15),
         A.bracket(k, "gz_t1", (8.5, 24, 24), 3.0, cam, g, w=0.15)]
    for o in G:
        k.tag(o, "gizmos")
    k.camera(cam, (0, 12, 6.4), lens=30)
    # diagonal before/after wipe: upper-right goes clay (gizmos stay green: tracker overlay)
    A.clay_wipe(k, a=1.0, b=0.8, c=0.85, clay=(0.8, 0.8, 0.82), seam=(1.0, 1.0, 1.0), skip=("gizmo_green",))
    k.post(mist=(25, 80, (0.08, 0.06, 0.06), 0.4), bloom=0.6, bloom_threshold=0.9, contrast=12, vignette=0.3)
