"""CON-0316 Lyrical devotion look-dev: intimate side-profile embrace before a lavender moon halo, indigo cosmos,
dry-pastel grain. Re-staged with our cast: blue-skinned Krishna embraced by a terracotta-vermilion figure
(Arjuna, bare) beside a muted copper trishul (no third-party deity designs copied)."""
import math
TITLE = "Pastel-chalk embrace before a lunar halo"
CHECKLIST = [
    dict(item="Blue-skinned figure in side profile (Krishna stands in for the blue deity)", src="description", tags=["krishna"], min=0.06),
    dict(item="Terracotta-vermilion figure embracing him, profile to profile", src="description", tags=["arjuna"], min=0.06),
    dict(item="Muted copper trishul upright beside them", src="description / palette", tags=["trishul"], min=0.004),
    dict(item="Pale lavender-ash lunar halo behind their heads", src="lighting", tags=["moon_halo"], min=0.05, where="upper_half"),
    dict(item="Indigo cosmos backdrop", src="lighting / palette", tags=["cosmos"], min=0.2),
    dict(item="Eye-level tight composition (medium close-up)", src="camera", cam=dict(lens_min=50, pitch_min=-8, pitch_max=8)),
    dict(item="Soft diffused moon glow separating dark hair and terracotta skin from the indigo cosmos", src="lighting", visual=True),
    dict(item="Dry-pastel / oil-chalk look: paper grain, soft blended edges, vermilion against indigo", src="style / vfx", visual=True),
]
TARGET_CELL = (6, 5)
VISUAL = {6: "partial: lavender moon disc sits behind both heads and separates them from the indigo, but it reads as a flat grey disc, not a soft diffused glow",
          7: "partial: kuwahara gives soft blended strokes and vermilion-vs-teal duality reads; no real paper/chalk grain (kit post grain is a no-op) and the figures stay fairly 3D"}


def build(k):
    import sys, pathlib
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    import _agent5 as A
    A.register_poses(k)
    from mathutils import Vector
    k.render_setup(samples=20, style="painterly", exposure=-0.6)
    cam = (0.0, -4.4, 1.5)
    k.world_sky(zenith=(0.02, 0.02, 0.08), horizon=(0.05, 0.04, 0.14), strength=0.3)

    cos = k.plane("cosmos", 14, 9, (0, 2.5, 1.6), A.gradient_emit("cosmos_m", (0.12, 0.03, 0.06), (0.05, 0.04, 0.14), 0.8,
                                                                   axis="Y", lo=-3.5, hi=3.0, noise=1.8, noise_scale=0.6), rot=(90, 0, 0))
    k.tag(cos, "cosmos")
    # lunar halo behind the heads: soft lavender-ash disc with a pale ring
    halo = k.halo((0.0, 1.6, 1.74), 0.7, (0.75, 0.64, 0.9), 1.6, face_to=cam, rings=0)
    k.tag(halo, "moon_halo")
    k.motes((0, 2.0, 1.8), (3.5, 0.2, 2.0), 160, (0.004, 0.012), (0.85, 0.82, 1.0), 4.0, seed=4)   # chalk-dust stars

    blue = k.mat_noise("blue_skin", (0.03, 0.12, 0.18), (0.08, 0.3, 0.38), scale=9.0, rough=0.8, bump=0.15)
    terra = k.mat_noise("terracotta", (0.3, 0.04, 0.02), (0.55, 0.1, 0.04), scale=9.0, rough=0.8, bump=0.15)
    kr = k.hero("krishna", (0.2, 0.05, 0), -90, "bowed", silhouette=blue)
    ar = k.hero("arjuna", (-0.24, 0.0, 0), 90, "embrace", silhouette=terra)
    A.slim(kr); A.slim(ar)
    # muted copper trishul, upright behind Krishna's shoulder
    cu = k.mat("copper", (0.55, 0.3, 0.17), 0.45, metal=0.8)
    P = [k.cyl("tr_shaft", 0.018, 2.0, (0.58, 0.35, 0.0), cu, seg=10),
         k.box("tr_bar", (0.36, 0.03, 0.03), (0.58, 0.35, 1.96), cu)]
    for i, x in enumerate((-0.17, 0.0, 0.17)):
        P.append(k.cyl(f"tr_prong{i}", 0.02, 0.3 if x == 0 else 0.24, (0.58 + x, 0.35, 1.97), cu, seg=8, r2=0.0))
    tr = k.join(P, "trishul")
    k.tag(tr, "trishul")
    # light: lavender moon rim from behind the heads, low warm flame glow from the lower left, faint indigo fill
    k.light("AREA", (0.0, 1.3, 2.3), (0.8, 0.72, 1.0), 260, 1.2, target=(0, 0, 1.6))
    k.light("AREA", (-1.6, -1.4, 0.9), (1.0, 0.55, 0.3), 140, 1.5, target=(-0.1, 0, 1.4))
    k.light("AREA", (1.5, -2.5, 2.0), (0.35, 0.4, 0.9), 70, 3.0, target=(0.1, 0, 1.5))

    k.camera(cam, (0.0, 0, 1.5), lens=78)
    k.post(bloom=0.4, bloom_threshold=0.8, kuwahara=10, vignette=0.5, saturation=0.9, contrast=4)
