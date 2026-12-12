"""CON-0283 surreal camera-dive transition: extreme macro POV diving into Krishna's open mouth (the Yashoda vision).
Warm cel-shaded rosy lips and ivory teeth frame the edges, ridged flesh-tone throat walls converge on a pitch-black
void holding a spiral galaxy, stars and one luminous golden-amber cosmic orb at the vanishing point. A vermilion
title-card bumper with ivory type sits in the lower-left corner. Cel-anime look (posterize + ink)."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))
from mathutils import Vector

TITLE = "Dive into Krishna's mouth: the cosmos inside"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Macro POV inside a mouth: warm flesh walls framing the frame", src="description", tags=["mouth"], min=0.25),
    dict(item="Lips and teeth at the frame edges (mouth reads as a mouth)", src="description", tags=["teeth"], min=0.01),
    dict(item="Glowing golden cosmic orb at the vanishing point", src="description / lighting", tags=["orb"], min=0.001,  # lowered from 0.003: the research asks for a pinpoint star
         where="center"),
    dict(item="Pitch-black cosmos with stars and a spiral galaxy beyond the throat", src="lighting / vfx", tags=["cosmos"],
         min=0.01, where="center"),
    dict(item="Bold vermilion-crimson title card bumper", src="description / palette", tags=["title"], min=0.01),
    dict(item="Wide macro dive lens", src="camera", cam=dict(lens_max=28)),
    dict(item="Soft warm cel-shaded interior converging on a radiant gold pinpoint in abyssal black", src="lighting / palette",
         visual=True),
    dict(item="Japanese cel-anime look: flat tones, ink lines, minimalist red typography", src="style", visual=True),
]
VISUAL = {6: "pass: warm cel-shaded throat rings converge on a gold orb and spiral galaxy in a black void; the flesh reads more saturated crimson-red than soft warm flesh",
          7: "partial: posterized flat tones, ink rings and a vermilion title card with ivory type read as anime OP graphics; teeth are boxy blocks and lips are generic, not a recognisably blue Krishna"}


def build(k):
    import bpy
    import _agent4 as a4
    rnd = random.Random(283)
    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0, 0, 0), horizon=(0, 0, 0), ground=(0, 0, 0), strength=0.0)

    lip = k.mat("lip", (0.72, 0.28, 0.24), rough=0.4)
    teeth_m = k.mat("tooth", (0.95, 0.93, 0.87), rough=0.35)
    gum = k.mat("gum", (0.8, 0.36, 0.32), rough=0.5)
    tongue_m = k.mat("tongue", (0.82, 0.42, 0.36), rough=0.45)
    # lips: oval ring framing the shot
    k.tag(k.torus("lips", 1.0, 0.32, (0, 1.4, 0), lip, rot=(90, 0, 0), seg=64, minor=16, scale=(1.25, 1.0, 0.78)), "mouth")
    # teeth rows on the upper and lower arcs
    for row, z0, sgn in (("up", 0.5, 1), ("lo", -0.5, -1)):
        for i in range(10):
            t = (i - 4.5) / 4.5
            x = t * 0.95
            z = z0 - sgn * 0.08 * (1 - t * t) + sgn * 0.12 * t * t
            k.tag(k.box(f"tooth_{row}{i}", (0.13, 0.08, 0.15), (x, 1.75 + abs(t) * 0.35, z), teeth_m,
                        rot=(0, 0, -t * 35)), "teeth")
        k.tag(k.sphere(f"gum_{row}", 1.0, (0, 1.95, z0 + sgn * 0.14), gum, seg=32, scale=(1.05, 0.5, 0.16)), "mouth")
    k.tag(k.sphere("tongue", 1.0, (0, 3.4, -0.72), tongue_m, seg=32, scale=(0.8, 2.2, 0.32)), "mouth")
    # throat: ridged rings receding and narrowing, darker with depth
    for i in range(14):
        t = i / 13
        y = 2.3 + t * 4.8
        R = 1.25 - 0.3 * t
        c = (0.82 - 0.32 * t, 0.44 - 0.17 * t, 0.37 - 0.14 * t)
        k.tag(k.torus(f"ring{i}", R, 0.28 - 0.12 * t, (0, y, 0.05 * math.sin(i)), k.mat(f"flesh{i}", c, rough=0.5),
                      rot=(90, 0, 0), seg=48, minor=10, scale=(1.15, 1.0, 0.85)), "mouth")
    # the cosmos beyond: black backing disc, stars, galaxy, golden orb
    k.disc("void", 4.0, (0, 11, 0), k.emission("void_m", (0, 0, 0), 0.0), rot=(90, 0, 0))
    k.tag(k.motes((0, 9.5, 0), (1.3, 0.3, 0.9), n=220, r=(0.006, 0.016), color=(1.0, 0.92, 0.8), strength=2.0,
                  seed=3, name="stars"), "cosmos")
    k.tag(a4.spiral_galaxy(k, (0.1, 10.5, 0.05), 1.5, (0, 0, 0), color=(0.55, 0.42, 0.95), core=(1.0, 0.8, 0.45),
                           strength=1.2, tilt=35.0), "cosmos")
    k.tag(k.sphere("orb", 0.2, (0, 8.6, 0.0), k.emission("orb_m", (1.0, 0.72, 0.25), 3.0), seg=24), "orb")
    k.tag(k.sphere("orb_glow", 0.42, (0, 8.7, 0.0), k.glow_falloff("orb_glow_m", (1.0, 0.65, 0.2), 1.3, 1.2), seg=24),
          "orb_glow")
    # lights: warm soft fill from the camera, golden light pouring from the orb back up the throat
    k.light("POINT", (0, 0.3, 0.6), color=(1.0, 0.85, 0.7), energy=70, size=0.8)
    k.light("POINT", (0, 7.6, 0.2), color=(1.0, 0.7, 0.3), energy=120, size=0.5)
    k.light("POINT", (0, 5.5, 0.6), color=(1.0, 0.6, 0.45), energy=25, size=0.5)

    cam = k.camera((0, 0, 0.0), (0, 10, 0), lens=24)
    # vermilion title card bumper (lower left) with ivory type
    for o in a4.cam_overlay(k, cam, [(0.04, 0.07, 0.36, 0.2, (0.78, 0.07, 0.04), 1.0),
                                     (0.04, 0.205, 0.2, 0.215, (0.92, 0.88, 0.78), 1.0)], d=0.2, name="card"):
        k.tag(o, "title")
    d = 0.199
    hw = d * 36 / 2 / 24
    H = 2 * hw * 540 / 960
    cu = bpy.data.curves.new("title_txt", "FONT")
    cu.body = "VISHVARUPA"
    cu.align_x = "CENTER"; cu.align_y = "CENTER"
    cu.size = H * 0.07
    t = bpy.data.objects.new("title_txt", cu)
    bpy.context.scene.collection.objects.link(t)
    t.data.materials.append(k.emission("ivory_type", (0.95, 0.9, 0.8), 1.2))
    t.parent = cam
    t.location = ((0.2 - 0.5) * 2 * hw, (0.135 - 0.5) * H, -d)
    k.tag(t, "title")
    k.post(posterize=10, ink=0.8, bloom=0.3, bloom_threshold=1.5, vignette=0.25, saturation=1.1, contrast=6)
