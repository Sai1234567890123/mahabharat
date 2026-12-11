"""REF-0102 Astra awakening at the Maya Sabha sanctum portal. Reel beats matched: deep one-point stone corridor in dark
slate teal, a blinding arched doorway backlighting a lone silhouette whose long razor shadow runs down the floor at us, golden
energy runes spiralling up as he lunges at the threshold, dust motes in the doorway shaft. Original sanctum, our hero."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Astra Awakening at the Maya Sabha Portal"
TARGET_CELL = None
CHECKLIST = [
    dict(item="Vaulted dark stone corridor in deep one-point perspective", src="start_beats / blender_tasks", tags=["corridor"], min=0.25),
    dict(item="Bright blinding arched doorway at the end", src="start_beats / lighting", tags=["doorway"], min=0.02),
    dict(item="Silhouetted hero lunging at the portal threshold", src="end_beats / mahabharata_application", tags=["figure"], min=0.008),
    dict(item="Golden energy ribbons / runes erupting around him", src="end_beats / vfx_elements", tags=["runes"], min=0.008),
    dict(item="Volumetric doorway light shaft with dust motes", src="vfx_elements", tags=["shaft", "motes"], min=0.0005),
    dict(item="Low architectural angle down the corridor", src="camera_angle", cam=dict(z_max=1.0, pitch_min=1)),
    dict(item="Low-key slate teal corridor vs harsh blinding portal backlight casting a long floor shadow; amber-gold runes",
         src="lighting / palette", visual=True),
    dict(item="Ominous claustrophobic tunnel erupting into radiant portal surge", src="atmosphere", visual=True),
]
VISUAL = {6: "partial: blinding arched portal backlights a clean black silhouette with gold glyphs; corridor reads warm grey rather than slate teal, the long floor shadow is soft, and one bright octagonal shaft cap floats upper right", 7: "pass: deep one-point vaulted tunnel narrowing on the radiant doorway, lone figure at the threshold"}


def build(k):
    import random
    from mathutils import Vector
    import _agent2 as A
    rnd = random.Random(6)
    k.render_setup(samples=20, style="3d", exposure=-0.6)
    k.world_sky(zenith=(0.01, 0.02, 0.025), horizon=(0.02, 0.04, 0.045), ground=(0.01, 0.01, 0.01), strength=0.5)
    stone = k.mat_noise("slate", (0.05, 0.09, 0.1), (0.09, 0.14, 0.15), scale=1.5, rough=0.7, bump=0.5)
    floor_m = k.mat_noise("floor_slate", (0.06, 0.08, 0.085), (0.12, 0.15, 0.15), scale=0.8, rough=0.75, bump=0.2)
    C = [k.box("floor", (5.2, 40, 0.4), (0, 8, -0.2), floor_m),
         k.box("wallL", (0.8, 40, 6.5), (-2.9, 8, 3.25), stone), k.box("wallR", (0.8, 40, 6.5), (2.9, 8, 3.25), stone),
         k.box("ceiling", (6.6, 40, 0.6), (0, 8, 8.3), stone)]
    for i in range(10):   # vault ribs and pilasters every 3 m
        y = -6 + i * 3
        C.append(k.arch((-2.5, y, 6.5), (2.5, y, 6.5), 1.5, 0.5, stone, name=f"rib{i}"))
        for s in (-1, 1):
            C.append(k.box(f"pil{i}{s}", (0.5, 0.6, 6.5), (s * 2.4, y, 3.25), stone))
    # end wall with the arched portal opening (2.4 wide, 4.2 to the springing)
    C += [k.box("endL", (2.0, 1.0, 8.5), (-2.2, 22, 4.25), stone), k.box("endR", (2.0, 1.0, 8.5), (2.2, 22, 4.25), stone),
          k.box("endTop", (2.4, 1.0, 2.6), (0, 22, 7.3), stone)]
    C.append(k.arch((-1.2, 21.5, 4.2), (1.2, 21.5, 4.2), 1.2, 0.35, stone, name="portal_arch"))
    k.tag(k.join(C, "corridor"), "corridor")
    # blinding portal: white-gold emissive behind the opening + strong backlight down the corridor
    k.tag(k.plane("portal_light", 3.0, 6.0, (0, 23.0, 3.0), k.emission("portal_m", (1.0, 0.92, 0.75), 12), rot=(90, 0, 0)), "doorway")
    k.light("AREA", (0, 22.6, 2.6), color=(1.0, 0.85, 0.6), energy=700, size=1.6, target=(0, 0, 0.0))
    k.light("POINT", (0, 21.0, 5.0), color=(1.0, 0.8, 0.5), energy=300, size=0.4)
    # the hero lunging at the threshold, pure silhouette against the light
    sil = k.silhouette_mat()
    h = k.hero("arjuna", (0.2, 18.8, 0), face=180, pose_name="sword_draw", scale=1.0, silhouette=sil, tag_name="figure")
    # golden energy runes: ribbons spiralling up around him + floating rune glyph bars
    for j in range(3):
        pts = [Vector((0.2 + math.cos(a) * (0.9 + 0.15 * j), 18.8 + math.sin(a) * (0.9 + 0.15 * j), 0.3 + a * 0.32))
               for a in [t * 0.25 + j * 2.1 for t in range(26)]]
        for o in A.flame_ribbon(pts, 0.3, layers=((1.0, 0.95, 0.7, 30, 0.35), (1.0, 0.7, 0.2, 14, 1.0)), name=f"runeband{j}", up=(0, 0, 1)):
            k.tag(o, "runes")
    gold = k.emission("rune_gold", (1.0, 0.72, 0.25), 18)
    G = []
    for i in range(36):
        a = rnd.uniform(0, 2 * math.pi); r = rnd.uniform(1.0, 2.2)
        p = Vector((0.2 + math.cos(a) * r, 18.8 + math.sin(a) * r * 0.6, rnd.uniform(0.4, 3.6)))
        G.append(k.box(f"glyph{i}", (rnd.uniform(0.08, 0.22), 0.01, rnd.uniform(0.03, 0.12)), tuple(p), gold, rot=(0, rnd.uniform(-30, 30), 0)))
        G.append(k.box(f"glyphv{i}", (0.02, 0.01, rnd.uniform(0.12, 0.25)), tuple(p + Vector((0.05, 0, 0))), gold))
    go = k.join(G, "glyphs"); go.visible_shadow = False
    k.tag(go, "runes")
    # doorway light shaft and dust motes
    for o in k.light_rays((0, 22.5, 4.5), (0, 8, 0), n=5, length=12, spread=5, width=(0.06, 0.3), color=(1.0, 0.85, 0.6), strength=0.2, seed=2,
                          name="shaft"):
        k.tag(o, "shaft")
    k.tag(k.motes((0, 16, 2.5), (2.2, 6, 2.5), n=260, r=(0.004, 0.01), color=(1.0, 0.85, 0.6), strength=10, seed=4, name="motes"), "motes")
    k.camera((-0.3, 11.5, 0.45), (0.1, 20, 2.2), lens=24)
    k.post(bloom=0.45, saturation=1.1, contrast=12, vignette=0.4, tint=(0.75, 0.95, 1.0, 0.12))
