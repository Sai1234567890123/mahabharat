"""CON-0156 Hoysala soapstone Krishna sculpture, makara-torana archways, and palace/temple relief detailing.
Real-world photorealistic Hoysala chloritic schist temple architecture: polished dark charcoal soapstone Venugopala
(flute-playing Krishna) idol framed inside an ornate makara-torana arch & lathe-turned pillars with sandstone surround."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Hoysala Soapstone Venugopala Krishna and Makara-Torana"
TARGET_CELL = None
# idol min 0.022: a slim standing idol framed with its full makara-torana, pedestal and floor in 16:9 covers ~2.5-3 %
# ground min 0.04: the eye-level camera sees only the floor strip in front of the shrine
CHECKLIST = [
    dict(item="Polished charcoal soapstone Venugopala Krishna idol with flute", src="original_shot_description / lighting_plan", tags=["idol"], min=0.022, where="center"),
    dict(item="Intricately carved makara-torana archway and lathe-turned soapstone pillars", src="original_shot_description / camera_plan", tags=["torana"], min=0.12),
    dict(item="Warm sandstone temple frieze walls and carved ceiling surround", src="lighting_plan / style", tags=["temple"], min=0.14),
    dict(item="Polished temple stone floor with warm bounced highlights", src="style palette", tags=["ground"], min=0.04, where="lower_third"),
    dict(item="Eye-level full frontal medium architectural sculpture framing", src="original_shot_description / camera_plan", cam=dict(lens_min=30, z_min=1.2, z_max=1.9, pitch_min=-5, pitch_max=6)),
    dict(item="Soft specular sheen on polished black soapstone vs warm golden-ochre sandstone surround", src="lighting_plan / style", visual=True),
]
VISUAL = {
    5: "partial: warm golden bounce now grazes deep frieze-banded taupe walls (no flat walls) and the lathe-turned pillars and makara-torana frame a velvet-black sanctum, but the polished soapstone idol is too dark: it reads only as a faint silhouette with weak sheen, the torana crown is dim at the top edge, and the frame is monochrome sepia with no cool interior note",
}


def build(k):
    import bpy
    import _agent1 as a1
    k.render_setup(samples=20, style="photoreal", exposure=0.35)
    # interior: cool, low ambient through the mandapa; no direct sun on the carvings
    k.world_sky(zenith=(0.1, 0.13, 0.2), horizon=(0.16, 0.17, 0.2), ground=(0.05, 0.045, 0.04), strength=0.35)

    fl_m = k.mat_noise("temple_floor", (0.06, 0.05, 0.04), (0.13, 0.11, 0.08), scale=0.8, rough=0.3, bump=0.1)
    k.tag(k.plane("temple_floor", 30, 30, (0, 4, 0.0), fl_m), "ground")

    # warm grey-taupe carved surround: frieze-banded wall blocks, lintel and ceiling slab
    sand = k.mat_noise("hoysala_stone", (0.15, 0.11, 0.075), (0.25, 0.19, 0.12), scale=2.0, rough=0.75, bump=0.5)
    relief = k.mat_noise("hoysala_relief", (0.2, 0.15, 0.1), (0.3, 0.23, 0.15), scale=6.0, rough=0.7, bump=0.6)
    dark_recess = k.mat("velvet_recess", (0.03, 0.024, 0.018), rough=0.9)
    TM = [k.box("wall_back", (12.0, 0.5, 6.0), (0.0, 2.6, 3.0), dark_recess)]
    for sx in (-1, 1):
        TM.append(a1.frieze_wall(k, sx * 3.05, 3.1, 0.9, 0.0, 4.2, sand, relief, name=f"frieze{sx}", seed=156 + sx))
    TM.append(a1.frieze_wall(k, 0.0, 9.2, 0.7, 4.2, 5.1, sand, relief, name="lintel_frieze", seed=7))
    TM.append(k.box("ceiling", (12.0, 4.0, 0.4), (0.0, 1.0, 5.3), sand))
    for o in TM:
        k.tag(o, "temple")

    soap = k.mat_noise("soapstone_schist", (0.03, 0.032, 0.035), (0.07, 0.072, 0.078), scale=3.0, rough=0.28, bump=0.2)
    soap_hi = k.mat("soapstone_polished", (0.016, 0.016, 0.018), rough=0.32, spec=0.5)

    # lathe-turned pillars, stepped pedestal and makara-torana arch over the idol
    TR = [k.box("idol_pedestal", (1.4, 0.9, 0.4), (0.0, 1.55, 0.25), soap),
          k.box("idol_pedestal_lip", (1.6, 1.05, 0.1), (0.0, 1.55, 0.5), soap),
          k.box("idol_pedestal_foot", (1.7, 1.1, 0.06), (0.0, 1.55, 0.03), soap)]
    for sx in (-1, 1):
        TR.append(a1.lathe_pillar(k, (sx * 1.2, 1.2, 0.0), 2.95, 0.19, soap, name=f"lathe{sx}"))
    TR.append(k.arch((-1.2, 1.15, 2.95), (1.2, 1.15, 2.95), rise=0.45, thick=0.2, m=soap, name="makara_arch", pointed=0.6))
    TR.append(k.arch((-1.0, 1.08, 2.95), (1.0, 1.08, 2.95), rise=0.32, thick=0.07, m=soap_hi, name="inner_scroll", pointed=0.6))
    for i in range(13):                                   # foliate scroll bosses along the arch
        t = i / 12.0
        x = -1.2 + 2.4 * t
        zz = 2.95 + 0.45 * (1 - (2 * t - 1) ** 2) + 0.14
        TR.append(k.sphere(f"torana_leaf{i}", 0.07, (x, 1.05, zz), soap, seg=10, scale=(1, 0.6, 1.4)))
    TR.append(k.sphere("kirtimukha", 0.16, (0.0, 1.0, 3.4), soap, seg=16, scale=(1.3, 0.7, 1.0)))
    for sx in (-1, 1):                                    # makara heads at the springers, snouts curling outward
        TR.append(k.sphere(f"makara_head{sx}", 0.15, (sx * 1.18, 1.0, 3.07), soap, seg=14, scale=(1.4, 0.8, 0.9)))
        TR.append(k.cyl(f"makara_snout{sx}", 0.06, 0.3, (sx * 1.33, 1.0, 3.05), soap, seg=10, r2=0.02, rot=(0, sx * 70, 0)))
    for o in TR:
        k.tag(o, "torana")

    # Venugopala idol: dark polished soapstone, flute raised (no separate stone texture on the rig: silhouette mat)
    h = k.hero("krishna", (0.0, 1.6, 0.55), face=0, pose_name="stand", scale=1.15, silhouette=soap_hi, tag_name="idol")
    a1.flute_pose(h)
    bpy.context.view_layer.update()
    fo = a1.flute(k, h, soap_hi)
    if fo is not None:
        k.tag(fo, "idol")

    # lighting: soft cool top fill on the idol, warm golden bounce grazing the friezes from the floor,
    # warm rims from inside the shrine to draw the polished idol out of the black recess
    k.light("SPOT", (0.0, -2.8, 4.2), color=(0.78, 0.86, 1.0), energy=420, size=1.2, target=(0, 1.4, 2.0), spot=40).visible_camera = False
    for sx in (-1, 1):
        g = k.light("AREA", (sx * 1.25, -0.4, 0.15), color=(1.0, 0.68, 0.32), energy=90, size=0.6, target=(sx * 3.0, 0.9, 2.8))
        g.visible_camera = False
        r = k.light("SPOT", (sx * 0.9, 2.3, 3.1), color=(1.0, 0.75, 0.42), energy=120, size=0.2, target=(0, 1.5, 1.6), spot=28)
        r.visible_camera = False
    lamp = k.light("POINT", (0.0, 0.85, 0.62), color=(1.0, 0.6, 0.25), energy=10, size=0.08)
    lamp.visible_camera = False

    k.camera((0.0, -5.3, 1.35), (0.0, 1.5, 1.53), lens=32)
    k.post(mist=(12, 40, (0.05, 0.045, 0.04), 0.1), bloom=0.25, contrast=10, saturation=1.0, vignette=0.3)
