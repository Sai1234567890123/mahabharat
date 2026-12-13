"""CON-0051 Infantry Guard Chest-Strap Silhouette: sleeveless crossed leather/bronze strap harness and bracers
preserving terracotta skin & muscle readability across instanced foot soldier LODs. 3D Lookdev."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Infantry Guard Chest-Strap Silhouette"
CHECKLIST = [
    dict(item="Lead infantry guard displaying matte terracotta skin & muscle readability", src="description / lighting", tags=["guard"], min=0.07, where="center"),
    dict(item="Sleeveless crossed leather/bronze chest-strap harness & bracers", src="description / assets", tags=["harness"], min=0.025, where="center"),
    dict(item="Instanced foot soldier crowd LODs behind lead guard", src="camera / assets", tags=["crowd"], min=0.04),
    dict(item="Dark studio ground grounding the infantry lineup", src="set", tags=["ground"], min=0.08, where="bottom"),
    dict(item="Medium look-dev inspection camera", src="camera", cam=dict(lens_min=32, lens_max=55)),
    dict(item="Soft directional overhead studio key on terracotta skin & bronze", src="lighting", visual=True),
]
TARGET_CELL = None
VISUAL = {
    5: "pass: soft overhead key models the lead guard's terracotta skin, crossed straps, verdigris bronze medallion and green bracers on a dark grey look-dev floor and wall; the crowd LODs behind read as flat salmon silhouettes with little bronze detail",
}


def build(k):
    import _agent1 as a1
    k.render_setup(samples=20, style="3d", exposure=0.0)
    k.world_sky(zenith=(0.04, 0.045, 0.055), horizon=(0.10, 0.10, 0.12), ground=(0.03, 0.03, 0.035), strength=0.65)
    import _w19_A as w
    k.ground(c1=(0.03, 0.03, 0.033), c2=(0.055, 0.055, 0.06), scale=0.6, rough=0.85)
    # dark grey look-dev backdrop behind the lineup (was a black void)
    k.plane("lookdev_wall", 40, 14, (0, 9.0, 7.0), k.mat_noise("lookdev_wall", (0.08, 0.08, 0.085), (0.12, 0.12, 0.125),
            scale=2.0, rough=0.9, bump=0.02), rot=(90, 0, 0))

    terra_m = k.mat_noise("infantry_terra", (0.44, 0.17, 0.11), (0.54, 0.22, 0.14), scale=6.0, rough=0.65, bump=0.25)
    leather_m = k.mat_noise("strap_leather", (0.14, 0.08, 0.04), (0.24, 0.14, 0.08), scale=8.0, rough=0.72, bump=0.35)
    bronze_m = a1.bronze_verdigris_mat(k, "guard_bronze")
    cloth_m = k.mat("guard_kilt", (0.36, 0.06, 0.06), rough=0.78)

    # Lead infantry guard hero with sleeveless crossed chest-strap harness & bracers
    k.hero("arjuna", (0.0, 0.0, 0.0), face=8, pose_name="stand", silhouette=terra_m, tag_name="guard")
    k.tag(a1.chest_strap_harness(k, (0.0, 0.0, 0.0), leather_m, bronze_m, cloth_m, face=8, scale=1.02, name="lead_harness"), "harness")

    # Instanced infantry soldier LODs behind
    k.soldier_line(-2.8, 2.8, 2.6, 5, kind="krk_kaurava_soldier", m=terra_m, seed=51, face=0, jitter=0.25, scale=0.98, tag_name="crowd")
    k.soldier_line(-4.2, 4.2, 5.2, 7, kind="krk_kaurava_soldier_b", m=leather_m, seed=52, face=0, jitter=0.35, scale=0.98, tag_name="crowd")

    # Soft directional overhead studio key + cool edge rim
    k.light("AREA", (0.2, -1.8, 3.8), color=(1.0, 0.95, 0.88), energy=550, size=2.4, target=(0.0, 0.5, 1.2))
    k.light("AREA", (-2.2, 2.0, 2.5), color=(0.65, 0.78, 0.95), energy=350, size=2.0, target=(0.0, 0.0, 1.2))
    k.light("AREA", (2.2, 2.0, 2.5), color=(1.0, 0.78, 0.55), energy=320, size=2.0, target=(0.0, 0.0, 1.2))

    k.light("SPOT", (0.0, 2.0, 6.0), color=(0.8, 0.82, 0.9), energy=4000, size=0.5, target=(0.0, 9.0, 2.5), spot=70, blend=1.0)
    k.camera((0.18, -4.1, 1.1), (0.0, 1.0, 1.05), lens=42)
    k.post(bloom=0.3, vignette=0.35, contrast=9)
