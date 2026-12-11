"""CON-0324 Motion-comic title-card portrait: a lone warrior-prince (Arjuna) with crown, tilak and crimson drape in a
heroic upward three-quarter medium bust, crisp cel light, against a deep dark-teal background with flat crimson and
saffron graphic bands (2D anime / cel title card)."""
import math
TITLE = "Arjuna title-card bust on dark teal with crimson graphic bands"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Warrior-prince medium bust, crown and ornaments, centre frame", src="description / camera", tags=["arjuna"], min=0.12, where="center"),
    dict(item="Deep dark-teal flat background", src="palette / vfx", tags=["backdrop"], min=0.25),
    dict(item="Flat crimson / saffron graphic background shapes", src="vfx / animation", tags=["graphic"], min=0.05),
    dict(item="Heroic upward three-quarter medium bust framing", src="camera", cam=dict(lens_min=45, pitch_min=2)),
    dict(item="Crisp graphic cel-lighting: warm key on face/turban, dark flat shadows", src="lighting", visual=True),
    dict(item="Palette: dark teal, crimson, saffron-orange, cream, warm gold skin and ornaments", src="palette", visual=True),
]
VISUAL = {4: "pass: crisp warm key on face, crown and chest, flat dark cel shadows, ink outlines",
          5: "partial: crimson band, saffron stripe, warm gold skin/ornaments, cream crown read; the teal field renders near-black (deep teal only faintly) and he wears no crimson drape"}


def build(k):
    import sys, pathlib
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    import _agent5 as A
    A.register_poses(k); A.register_poses2(k)
    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.02, 0.1, 0.11), horizon=(0.03, 0.14, 0.15), strength=0.3)
    cam = (0.9, -2.6, 1.25)
    ar = k.hero("arjuna", (0, 0, 0), 18, "side_glare")
    A.slim(ar, 1)
    head = A.bone_world(ar, "head")
    # flat graphic backdrop: dark teal field, a crimson diagonal band and a thin saffron stripe
    bd = A.facing_plane(k, "backdrop", 9, 7, (0, 2.5, 1.4), cam, A.paper_mat("teal_m", (0.02, 0.17, 0.18), 1.0, 0.02))
    k.tag(bd, "backdrop")
    band = A.facing_plane(k, "band", 1.3, 9, (0.4, 2.3, 1.5), cam, A.paper_mat("crimson_m", (0.55, 0.02, 0.03), 1.0, 0.03))
    band.rotation_euler[1] += math.radians(30)
    k.tag(band, "graphic")
    st = A.facing_plane(k, "stripe", 0.22, 9, (1.3, 2.25, 1.5), cam, A.paper_mat("saffron_m", (1.0, 0.45, 0.05), 1.2, 0.03))
    st.rotation_euler[1] += math.radians(30)
    k.tag(st, "graphic")
    # crisp warm key from front-left high, cool teal rim from behind right
    k.light("AREA", (-1.6, -2.2, 2.6), (1.0, 0.85, 0.65), 260, 1.0, target=tuple(head))
    k.light("AREA", (1.4, 1.2, 2.0), (0.4, 0.9, 0.9), 120, 1.0, target=tuple(head))
    k.camera(cam, (head.x, head.y, head.z - 0.15), lens=50)
    k.post(bloom=0.2, bloom_threshold=1.0, posterize=8, ink=1.0, contrast=14, saturation=1.15, vignette=0.15)
