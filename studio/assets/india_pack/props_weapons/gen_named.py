"""Named divine weapons built as variants of this folder's generators: Krishna's Sharanga bow,
Kaumodaki gada and Nandaka sword, and Karna's Vasavi Shakti (Indra's spear).

Same conventions as the source generators (upright along +Z, pivot at the grip).
Run: python3 gen_named.py [out_dir] [--only A,B] [--no-render]
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import wlib as W  # noqa: E402,F401
from wlib import ipk  # noqa: E402
import gen_bows as GB  # noqa: E402
import gen_gadas as GG  # noqa: E402
import gen_blades as GL  # noqa: E402
import gen_arrows as GA  # noqa: E402
import math  # noqa: E402
from wlib import Vector  # noqa: E402

ipk.PALETTE.update({
    "lacquer_blue": ((0.035, 0.06, 0.22), 0.32, 0.0),     # Krishna's deep blue enamel
    "serpent":      ((0.06, 0.12, 0.07), 0.35, 0.0),      # dark green-black naga scales
})


def anjalika(v):
    """Arjuna's Anjalika: long arrow with a broad two-lobed ('joined hands') steel head on a gold socket."""
    L = v.get("L", 0.98)
    GA.arrow_parts(dict(v, head="none"), L=L)
    z0 = L
    # broad head: a wide crescent whose two horns sweep forward, with a central point between
    # them (the 'joined hands'); the back edge sweeps back to the socket
    def top(x):
        u = abs(x) / 0.064
        return 0.088 - 0.040 * math.sin(math.pi * min(u, 1.0)) ** 1.2 + 0.010 * u ** 6

    def bot(x):
        u = abs(x) / 0.064
        return 0.016 + 0.046 * u ** 1.8

    n = 16
    xs = [-0.064 + 0.128 * k / n for k in range(n + 1)]
    outline = [(x, z0 + top(x)) for x in xs] + [(x, z0 + bot(x)) for x in reversed(xs[1:-1])]
    W.lens_plate("anjali", outline, lambda x, z: 0.0028 * max(0.3, 1 - abs(x) / 0.07), v.get("metal", "steel"))
    W.sweep("aneck", [(0, 0, z0 + 0.004), (0, 0, z0 + 0.034)], [0.0055, 0.004], None, v.get("fit", "gold"), 10)
    W.band("acol", z0 - 0.012, GA.SHAFT_R + 0.0035, 0.02, v.get("fit", "gold"), 12, bead=0.0012)
    W.VIEW["views"] = [("front", 4, 0, None, None), ("head", 12, 25, (0, 0, L + 0.05), 0.20),
                       ("fletch", 15, 40, (0, 0, 0.11), 0.26)]
    return ipk.finish(v["name"])


def nagastra(v):
    """Karna's serpent arrow: cobra-hood head with ruby eyes, a naga coiled up the black shaft."""
    L = v.get("L", 0.92)
    GA.arrow_parts(dict(v, head="none"), L=L)
    z0 = L
    # hood: broad flattened lens plate, narrow neck, rounded crown
    o = [(0.0, 0.0), (0.006, 0.006), (0.010, 0.020), (0.020, 0.036), (0.028, 0.052), (0.030, 0.066),
         (0.026, 0.080), (0.016, 0.090), (0.007, 0.096), (0.0, 0.098)]
    outline = [(x, z0 + 0.010 + z) for x, z in o] + [(-x, z0 + 0.010 + z) for x, z in reversed(o[1:-1])]
    W.lens_plate("hood", outline, lambda x, z: 0.0065 * max(0.25, 1 - abs(x) / 0.032), v.get("scale_mat", "serpent"))
    # head on top of the hood, eyes, gold hood markings
    W.gem("nhead", (0, -0.006, z0 + 0.104), 0.011, v.get("scale_mat", "serpent"), 12, (0.8, 1.0, 1.25))
    for sx in (-0.0055, 0.0055):
        W.gem(f"eye{sx}", (sx, -0.014, z0 + 0.108), 0.0026, "ruby", 8)
    for k, (x, z) in enumerate(((0.0, 0.058), (-0.014, 0.050), (0.014, 0.050))):
        W.gem(f"mark{k}", (x, -0.0062, z0 + 0.010 + z), 0.0045 if k == 0 else 0.0032, "gold", 8, (1, 0.35, 1))
    # serpent body coiling down the shaft from under the hood
    pts, rads = [], []
    N = 90
    for i in range(N + 1):
        t = i / N
        z = z0 + 0.012 - 0.42 * t
        a = t * 2 * math.pi * 4.5
        rr = GA.SHAFT_R + 0.0062 - 0.002 * t
        pts.append((rr * math.cos(a), rr * math.sin(a), z))
        rads.append(0.0064 * (1 - t) ** 0.6 + 0.0008)
    W.sweep("naga", pts, rads, None, v.get("scale_mat", "serpent"), 8, Vector((0, 0, 1)))
    W.VIEW["views"] = [("front", 4, 0, None, None), ("head", 12, 25, (0, 0, L - 0.08), 0.34),
                       ("hood", 15, 35, (0, 0, L + 0.06), 0.16)]
    return ipk.finish(v["name"])

B = {
    "IPK_Wpn_Bow_Sharanga": (GB.bow, dict(
        name="IPK_Wpn_Bow_Sharanga", prof=GB.GANDIVA, limb="lacquer_blue", grip_mat="silk_saffron", grip=0.085,
        bindings=[((0.14, 0.28, 0.50, 0.72), 0.026, 0.004, "gold"), ((0.21, 0.61, 0.86), 0.010, 0.003, "gold")],
        tip_cap=(0.10, "gold"), finial=("bud", "gold", 1.3), grip_plate=("gold", 0.030), gem="pearl"),
        "Krishna's Sharanga bow, 2.1 m strung recurve: deep blue enamel limbs, heavy gold bindings and "
        "lotus-bud tips, saffron silk grip, gold grip plate with pearls. Pivot at the grip."),
    "IPK_Wpn_Gada_Kaumodaki": (GG.gada, dict(
        name="IPK_Wpn_Gada_Kaumodaki", R=0.165, shaft_top=0.98, head_h=0.34, r_shaft=0.028, ribs=8,
        rib_amp=0.10, rib_sharp=3, head="gold", shaft="lacquer_blue", fit="gold", collar="gold",
        rib_mat="lacquer_blue", grip="silk_saffron", bands=(0.15, 0.42, 0.70), petals=8, eq_band=True,
        gem="pearl", finial="bud", spiral=True),
        "Krishna's Kaumodaki gada, 1.55 m: gold head with blue-enamel rib strips and a pearl-set equator "
        "band, lotus collar and bud, blue-enamel shaft with gold spiral, saffron grip."),
    "IPK_Wpn_Khadga_Nandaka": (GL.sword, dict(
        name="IPK_Wpn_Khadga_Nandaka", prof=GL.KH_STRAIGHT, hilt="gold", grip="lacquer_blue", guard_w=0.085,
        ricasso=True, gems=["pearl"], pommel_r=0.046, steel="steel"),
        "Krishna's Nandaka sword, 1.0 m: straight pointed polished blade, wide gold hilt with a large disc "
        "pommel, blue-enamel grip and pearl studs."),
    "IPK_Wpn_Spear_Vasavi": (GL.spear, dict(
        name="IPK_Wpn_Spear_Vasavi", z_butt=-0.80, z_top=1.25, head="flame", hl=0.44, hw=0.06, metal="gold",
        blade="gold", shaft="lacquer_blk", collars=(0.90, 1.0, 1.10), fit="gold", tassel="silk_saffron",
        r_shaft=0.019),
        "Karna's Vasavi Shakti (Indra's spear), 2.5 m: large wavy flame blade all in gold, triple gold "
        "collars, saffron tassel, black-enamel shaft. Pivot at the grip."),
    "IPK_Wpn_Arrow_Anjalika": (anjalika, dict(
        name="IPK_Wpn_Arrow_Anjalika", L=0.98, metal="steel", fit="gold", shaft="lacquer_blk",
        feather="feather_wht", wrap="gold", nock="gold", fh=0.021, flen=0.21,
        bands=[(0.32, "gold"), (0.56, "gold"), (0.80, "gold")]),
        "Arjuna's Anjalika arrow, 1.1 m: broad two-lobed steel head (the 'joined hands') on a gold neck, "
        "black shaft with gold bands, long white fletching. Nock at origin, head +Z."),
    "IPK_Wpn_Arrow_Nagastra": (nagastra, dict(
        name="IPK_Wpn_Arrow_Nagastra", L=0.92, shaft="lacquer_blk", feather="feather_red", wrap="gold",
        nock="gold", scale_mat="serpent", fh=0.019, flen=0.19),
        "Karna's serpent arrow (nagastra / Ashvasena): cobra-hood head with ruby eyes and gold hood mark, a "
        "naga coiled four times down the black shaft, red fletching. Nock at origin, head +Z."),
    "IPK_Wpn_Quiver_ArjunaSteel": (GA.quiver, dict(
        name="IPK_Wpn_Quiver_ArjunaSteel", body="silver", band="gold", rim="lotus", bands=(0.14, 0.34, 0.54),
        gems="malachite", strap="silk_green", n=16, arrow=dict(feather="feather_wht", shaft="reed", wrap="gold")),
        "Arjuna's quiver in the web-series armour colours: silver-steel body, gold lotus rim and bands with "
        "green stones, green silk strap, 16 white-fletched arrows."),
}

if __name__ == "__main__":
    ipk.run_cli(B, HERE)
