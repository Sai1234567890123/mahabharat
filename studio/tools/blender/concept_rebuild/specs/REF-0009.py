"""REF-0009 (reel 9:16) Bal-Krishna on the Yamuna causeway at golden hour: medium-wide rear follow over the spotted
calf as young Krishna walks a narrow mossy stone bridge across mirror-still sunset water reflecting violet-gold clouds;
a first black ink crack creeps across the stones ahead. Matches the reel's framing/light/palette beat (F1) only."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

TITLE = "Bal-Krishna and Calf on the Sunset Yamuna Causeway"
CHECKLIST = [
    dict(item="Young sky-blue Krishna walking ahead", src="start_beats / palette", tags=["krishna"], min=0.02),
    dict(item="Cream/brown spotted calf in the foreground", src="start_beats / palette", tags=["calf"], min=0.02),
    dict(item="Narrow mossy stone bridge splitting the water", src="start_beats / composition", tags=["causeway"], min=0.08),
    dict(item="Mirror-still sunset river with reflections", src="lighting / palette", tags=["water"], min=0.15),
    dict(item="Violet-gold sunset clouds", src="lighting / palette", tags=["clouds"], min=0.05),
    dict(item="Creeping black-ink crack on the stones", src="vfx_elements / middle_beats", tags=["crack"], min=0.002),
    dict(item="Low tracking rear follow", src="camera_angle / camera_movement", cam=dict(lens_max=40, z_max=1.5)),
    dict(item="Warm golden-orange sunset light and river reflections", src="lighting", visual=True),
    dict(item="Peaceful sunset with a first hint of dread", src="atmosphere", visual=True),
]
TARGET_CELL = None
VISUAL = {7: "pass: low amber sun ahead, violet-gold clouds and warm reflections in the still river, long shadows down the bridge", 8: "partial: calm sunset walk with a black crack creeping under Krishna's feet reads, but the calf is a crude primitive (no calf rig), the sun glow is a large pale disc and the banks are blobby dark islands"}


def build(k):
    import _agent1 as A
    k.render_setup(samples=20, style="3d", exposure=-0.4)
    S = A.sunset_causeway(k, seed=7, sun_elev=5.0)
    for key, objs in S.items():
        for o in objs:
            k.tag(o, key)
    k.hero("krishna", (0.1, 3.4, 0.42), face=184, pose_name="stand", scale=0.8, tag_name="krishna")
    k.tag(A.calf(k, (-0.25, 1.0, 0.42), face=176, scale=1.0), "calf")
    ink = k.mat("ink_crack", (0.003, 0.002, 0.004), 1.0, spec=0.0)
    k.tag(A.cracks(k, (0.25, 2.3, 0.0), n=6, r=1.0, m=ink, z=0.432, seed=2, width=0.07, gen=2), "crack")
    k.camera((0.3, -1.6, 1.45), (0.0, 14.0, 0.2), lens=30)
    k.post(bloom=0.7, bloom_threshold=1.0, vignette=0.25, saturation=1.12, contrast=6)
