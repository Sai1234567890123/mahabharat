"""CON-0066 Submerged Caustic God-Ray Reveal: steep upward low underwater angle beneath rippling river surface pierced
by overhead caustic sunbeams and bubble particles as a warrior rises from the depths. 2D Anime / Cel-Shaded Sakuga."""
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Submerged Caustic God-Ray Reveal"
CHECKLIST = [
    dict(item="Rising warrior ascending toward the sunlit water surface", src="description / animation", tags=["warrior"], min=0.025, where="center"),
    dict(item="Rippling underwater river surface plane overhead", src="description / assets", tags=["surface"], min=0.08, where="top"),
    dict(item="Overhead caustic sunbeams piercing down into the depths", src="description / lighting", tags=["rays"], min=0.08),
    dict(item="Rising underwater bubble particles around the warrior", src="vfx", tags=["bubbles"], min=0.002),
    dict(item="Dark riverbed rocks grounding the lower frame", src="description", tags=["seabed"], min=0.04, where="bottom"),
    dict(item="Steep underwater low-angle camera", src="camera", cam=dict(lens_max=34, z_max=1.2, pitch_min=20)),
    dict(item="Teal-emerald submerged depth pierced by bright Voronoi-style caustic rays", src="lighting / style", visual=True),
]
TARGET_CELL = None
VISUAL = {
    6: 'pass: bright teal ceiling webbed with Voronoi caustics, soft cyan light shafts fanning down through the water, bubbles rising round a calm warrior lit cool from below, dark slate boulders closing the lower corners and the far surface fading into deep teal; warrior pose is a plain levitate, not a dynamic rise',
}
# a3 redo (14 Dec): surface plane made huge so it fades into teal mist (no hard edge), shafts rebuilt as soft-edged
# camera-facing beams (_agent3.soft_shaft) that fade with depth, steeper camera, levitating warrior with a cool key on
# his face, curved kelp at the frame edges, distant rock ridges under the haze.
# a4 redo (14 Dec): Voronoi caustic emission ceiling (_agent4.caustic_mat), cone rays replaced by flat translucent
# ribbons, displaced boulders and kelp. A volume + gobo attempt rendered murky and was dropped.
# a2 fix pass (13 Dec): crashed before (mat_noise spec=).


def build(k):
    import _agent1 as a1
    import _agent3 as a3
    import _agent4 as a4
    k.render_setup(samples=20, style="anime", exposure=0.0)
    k.world_sky(zenith=(0.03, 0.20, 0.24), horizon=(0.01, 0.08, 0.11), ground=(0.004, 0.02, 0.03), strength=0.8)
    k.sun(azimuth=30, elevation=72, color=(0.6, 1.0, 0.92), strength=2.2, angle=3.0)  # overhead sun through the surface
    cam = (0.0, -3.0, 0.45)

    # dark slate riverbed: displaced boulders framing the lower corners, silt floor, far ridges in the haze
    rock_m = k.mat_noise("seabed_rock", (0.01, 0.035, 0.05), (0.035, 0.09, 0.11), scale=3.0, rough=0.85, bump=0.8)
    silt_m = k.mat_noise("seabed_silt", (0.02, 0.07, 0.08), (0.05, 0.14, 0.15), scale=1.5, rough=0.9, bump=0.4)
    k.tag(k.plane("seabed_floor", 120, 120, (0, 30, 0), silt_m), "seabed")
    for i, (rx, ry, sz) in enumerate(((-3.0, 1.2, (2.2, 1.6, 2.1)), (3.3, 1.8, (2.1, 1.7, 2.3)), (-1.6, 6.5, (1.4, 1.2, 0.9)),
                                      (2.0, 8.5, (1.6, 1.2, 1.1)), (-6.0, 8.0, (2.6, 2.2, 3.0)), (6.5, 9.0, (2.8, 2.2, 3.4)),
                                      (-12, 22, (6.0, 4.0, 6.5)), (11, 24, (7.0, 4.0, 7.5)), (0, 30, (9.0, 4.0, 5.0)))):
        k.tag(a1.boulder(k, (rx, ry, 0.0), sz, rock_m, seed=660 + i, name=f"bed_rock{i}"), "seabed")
    weed_m = k.mat("kelp_m", (0.02, 0.16, 0.11), rough=0.7)
    rnd = random.Random(66)
    for j in range(8):
        x = rnd.choice((-1, 1)) * rnd.uniform(2.6, 6.5)
        y = rnd.uniform(2.0, 8.0)
        h = rnd.uniform(1.2, 2.4)
        sw = rnd.uniform(0.3, 0.7)
        k.ribbon(f"kelp{j}", [(x, y, 0), (x + sw, y, h * 0.3), (x - sw * 0.6, y, h * 0.65), (x + sw * 0.8, y, h)],
                 [0.22, 0.2, 0.14, 0.03], weed_m, up=(0, 1, 0))

    # the water surface overhead: teal ceiling webbed with bright Voronoi caustics; its glow fades with distance
    # (shader, not compositor mist: mist through the see-through shafts made them dark spikes). Near part tagged.
    cmat = a4.caustic_mat("caustic_surface", deep=(0.10, 0.50, 0.52), line=(0.85, 1.0, 0.92), strength=1.6, scale=1.7, width=0.06)
    nt = cmat.node_tree
    em = next(n for n in nt.nodes if n.type == "EMISSION")
    cd = nt.nodes.new("ShaderNodeCameraData")
    mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = 10.0; mr.inputs["From Max"].default_value = 40.0
    mr.inputs["To Min"].default_value = 1.6; mr.inputs["To Max"].default_value = 0.08
    nt.links.new(cd.outputs["View Distance"], mr.inputs["Value"]); nt.links.new(mr.outputs["Result"], em.inputs["Strength"])
    surf = k.plane("water_surface", 60, 40, (0, 5, 8.6), cmat)
    far = k.plane("water_surface_far", 140, 90, (0, 70, 8.6), cmat)
    for o in (surf, far):
        o.visible_shadow = False
    k.tag(surf, "surface")

    # caustic shafts: soft-edged beams that start at the surface and fade with depth (parallel to the sun)
    for j, (x, y, w) in enumerate(((-3.0, 6.0, 0.9), (-1.4, 9.0, 0.6), (-0.4, 5.0, 1.1), (1.2, 7.5, 0.7), (2.6, 5.5, 1.0),
                                   (4.0, 9.5, 0.8), (-4.8, 10.0, 0.9), (0.4, 11.5, 0.6), (5.4, 6.5, 0.9), (-2.2, 4.0, 0.8),
                                   (1.8, 3.6, 0.7))):
        r = a3.soft_shaft(k, f"caustic_ray{j}", (x, y, 8.5), (x - 1.0, y - 1.7, 0.2), w * 0.35, w * 1.4, color=(0.6, 1.0, 0.9),
                          strength=1.2, alpha=0.6, cam=cam, fade_top=0.05, fade_end=1.05, add=True)
        k.tag(r, "rays")

    # the warrior rising from the depths toward the light, calm, arms lifting
    k.hero("arjuna", (0.0, 1.7, 1.6), face=0, pose_name="levitate", tag_name="warrior")

    # small rising bubbles: a column above the warrior plus a loose cloud
    k.tag(k.motes((0.0, 1.9, 4.2), (0.8, 0.8, 2.4), n=90, r=(0.015, 0.04), color=(0.8, 1.0, 0.96), strength=2.2,
                  seed=66, name="water_bubbles"), "bubbles")
    k.tag(k.motes((0.0, 3.5, 3.0), (3.5, 2.5, 3.0), n=80, r=(0.012, 0.03), color=(0.75, 1.0, 0.96), strength=2.0,
                  seed=67, name="water_bubbles2"), "bubbles")

    sp = k.light("SPOT", (0.0, 2.0, 8.0), color=(0.55, 0.96, 0.88), energy=3000, size=1.0, target=(0.0, 2.3, 2.2), spot=30)
    key = k.light("SPOT", (0.8, -0.6, 2.2), color=(0.55, 1.0, 0.92), energy=450, size=0.6, target=(0.0, 1.7, 3.3), spot=25)
    fill = k.light("AREA", (0.0, -1.0, 1.0), color=(0.05, 0.30, 0.38), energy=180, size=4.0, target=(0.0, 2.6, 2.5))
    for L in (sp, key, fill):
        L.visible_camera = False
    k.camera(cam, (0.0, 4.5, 4.9), lens=27)
    k.post(mist=(14, 40, (0.03, 0.22, 0.27), 0.35), bloom=0.35, bloom_threshold=0.9, posterize=12, ink=0.8, vignette=0.35)
