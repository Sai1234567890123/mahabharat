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
    k.render_setup(samples=20, style="anime", exposure=0.4)
    k.world_sky(zenith=(0.06, 0.12, 0.06), horizon=(0.35, 0.44, 0.14), ground=(0.04, 0.06, 0.03), strength=0.8)
    k.ground(c1=(0.06, 0.09, 0.04), c2=(0.14, 0.20, 0.07), scale=0.5, rough=0.88)

    # Ancient mossy banyan grove
    bark = k.mat_noise("banyan_moss_bark", (0.10, 0.12, 0.06), (0.20, 0.24, 0.11), scale=3.5, rough=0.9, bump=0.65)
    leaf = k.mat("banyan_canopy_leaf", (0.12, 0.22, 0.07), rough=0.82)
    tr, ca = k.tree((1.5, 11.0, 0.0), h=11.0, trunk_r=1.35, canopy_r=6.0, bark=bark, leaf=leaf, seed=58, roots=34, name="dvaita_banyan")
    k.tag(tr, "banyan"); k.tag(ca, "banyan")
    tr2, ca2 = k.tree((-6.5, 13.0, 0.0), h=10.0, trunk_r=0.9, canopy_r=7.0, bark=bark, leaf=leaf, seed=59, roots=14, name="grove_bg")
    k.tag(tr2, "banyan"); k.tag(ca2, "banyan")

    # Kneeling hero & mossy clay Drona shrine inside the golden sunbeam
    clay_m = k.mat_noise("clay_shrine", (0.26, 0.28, 0.12), (0.42, 0.44, 0.18), scale=4.0, rough=0.88, bump=0.5)
    shrine = k.join([
        k.box("shrine_plinth", (1.6, 1.4, 0.55), (1.1, 4.6, 0.28), clay_m),
        k.cyl("shrine_idol", 0.32, 0.95, (1.1, 4.6, 0.55), clay_m, seg=12, r2=0.18),
        k.sphere("shrine_head", 0.20, (1.1, 4.6, 1.62), clay_m, seg=12),
    ], "drona_shrine")
    k.tag(shrine, "banyan")
    k.hero("arjuna", (-0.55, 4.4, 0.0), face=-42, pose_name="kneel", tag_name="hero")

    # Dark burgundy-olive foreground fern silhouettes framing left & right edges
    fg_burg = k.silhouette_mat("fg_fern_burgundy", (0.09, 0.02, 0.03))
    fg_dark = k.silhouette_mat("fg_fern_dark", (0.02, 0.03, 0.015))
    k.tag(k.fern_card((-1.25, 1.7, -0.2), size=2.6, m=fg_burg, rot=(0, 0, -15), seed=58, name="fg_fern_L"), "ferns")
    k.tag(k.fern_card((1.45, 1.9, -0.2), size=2.4, m=fg_dark, rot=(0, 0, 15), seed=59, name="fg_fern_R"), "ferns")

    # Crisp 45-degree diagonal golden sunbeam + dust motes
    for o in a1.open_rays(k, (6.5, 4.2, 8.8), (-2.0, 4.4, 0.0), n=7, length=13.5, spread=7.0, width=(0.12, 0.45),
                          color=(0.98, 0.92, 0.35), strength=0.6, seed=58, name="canopy_beam"):
        k.tag(o, "sunbeam")
    k.tag(k.motes((0.2, 4.4, 2.2), (3.0, 2.0, 2.0), n=110, r=(0.015, 0.04), color=(1.0, 0.95, 0.45), strength=2.5, seed=58, name="grove_motes"), "sunbeam")

    k.light("SPOT", (6.5, 4.2, 8.8), color=(1.0, 0.92, 0.42), energy=9000, size=0.6, target=(-0.3, 4.4, 0.6), spot=38, blend=0.25)
    k.light("AREA", (-4.0, -2.0, 3.5), color=(0.35, 0.55, 0.25), energy=600, size=5.0, target=(0.0, 5.0, 1.5))

    k.camera((0.3, 0.3, 1.4), (0.2, 4.6, 1.05), lens=26)
    k.post(mist=(8, 42, (0.45, 0.52, 0.18), 0.45), bloom=0.8, bloom_threshold=0.84, posterize=10, ink=0.85, vignette=0.35)
