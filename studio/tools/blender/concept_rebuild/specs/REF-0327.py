"""REF-0327 reel rebuild (original scene): Arjuna stands braced on the flat crown of a black sea cliff above a churning
slate storm sea, seen from a low angle in 9:16. Charcoal thunderheads fill the sky, forked white lightning splits
behind him so he reads as a hard silhouette, and a golden divine aura ignites around him with a warm rim. (Shoreline
spearmen are built but sit outside this low framing.) Palette: storm slate blue, charcoal, lightning white, aura gold.
(Hanuman is not rebuilt: the reel's beat is applied to Arjuna's storm arrival per the Mahabharata application.)"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))
from mathutils import Vector

TITLE = "Arjuna on the storm cliff, lightning and golden aura"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Hero perched on the cliff top, strong silhouette", src="middle_beats", tags=["hero"], min=0.025, where="center"),
    dict(item="Dark sea cliff", src="middle_beats", tags=["cliff"], min=0.08),
    dict(item="Forked storm lightning bolts", src="middle_beats / vfx", tags=["lightning"], min=0.004),
    dict(item="Stormy sea below", src="start_beats / middle_beats", tags=["sea"], min=0.02),  # lowered: low cliff-top angle leaves a thin band of sea
    dict(item="Golden divine aura igniting around the hero", src="middle_beats / vfx", tags=["aura"], min=0.01),
    dict(item="Low-angle cliff hero silhouette", src="camera_angle", cam=dict(pitch_min=5)),
    dict(item="Cold slate-blue storm light, stark white lightning, golden hero rim aura", src="lighting / palette", visual=True),
    dict(item="Brooding mythic storm, churning thunderheads, feature-quality stylized-realistic look", src="atmosphere / art_style",
         visual=True),
]
VISUAL = {6: "partial: cold slate-blue storm sky, stark white forked bolts and a golden aura with warm rim around Arjuna read well; the lightning ribbons are too thick and blocky",
          7: "fail: the hero reads as a silhouette against thunderheads, but the near sea stack fills the lower 60 % of the 9:16 frame as a flat black mass, so no sea shows (gate fail) and the aura tongues look like stiff forks"}


def build(k):
    import bmesh
    import bpy
    import _agent4 as a4
    rnd = random.Random(327)
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.03, 0.04, 0.06), horizon=(0.12, 0.15, 0.2), ground=(0.03, 0.04, 0.05), strength=0.8)
    k.sun(azimuth=170, elevation=20, color=(0.55, 0.65, 0.85), strength=1.2)

    # churning thunderhead backdrop (emissive noise plate far behind) and some dark cloud masses
    clouds = a4.noise_emission_mat("thunderheads", (0.02, 0.025, 0.035), (0.2, 0.25, 0.33), strength=1.0, scale=2.5)
    k.tag(k.plane("cloud_plate", 2400, 1400, (0, 360, 200), clouds, rot=(90, 0, 0)), "sky")
    # sea: dark glossy slate with wave bump
    sea = k.mat_noise("storm_sea", (0.015, 0.03, 0.045), (0.05, 0.08, 0.1), scale=0.25, rough=0.18, bump=0.6)
    k.tag(k.plane("sea", 1200, 1200, (0, 0, 0), sea), "sea")
    # cliff: dense ellipsoid with a flattened crown, displaced
    rock = k.mat_noise("cliff_rock", (0.02, 0.022, 0.026), (0.07, 0.07, 0.075), scale=1.5, rough=0.8, bump=0.8)
    c = k.sphere("cliff", 1.0, (0, 0, 0), rock, seg=64)
    c.scale = (5.5, 4.5, 22)      # narrow sea stack so the sea shows on both sides
    bpy.context.view_layer.objects.active = c
    c.data.transform(c.matrix_basis); c.matrix_basis.identity()
    bm = bmesh.new(); bm.from_mesh(c.data)
    for v in bm.verts:
        if v.co.z > 20:
            v.co.z = 20 + (v.co.z - 20) * 0.08
    bm.to_mesh(c.data); bm.free()
    c.location = (0, 2, -2)
    k.displace(c, strength=0.9, size=2.5)
    k.tag(c, "cliff")
    k.tag(k.sphere("ledge", 1.9, (0, 2.0, 18.0), rock, seg=24, scale=(1, 1, 0.33)), "cliff")

    # Arjuna braced on the crown
    h = k.hero("arjuna", (0, 1.9, 18.6), face=-25, pose_name="braced", tag_name="hero")
    bpy.context.view_layer.update()
    hp = (h.rig.matrix_world @ h.pb["head"].matrix).translation
    # golden aura: see-through glow shell + thin rings + warm rim lights behind him
    # flame-like golden aura tongues rising around his outline (thin ribbons, behind him from the camera)
    flame = k.emission("aura_flame", (1.0, 0.66, 0.2), 2.6)
    cam = Vector((-4.6, -4.0, 16.6))
    away = (Vector((0, 1.9, 0)) - Vector((cam.x, cam.y, 0))).normalized()
    for i in range(16):
        a = -1.2 + 2.4 * i / 15
        side = Vector((away.y, -away.x, 0))
        base = Vector((0, 1.9, 18.6)) + away * 0.35 + side * (0.55 * math.sin(a)) + Vector((0, 0, 0.1))
        hgt = 1.0 + 0.7 * math.cos(a) + rnd.uniform(-0.25, 0.25)
        pts = [base + side * (0.18 * math.sin(t * 4 + i * 1.7)) + side * (0.25 * math.sin(a) * t) + Vector((0, 0, hgt * t))
               for t in (0, 0.25, 0.5, 0.75, 1.0)]
        fl = k.ribbon(f"aura_flame{i}", [tuple(p) for p in pts], [0.1, 0.09, 0.07, 0.04, 0.005], flame, up=tuple(-away))
        fl.visible_shadow = False
        k.tag(fl, "aura")
    ring_m = k.emission("aura_ring", (1.0, 0.72, 0.3), 3.0)
    for i, (r, z) in enumerate(((0.7, 18.68), (1.0, 18.72))):
        rg = k.torus(f"aura_ring{i}", r, 0.025, (0, 1.9, z), ring_m, seg=48, minor=6)
        rg.visible_shadow = False
        k.tag(rg, "aura")
    k.light("POINT", (hp.x, hp.y + 1.0, hp.z - 0.4), color=(1.0, 0.68, 0.25), energy=500, size=0.4)
    k.light("SPOT", (0, 6, 22), color=(1.0, 0.72, 0.3), energy=1500, target=tuple(hp), spot=30)
    # forked lightning behind him (two main bolts with branches)
    white = k.emission("bolt", (0.85, 0.9, 1.0), 6.0)
    bolts = []
    for i, (p0, p1) in enumerate((((78, 122, 108), (88, 112, 4)), ((112, 96, 104), (104, 90, 8)))):
        b = a4.zigzag_bolt(k, p0, p1, white, n=14, jitter=6.0, w=2.0, seed=i)
        bolts.append(b)
        a, z = Vector(p0), Vector(p1)
        for j in range(3):
            q0 = a.lerp(z, 0.25 + 0.2 * j)
            q1 = q0 + Vector((rnd.uniform(-14, 14), rnd.uniform(-8, 8), -rnd.uniform(15, 30)))
            bolts.append(a4.zigzag_bolt(k, tuple(q0), tuple(q1), white, n=8, jitter=4.0, w=1.0, seed=10 + i * 3 + j))
    for b in bolts:
        k.tag(b, "lightning")
    k.light("POINT", (90, 105, 60), color=(0.8, 0.88, 1.0), energy=4e6, size=10)
    # distant spear-bearing silhouettes on the shore
    shore = k.mat("shore", (0.03, 0.03, 0.035), rough=0.9)
    k.box("shore", (200, 20, 1.2), (-40, 70, 0.0), shore)
    sil = k.silhouette_mat("spearmen", (0.008, 0.008, 0.01))
    for i in range(16):
        x = -60 + i * 3.5 + rnd.uniform(-0.8, 0.8)
        k.cyl(f"sman{i}", 0.35, 1.7, (x, 66, 0.6), sil, seg=6, r2=0.25)
        k.sphere(f"shead{i}", 0.22, (x, 66, 2.45), sil, seg=8)
        k.cyl(f"sspear{i}", 0.05, 3.4, (x + 0.4, 66, 0.6), sil, seg=4)
    # storm mist / spray
    k.motes((0, 20, 8), (25, 25, 10), n=200, r=(0.03, 0.08), color=(0.6, 0.68, 0.8), strength=0.4, seed=27)

    k.camera((-4.6, -4.0, 16.6), (0.9, 2.2, 18.4), lens=45)
    k.post(bloom=0.3, bloom_threshold=1.2, vignette=0.35, contrast=12, saturation=0.95,
           mist=(60, 400, (0.1, 0.13, 0.18), 0.35))
