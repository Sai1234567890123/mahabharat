"""CON-0004 Aerial Agneyastra Descent (Kurukshetra, Karna vs Arjuna)."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Aerial Agneyastra Descent"
CHECKLIST = [
    dict(item="Plunging fiery celestial arrow (Agneyastra)", src="description / assets", tags=["astra"], min=0.004),
    dict(item="Heavy thermal trail behind the astra", src="description", tags=["trail"], min=0.03),
    dict(item="Dark storm clouds the astra tears through", src="description / assets", tags=["storm"], min=0.15),
    dict(item="Kurukshetra battlefield below (obscured silhouettes)", src="description / animation", tags=["army"], min=0.004),
    dict(item="Steep low-to-high camera looking up", src="camera", cam=dict(z_max=3.0, pitch_min=18)),
    dict(item="Fiery amber backlight with teal/cyan complementary rim", src="lighting / style", visual=True),
    dict(item="2D spark streaks", src="vfx", tags=["sparks"], min=0.003),
    dict(item="Volumetric smoke", src="vfx", tags=["smoke"], min=0.02),
]
TARGET_CELL = (0, 5)
VISUAL = {5: "partial: strong amber fire glow and a cool teal storm rim on the left clouds; clouds read as soft puffs, not a dark storm wall"}
# Preview 3 (35.4 vs target cell, 4/7 auto): astra 0.002, trail 0.014, sparks 0.000 failed on size only. After it the
# trail ribbons were turned to face the camera and widened, the astra and sparks enlarged, the fire core shrunk.
# Those last changes are NOT previewed (3-preview budget).


def build(k):
    import _agent1 as a1
    from mathutils import Vector
    k.render_setup(samples=20, style="photoreal", exposure=0.0)
    # night-storm sky: near black zenith, violet-teal horizon
    k.world_sky(zenith=(0.005, 0.006, 0.012), horizon=(0.06, 0.05, 0.1), ground=(0.02, 0.015, 0.015), strength=1.0)
    k.ground(c1=(0.06, 0.04, 0.03), c2=(0.12, 0.08, 0.05), scale=0.5)
    head = Vector((2.0, 30.0, 15.0))
    tail = Vector((34.0, 75.0, 62.0))
    d = (head - tail).normalized()
    # astra: glowing shaft + white-hot head
    core = k.emission("astra_core", (1.0, 0.85, 0.55), 60.0)
    a = k.arrow(head - d * 7, head, r=0.25, m=core, head_m=k.emission("astra_tip", (1.0, 0.95, 0.85), 120.0), name="astra")
    k.tag(a, "astra")
    k.tag(k.sphere("astra_flare", 1.6, head, k.glow_falloff("astra_flare_m", (1.0, 0.7, 0.3), 40.0, 1.5), seg=16), "astra")
    # thermal trail: nested tapered ribbons (white core -> amber -> red) + soft glow tube
    pts = [head - d * 5 + (tail - head) * t for t in (0.0, 0.2, 0.45, 0.7, 1.0)]
    for i, (w, col, st) in enumerate([(1.0, (1.0, 0.9, 0.7), 40.0), (3.5, (1.0, 0.55, 0.15), 18.0), (8.0, (0.9, 0.25, 0.05), 6.0)]):
        widths = [w * f for f in (0.3, 0.8, 1.0, 1.2, 1.4)]
        r = k.ribbon(f"trail{i}", pts, widths, k.glow_falloff(f"trail_m{i}", col, st, 1.2), up=(0.3, 0.8, 0.5))
        r.visible_shadow = False
        k.tag(r, "trail")
    glow = k.cyl("trail_glow", 6.0, (tail - head).length, (0, 0, 0), k.glow_falloff("trail_glow_m", (1.0, 0.4, 0.1), 3.0, 2.0),
                 seg=24, r2=1.0)
    glow.location = tail                         # cyl grows +Z from its base: base at the tail, thin end at the head
    glow.rotation_euler = (head - tail).to_track_quat("Z", "Y").to_euler()
    glow.visible_shadow = False                  # untagged on purpose: a tagged wrapper hides the astra in the ID pass
    # lights: the astra throws amber light down; teal storm flash from the left
    k.light("POINT", tuple(head), color=(1.0, 0.55, 0.2), energy=4.0e5, size=3.0)
    k.light("POINT", tuple(head + (tail - head) * 0.35), color=(1.0, 0.45, 0.12), energy=6.0e5, size=6.0)
    k.light("AREA", (-60, 60, 40), color=(0.2, 0.65, 1.0), energy=1.2e6, size=30, target=(0, 40, 30))
    # storm clouds: dark billowing volume masses around the hole the astra tears
    clouds = k.cloud_blobs((5, 68, 38), (55, 10, 16), 34, r=(7, 14), color=(0.1, 0.07, 0.1), density=0.5, seed=4, name="storm")
    inner = k.sphere("cloud_fire", 10, tuple(head + (tail - head) * 0.55), k.glow_falloff("cloud_fire_m", (1.0, 0.38, 0.08), 7.0, 2.0),
                     seg=24, scale=(1.6, 1, 1))
    inner.visible_shadow = False
    for c in clouds:
        k.tag(c, "storm")
    # volumetric smoke low over the battlefield, lit amber
    smoke = k.cloud_blobs((0, 24, 3), (24, 6, 2), 14, r=(3, 6), color=(0.35, 0.25, 0.2), density=0.6, seed=6, name="smoke")
    for c in smoke:
        k.tag(c, "smoke")
    # obscured army silhouettes on the horizon looking up
    sil = k.silhouette_mat("army_sil")
    k.soldier_line(-12, 14, 14, 18, kind="krk_kaurava_soldier", m=sil, seed=1, jitter=1.5, tag_name="army")
    k.tag(k.kit("krk_war_elephant", (-8, 20, 0), face=30, m=sil), "army")
    k.tag(k.kit("krk_rank_chariot", (9, 18, 0), face=-20, m=sil), "army")
    # spark streaks shed by the astra
    sp = a1.embers(k, tuple(head + (tail - head) * 0.15), (6, 6, 6), n=180, color=(1.0, 0.7, 0.3), strength=25.0, seed=8,
                   name="sparks", length=(1.0, 2.5), width=(0.12, 0.25), dir=tuple(-d), up=(0.1, 0.9, 0.4))
    k.tag(sp, "sparks")
    k.camera((-2.0, -4.0, 1.0), (3.0, 40.0, 20.0), lens=24)
    k.post(bloom=0.9, bloom_threshold=0.8, vignette=0.4, contrast=12, saturation=1.15)
