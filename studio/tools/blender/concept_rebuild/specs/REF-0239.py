"""REF-0239 Badami rock-cut cave veranda as Vyasa's cave hermitage (end beat: tilting up the deep veranda pillars
facing the sunlit cliffs). Eye-level from inside the dark umber cave: two rows of carved Chalukyan pillars with cushion
capitals and brackets frame a harsh-sunlit, striated terracotta cliff with olive scrub and a strip of pale dusty sky; a
four-armed guardian relief stands in a shrine niche cut into the sunlit cliff, and a white-bearded rishi sits on the veranda
floor at the edge of the spill light for scale. Photoreal documentary look, 9:16."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Vyasa's Cave: The Sunlit Veranda"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Carved rock-cut pillars with cushion capitals and brackets", src="art_style / end_beats", tags=["pillars"], min=0.08),
    dict(item="Sunlit striated terracotta sandstone cliff beyond the veranda", src="start_beats / lighting", tags=["cliff"],
         min=0.1),
    dict(item="Dark cave ceiling and interior shadow mass", src="middle_beats / lighting", tags=["cave"], min=0.15),
    dict(item="Deity relief in a recessed shrine niche", src="end_beats / blender_tasks", tags=["relief"], min=0.008),
    dict(item="Seated rishi for human scale (Mahabharata application)", src="shot_scale / mahabharata_application", tags=["sage"], min=0.003),
    dict(item="Olive-green foliage at the cliff", src="palette", tags=["foliage"], min=0.004),
    dict(item="Eye-level walkthrough angle, wide lens", src="camera_angle", cam=dict(lens_max=28, z_max=1.9)),
    dict(item="Harsh warm sun on the terracotta cliff vs deep umber cave darkness lit by veranda spill; rust / ochre / umber / "
              "pale sky blue / olive; photoreal", src="lighting palette art_style", visual=True),
]
VISUAL = {7: "partial: dark umber pillar mass framing a sunlit striated rust cliff with a carved guardian in its shrine niche and olive scrub reads right, but the whole frame is pushed saturated orange (no cool ambient, no pale sky visible) and the rishi was hidden behind a pillar in the last render (moved into the centre opening after it, unrendered)"}


def build(k):
    import bpy
    import _agent3 as G
    import _agent4 as D
    k.render_setup(samples=20, style="photoreal", exposure=0.2)
    k.world_sky(zenith=(0.42, 0.58, 0.75), horizon=(0.75, 0.8, 0.82), ground=(0.45, 0.3, 0.2), strength=1.0)
    k.sun(azimuth=-25, elevation=48, color=(1.0, 0.84, 0.62), strength=4.5)
    sand = G.strata_mat("badami_rock", (0.5, 0.22, 0.11), (0.68, 0.36, 0.2), c3=(0.6, 0.29, 0.15), scale=0.9, distort=1.2)
    cave_m = k.mat_noise("cave_rock", (0.32, 0.15, 0.08), (0.45, 0.24, 0.13), scale=1.0, rough=0.9, bump=0.3)
    k.ground(c1=(0.45, 0.24, 0.13), c2=(0.6, 0.34, 0.18), scale=0.4, bump=0.3)
    # cave: ceiling slab, side walls, back wall (behind camera), veranda lip
    C = [k.box("ceiling", (12, 16, 2.0), (0, -5, 5.5), cave_m),
         k.box("wall_L", (1.0, 16, 6.5), (-5.0, -5, 3.25), cave_m),
         k.box("wall_R", (1.0, 16, 6.5), (5.0, -5, 3.25), cave_m),
         k.box("beam", (10, 0.8, 0.6), (0, 2.6, 4.25), cave_m),
         k.box("beam2", (10, 0.8, 0.6), (0, -1.0, 4.25), cave_m),
         k.box("plinth", (10, 2.0, 0.35), (0, 2.6, 0.17), cave_m)]
    k.tag(k.join(C, "cave"), "cave")
    # two rows of carved pillars (front row at the veranda edge)
    P = []
    for y in (-1.0, 2.6):
        for x in (-3.4, -1.15, 1.15, 3.4):
            P.append(G.rockcut_pillar(k, (x, y, 0.35 if y > 2 else 0.0), h=3.6 if y > 2 else 3.95, w=0.62, m=cave_m,
                                      name=f"pil{x}_{y}"))
    for o in P:
        k.tag(o, "pillars")
    # outside: a drop to a courtyard, then the striated cliff wall across the canyon
    cl = k.box("cliff", (80, 8, 40), (0, 20, 14), sand)
    k.tag(cl, "cliff")
    # recessed shrine niche cut into the sunlit cliff with a four-armed guardian relief (end beat)
    k.box("niche_back", (4.0, 1.0, 6.5), (0.6, 15.6, 5.4), k.mat("niche_shadow", (0.16, 0.07, 0.04), 0.9))
    rel = k.guardian_statue((0.6, 15.0, 2.1), h=5.6, m=sand, face=0, weapon="gada", name="relief")
    k.tag(rel, "relief")
    k.tag(k.box("niche_lintel", (5.4, 1.4, 0.8), (0.6, 15.3, 9.0), sand), "cliff")
    for i, x in enumerate((-12, -4, 6, 14)):
        k.tag(k.box(f"ledge{i}", (7, 4, 2.0 + i % 2), (x, 15.5, 1.0), sand), "cliff")
    # olive scrub at the cliff foot and on ledges
    olive = k.mat("olive_leaf", (0.2, 0.26, 0.08), 0.8)
    F = []
    for i, (x, y, z, r) in enumerate(((-7, 15.0, 2.2, 1.4), (-5, 15.4, 2.3, 1.0), (3, 15.5, 1.9, 1.3), (5, 15, 2.2, 0.9),
                                       (9, 15.2, 3.0, 1.2), (-2.4, 14.4, 1.0, 1.5), (3.4, 14.3, 1.0, 1.4), (-2, 15.8, 0.9, 1.1), (1, 15.9, 6.5, 0.8), (-9, 15.8, 9.0, 0.9))):
        F.append(k.sphere(f"scrub{i}", r, (x, y, z), olive, seg=12, scale=(1.3, 1, 0.8)))
    k.tag(k.join(F, "foliage"), "foliage")
    # rishi on the veranda floor at the edge of the light
    sg = D.sage(k, (0.35, 3.3, 0.35), face=195, seated=True, beard=True, look_up=5, palms=True, scale=1.0, name="vyasa")
    k.tag(sg, "sage")
    # bounced veranda spill (warm) into the cave
    k.light("POINT", (0, 4.5, 0.6), color=(1.0, 0.6, 0.35), energy=700, size=3.0)
    k.light("POINT", (0, -2.0, 0.4), color=(0.9, 0.5, 0.3), energy=120, size=2.0)
    k.camera((0.0, -0.4, 1.5), (0.0, 8.0, 2.7), lens=18)
    k.post(bloom=0.2, bloom_threshold=1.4, vignette=0.3, saturation=1.05, contrast=8)
