"""REF-0288 Four-stage divyastra explosion breakdown in one vertical frame (the reel stacks the passes): top =
3D CGLO proxy pass (flat green/tan blocks on black), 2nd = blue/yellow genga pencil pass on grey, 3rd = flat cel paint
(orange/yellow fireball waves on grey), bottom = glowing composite (blinding orange-gold fireballs and a crimson
explosion dome on black-red, bloom). The same shot in each strip: shattering stone debris, rolling fireball waves and
an explosion dome behind a small warrior silhouette (Agneyastra strike). Built as four strips under one ortho camera."""
TITLE = "Agneyastra blast pipeline: CGLO / genga / cel / composite strips"
TARGET_CELL = (5, 5)
CHECKLIST = [
    dict(item="Strip 1: 3D CGLO proxy pass (flat green/tan blocks on black)", src="art_style", tags=["cglo"], min=0.08, where="upper_half"),
    dict(item="Strip 2: blue/yellow pencil genga pass on grey", src="art_style", tags=["genga"], min=0.08),
    dict(item="Strip 3: flat cel-paint pass", src="art_style", tags=["cel"], min=0.08),
    dict(item="Strip 4: glowing composite pass", src="art_style / lighting", tags=["comp"], min=0.08, where="bottom"),
    dict(item="Multi-layered fireball waves", src="middle_beats / vfx_elements", tags=["fireballs"], min=0.1),
    dict(item="Shattering polygonal rock debris", src="middle_beats / vfx_elements", tags=["debris"], min=0.02),
    dict(item="Flat unlit layers vs intense composited bloom and rim glow", src="lighting", visual=True),
    dict(item="Pipeline green/yellow/blue/grey raw layers; crimson / orange-gold in the composite", src="palette", visual=True),
]
VISUAL = {6: "pending", 7: "pending"}

H = 0.889


def _strip(k, z0, mode, rnd):
    E = lambda n, c, s=1.0: k.emission(f"{n}_{mode}", c, s)          # noqa: E731
    if mode == "cglo":
        bg, fb, fb2, deb, dome, fig = (E("bg", (0, 0, 0)), E("fb", (0.25, 0.55, 0.35)), E("fb2", (0.45, 0.7, 0.5)),
                                       E("deb", (0.6, 0.45, 0.28)), E("dome", (0.2, 0.35, 0.28)), E("fig", (0.5, 0.5, 0.5)))
    elif mode == "genga":
        bg, fb, fb2, deb, dome, fig = (E("bg", (0.8, 0.8, 0.8)), E("fb", (0.95, 0.85, 0.2)), E("fb2", (0.35, 0.4, 0.95)),
                                       E("deb", (0.55, 0.55, 0.6)), E("dome", (0.7, 0.72, 0.9)), E("fig", (0.25, 0.25, 0.35)))
    elif mode == "cel":
        bg, fb, fb2, deb, dome, fig = (E("bg", (0.72, 0.72, 0.72)), E("fb", (1.0, 0.45, 0.02)), E("fb2", (1.0, 0.8, 0.1)),
                                       E("deb", (0.6, 0.4, 0.25)), E("dome", (0.95, 0.3, 0.05)), E("fig", (0.05, 0.05, 0.08)))
    else:
        bg, fb, fb2, deb, dome, fig = (E("bg", (0.12, 0.01, 0.01)), E("fb", (1.0, 0.4, 0.05), 6), E("fb2", (1.0, 0.85, 0.4), 12),
                                       E("deb", (0.1, 0.03, 0.02)), E("dome", (0.9, 0.1, 0.03), 3), E("fig", (0.0, 0.0, 0.0)))
    tag = mode
    k.tag(k.plane(f"bg_{mode}", 2.02, H, (0, 3.0, z0 + H / 2), bg, rot=(90, 0, 0)), tag)
    # explosion dome (half disc) behind
    k.tag(k.sphere(f"dome_{mode}", 0.55, (0.15, 2.5, z0 + 0.34), dome, seg=24, scale=(1.4, 0.2, 0.6)), "fireballs")
    # rolling fireball wave: overlapping blobs across the lower half
    F = []
    r2 = random.Random(3)
    for i in range(14):
        x = -1.0 + i * 0.15 + r2.uniform(-0.05, 0.05)
        F.append(k.sphere(f"fbA_{mode}{i}", r2.uniform(0.1, 0.2), (x, 2.0, z0 + r2.uniform(0.17, 0.35)), fb, seg=12, scale=(1, 0.3, 0.8)))
        F.append(k.sphere(f"fbB_{mode}{i}", r2.uniform(0.05, 0.1), (x + 0.04, 1.9, z0 + r2.uniform(0.12, 0.35)), fb2, seg=10, scale=(1, 0.3, 0.8)))
    k.tag(k.join(F, f"fireballs_{mode}"), "fireballs")
    # debris shards flying up
    D = []
    r3 = random.Random(5)
    for i in range(16):
        D.append(k.box(f"deb_{mode}{i}", (r3.uniform(0.03, 0.1), 0.01, r3.uniform(0.03, 0.08)), (r3.uniform(-0.9, 0.9), 1.8,
                       z0 + r3.uniform(0.35, 0.8)), deb, rot=(0, r3.uniform(0, 90), 0)))
    k.tag(k.join(D, f"debris_{mode}"), "debris")
    # warrior silhouette, left, arm thrust forward
    k.tag(k.join([k.box(f"body_{mode}", (0.05, 0.01, 0.16), (-0.6, 1.7, z0 + 0.26), fig),
                  k.sphere(f"head_{mode}", 0.03, (-0.6, 1.7, z0 + 0.38), fig, seg=8),
                  k.box(f"arm_{mode}", (0.14, 0.01, 0.02), (-0.52, 1.7, z0 + 0.3), fig),
                  k.box(f"legs_{mode}", (0.08, 0.01, 0.12), (-0.6, 1.7, z0 + 0.12), fig, rot=(0, 15, 0))], f"warrior_{mode}"), tag)


random = __import__("random")


def build(k):
    import sys, pathlib
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0, 0, 0), horizon=(0, 0, 0), ground=(0, 0, 0), strength=0.0)
    rnd = random.Random(1)
    zb = -3.556 / 2
    for i, mode in enumerate(("comp", "cel", "genga", "cglo")):
        _strip(k, zb + i * H, mode, rnd)
    cam = k.camera((0, -6, 0), (0, 0, 0), lens=50)
    cam.data.type = "ORTHO"
    cam.data.ortho_scale = 3.556
    k.post(bloom=0.8, bloom_threshold=1.0, posterize=10, ink=0.5, contrast=6)
