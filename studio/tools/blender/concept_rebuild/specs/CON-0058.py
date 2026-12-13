"""CON-0058 45-Degree Canopy Sunbeam Dvaita Clearing: ancient mossy banyan grove framed by dark foreground fern
silhouettes while a crisp 45-degree golden sunbeam illuminates a kneeling hero and clay Drona shrine. 2D Anime."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "45° Canopy Sunbeam Dvaita Clearing"
CHECKLIST = [
    dict(item="Ancient mossy banyan tree with hanging aerial roots", src="description / assets", tags=["banyan"], min=0.14),
    dict(item="Dark foreground fern silhouettes framing the clearing", src="description / assets", tags=["ferns"], min=0.04, where="edges"),
    dict(item="Kneeling hero before mossy clay Drona shrine in sunbeam", src="description", tags=["hero"], min=0.02),
    dict(item="45-degree diagonal golden sunbeam & dust motes", src="lighting / assets", tags=["sunbeam"], min=0.08),
    dict(item="Wide multiplane clearing camera", src="camera", cam=dict(lens_max=34)),
    dict(item="Strong diagonal canopy gobo spotlight in mossy green-gold anime palette", src="lighting / style", visual=True),
]
TARGET_CELL = None
VISUAL = {5: "partial: a strong 45-degree golden shaft falls on the kneeling hero beside the clay Drona idol in a mossy green-gold grove; the shaft posterizes to flat khaki with a visible cut end, and the hero sits small and half in shadow"}


def build(k):
    import _agent1 as a1
    k.render_setup(samples=20, style="painterly", exposure=0.2)
    k.world_sky(zenith=(0.04, 0.09, 0.05), horizon=(0.28, 0.38, 0.13), ground=(0.03, 0.05, 0.025), strength=0.7)
    k.ground(c1=(0.05, 0.09, 0.035), c2=(0.13, 0.2, 0.06), scale=0.5, rough=0.88)

    # ancient mossy banyan grove: hero tree with aerial roots, two more trunks fading back for multiplane depth
    bark = k.mat_noise("banyan_moss_bark", (0.09, 0.11, 0.05), (0.2, 0.25, 0.1), scale=3.5, rough=0.9, bump=0.65)
    leaf = k.mat("banyan_canopy_leaf", (0.07, 0.17, 0.05), rough=0.82)
    tr, ca = k.tree((2.4, 10.5, 0.0), h=11.0, trunk_r=1.35, canopy_r=6.0, bark=bark, leaf=leaf, seed=58, roots=34, name="dvaita_banyan")
    k.tag(tr, "banyan"); k.tag(ca, "banyan")
    tr2, ca2 = k.tree((-6.0, 13.0, 0.0), h=10.0, trunk_r=0.9, canopy_r=7.0, bark=bark, leaf=leaf, seed=59, roots=14, name="grove_bg")
    k.tag(tr2, "banyan"); k.tag(ca2, "banyan")
    tr3, ca3 = k.tree((-1.5, 22.0, 0.0), h=12.0, trunk_r=1.1, canopy_r=7.5, bark=bark, leaf=leaf, seed=60, roots=20, name="grove_far")
    k.tag(tr3, "banyan"); k.tag(ca3, "banyan")

    # kneeling hero before a small clay Drona shrine (seated clay figure with a pointed crown) in the shaft
    clay_m = k.mat_noise("clay_shrine", (0.36, 0.22, 0.11), (0.52, 0.36, 0.18), scale=6.0, rough=0.9, bump=0.5)
    moss_m = k.mat_noise("shrine_moss", (0.12, 0.2, 0.05), (0.22, 0.32, 0.08), scale=9.0, rough=0.95, bump=0.4)
    shrine = k.join([
        k.box("shrine_plinth", (1.3, 1.1, 0.5), (1.15, 4.7, 0.25), moss_m),
        k.sphere("shrine_lap", 0.36, (1.15, 4.7, 0.62), clay_m, seg=16, scale=(1.2, 0.9, 0.45)),
        k.cyl("shrine_body", 0.24, 0.62, (1.15, 4.72, 0.62), clay_m, seg=14, r2=0.15),
        k.sphere("shrine_head", 0.14, (1.15, 4.7, 1.38), clay_m, seg=14),
        k.cyl("shrine_crown", 0.1, 0.24, (1.15, 4.7, 1.47), clay_m, seg=10, r2=0.01),
    ], "drona_shrine")
    k.tag(shrine, "hero")
    k.hero("arjuna", (-0.25, 4.45, 0.0), face=-62, pose_name="kneel", tag_name="hero")

    # dark burgundy / emerald foreground fern silhouettes framing both edges
    fg_burg = k.silhouette_mat("fg_fern_burgundy", (0.1, 0.02, 0.035))
    fg_dark = k.silhouette_mat("fg_fern_dark", (0.015, 0.035, 0.015))
    k.tag(k.fern_card((-1.25, 1.7, -0.2), size=2.6, m=fg_burg, rot=(0, 0, -15), seed=58, name="fg_fern_L"), "ferns")
    k.tag(k.fern_card((1.45, 1.9, -0.2), size=2.4, m=fg_dark, rot=(0, 0, 15), seed=59, name="fg_fern_R"), "ferns")

    # crisp 45-degree canopy shaft: a narrow spot through real scattering, soft shaft cards kept in the beam plane
    k.volume_box((9.0, 3.0, 8.0), (1.0, 4.6, 4.0), density=0.035, color=(1.0, 0.95, 0.8), anisotropy=0.35, name="grove_haze")
    for o in a1.open_rays(k, (6.4, 4.7, 7.8), (-0.6, 4.6, 0.0), n=5, length=11.5, spread=3.0, width=(0.12, 0.38),
                          color=(1.0, 0.9, 0.45), strength=0.35, seed=58, name="canopy_beam"):
        k.tag(o, "sunbeam")
    k.tag(k.motes((0.4, 4.5, 2.2), (2.4, 1.2, 2.0), n=120, r=(0.012, 0.03), color=(1.0, 0.95, 0.55), strength=2.5, seed=58,
                  name="grove_motes"), "sunbeam")

    k.light("SPOT", (6.4, 4.7, 7.8), color=(1.0, 0.88, 0.45), energy=12000, size=0.25, target=(-0.1, 4.6, 0.5), spot=16, blend=0.15)
    k.light("AREA", (-4.0, -2.0, 3.5), color=(0.3, 0.5, 0.22), energy=450, size=5.0, target=(0.0, 5.0, 1.5))

    k.camera((0.3, 0.3, 1.4), (0.3, 4.6, 1.2), lens=26)
    k.post(mist=(8, 42, (0.36, 0.44, 0.15), 0.45), bloom=0.7, bloom_threshold=0.85, kuwahara=5, vignette=0.35, saturation=1.1)
