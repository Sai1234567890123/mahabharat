"""Brass / copper kalash family: plain, purna-kalash (coconut + five mango leaves), large abhisheka kalash.

python3 gen_kalash.py [out_dir] [--only Name,..] [--no-render]
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vrlib as V  # noqa: E402
from vrlib import ipk  # noqa: E402
from mathutils import Vector  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))

# standard puja kalash, ~0.23 m tall, belly 0.21 m (r, z)
KALASH = [(0, 0), (0.046, 0), (0.051, 0.003), (0.051, 0.008), (0.046, 0.012), (0.044, 0.016),
          (0.058, 0.024), (0.078, 0.038), (0.094, 0.058), (0.103, 0.080), (0.105, 0.096),
          (0.101, 0.115), (0.090, 0.134), (0.072, 0.152), (0.068, 0.155), (0.069, 0.158),
          (0.060, 0.164), (0.044, 0.176), (0.037, 0.186), (0.035, 0.196), (0.037, 0.200),
          (0.036, 0.204), (0.040, 0.212), (0.052, 0.221), (0.064, 0.227), (0.069, 0.229)]


def scaled(prof, s):
    return [(r * s, z * s) for r, z in prof]


def flute(ob, z0, z1, n=16, amp=0.035):
    """Lobed / fluted belly between z0 and z1 (melon kalash, repousse look)."""
    for v in ob.data.vertices:
        if z0 < v.co.z < z1:
            t = (v.co.z - z0) / (z1 - z0)
            k = 1 + amp * math.sin(math.pi * t) * math.cos(n * math.atan2(v.co.y, v.co.x))
            v.co.x *= k
            v.co.y *= k


def leaves_and_coconut(lip_r, lip_z, s=1.0, n_leaves=5, coconut_r=0.05):
    parts = []
    for i in range(n_leaves):
        a = 2 * math.pi * i / n_leaves + 0.3
        d = Vector((math.cos(a), math.sin(a), 0.55))
        base = Vector((math.cos(a) * lip_r * 0.45, math.sin(a) * lip_r * 0.45, lip_z + 0.004 * s))
        parts.append(V.leaf(f"leaf{i}", base, d, 0.17 * s, 0.048 * s, droop=0.95, n=9, fold=0.2,
                            twist=0.25 * (1 if i % 2 else -1)))
    # inner ring: shorter, more upright leaves between the outer ones for a fuller crown
    for i in range(n_leaves):
        a = 2 * math.pi * (i + 0.5) / n_leaves + 0.3
        d = Vector((math.cos(a), math.sin(a), 1.1))
        base = Vector((math.cos(a) * lip_r * 0.3, math.sin(a) * lip_r * 0.3, lip_z + 0.006 * s))
        parts.append(V.leaf(f"leafin{i}", base, d, 0.13 * s, 0.042 * s, droop=0.8, n=9, fold=0.22,
                            twist=0.3 * (1 if i % 2 else -1)))
    parts += V.coconut("coconut", (0, 0, lip_z + coconut_r * 0.95), r=coconut_r)
    return parts


def kalash(v):
    s = v.get("scale", 1.0)
    metal = v.get("metal", "brass")
    prof = scaled(KALASH, s)
    body = V.vessel("body", prof, wall=0.0035 * s, material=metal, segs=48)
    if v.get("flute"):
        flute(body, 0.03 * s, 0.15 * s, n=v.get("flute"), amp=0.04)
    lip_r, lip_z = prof[-1]
    if v.get("bands"):
        # raised beaded bands (repousse) at the shoulder and above the foot
        for k, (zz, rr) in enumerate(((0.153 * s, 0.071 * s), (0.020 * s, 0.050 * s))):
            ipk.torus(f"band{k}", rr, 0.0025 * s, (0, 0, zz), metal, segs=48, rsegs=6)
            nb = 36
            for j in range(nb):
                a = 2 * math.pi * j / nb
                ipk.sphere(f"bead{k}_{j}", 0.0032 * s, (math.cos(a) * (rr + 0.0012 * s),
                           math.sin(a) * (rr + 0.0012 * s), zz + 0.0045 * s), metal, segs=8, rings=5)
    if v.get("purna"):
        V.thread_wrap("mauli", 0.0362 * s, 0.188 * s, turns=3, pitch=0.003 * s, thick=0.0012 * s)
        leaves_and_coconut(lip_r, lip_z, s=v.get("leaf_s", s), coconut_r=0.05 * v.get("leaf_s", s))
        if v.get("cloth"):
            # red cloth draped over the coconut's lower half
            cloth = V.solid("cloth", [(0, lip_z + 0.012 * s), (0.06 * s, lip_z + 0.014 * s),
                                      (0.062 * s, lip_z + 0.03 * s), (0.055 * s, lip_z + 0.05 * s),
                                      (0.0, lip_z + 0.052 * s)], "silk_red", segs=24)
            cloth.scale = (1.0, 1.0, 1.0)
    if v.get("tilak"):
        # three vermilion/turmeric dots on the front of the belly (-Y)
        for k, (dx, m) in enumerate(((-0.022, "turmeric"), (0.0, "vermilion"), (0.022, "turmeric"))):
            ipk.sphere(f"tilak{k}", 0.006 * s, (dx * s, -math.sqrt((0.1052 * s) ** 2 - (dx * s) ** 2), 0.098 * s),
                       m, segs=10, rings=6, scale=(1, 0.25, 1))
    for o in ipk.bpy.context.scene.objects:
        if o.type == "MESH" and o.name.startswith(("band", "bead")):
            ipk.smooth(o, 60)
    return ipk.finish(v["name"])


B = {}


def add(name, fn, var, notes):
    var = dict(var, name=name)
    B[name] = (fn, var, notes)


add("IPK_Ves_Kalash_Plain_Brass", kalash, {"metal": "brass"},
    "Plain puja kalash, polished brass: round belly, narrow neck, flared lip. Hollow.")
add("IPK_Ves_Kalash_Plain_Copper", kalash, {"metal": "copper"},
    "Plain kalash, copper (tamra) variant.")
add("IPK_Ves_Kalash_Purna_Brass", kalash, {"metal": "brass", "purna": True, "tilak": True},
    "Purna-kalash: brass kalash, ten mango leaves (two rings), husked coconut, red mauli thread, kumkum/turmeric dots.")
add("IPK_Ves_Kalash_Purna_Copper", kalash, {"metal": "copper", "purna": True},
    "Purna-kalash in copper with coconut, ten mango leaves and mauli thread.")
add("IPK_Ves_Kalash_Abhisheka_Brass", kalash, {"metal": "brass", "scale": 2.4, "flute": 16, "bands": True,
                                              "purna": True, "leaf_s": 2.0, "tilak": True},
    "Large abhisheka (coronation) kalash, ~0.56 m: fluted belly, beaded repousse bands, coconut and mango leaves.")
add("IPK_Ves_Kalash_Abhisheka_Copper", kalash, {"metal": "copper", "scale": 2.4, "flute": 16, "bands": True},
    "Large fluted copper abhisheka kalash with beaded bands, open (for pouring scenes).")
add("IPK_Ves_Kalash_Abhisheka_Gold", kalash, {"metal": "gold", "scale": 2.4, "flute": 12, "bands": True,
                                             "purna": True, "leaf_s": 2.0},
    "Royal gold abhisheka kalash for Yudhishthira's coronation, 12 lobes, coconut and leaves.")

if __name__ == "__main__":
    ipk.run_cli(B, HERE)
