"""Alpha fringe check for our cut-outs (study 052, Corridor Crew: re-composite every cut-out on random colours and
on neutral grey so unmixed background colour in semi-transparent pixels becomes visible).

  blender -b -P fringe_check.py -- --dir <folder of RGBA PNG> --out <dir> [--threshold 0.12] [--seed 3]
Uses bpy image IO + numpy (bundled with Blender). Writes <name>_4up.png previews and fringe_report.csv.
Not run here (no Blender in the container)."""
import bpy, sys, os, argparse, csv, colorsys
import numpy as np

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--dir", required=True); ap.add_argument("--out", required=True)
ap.add_argument("--threshold", type=float, default=0.12, help="edge saturation above this on grey = CHECK")
ap.add_argument("--seed", type=int, default=3)
a = ap.parse_args(argv)
os.makedirs(a.out, exist_ok=True)
rng = np.random.default_rng(a.seed)

def load(path):
    img = bpy.data.images.load(path); img.colorspace_settings.name = "sRGB"
    w, h = img.size; px = np.array(img.pixels[:], dtype=np.float32).reshape(h, w, 4)
    bpy.data.images.remove(img); return px

def save(arr, path):
    h, w, _ = arr.shape
    img = bpy.data.images.new(os.path.basename(path), w, h, alpha=True)
    img.pixels = arr.astype(np.float32).ravel().tolist(); img.filepath_raw = path; img.file_format = "PNG"; img.save()
    bpy.data.images.remove(img)

def over(rgba, bg, premult):
    rgb, al = rgba[..., :3], rgba[..., 3:4]
    return np.concatenate([(rgb if premult else rgb * al) + bg * (1 - al), np.ones_like(al)], axis=-1)

rows = []
for name in sorted(f for f in os.listdir(a.dir) if f.lower().endswith(".png")):
    px = load(os.path.join(a.dir, name))
    al = px[..., 3]
    if al.min() > 0.99:
        rows.append({"file": name, "edge_px": 0, "fringe": "", "hue": "", "dark_halo": "", "result": "NO ALPHA"}); continue
    # straight vs premultiplied guess: in premultiplied images rgb never exceeds alpha
    premult = bool(np.all(px[..., :3].max(axis=-1) <= al + 1e-3))
    edge = (al > 0.05) & (al < 0.95)
    grey = over(px, np.array([0.5, 0.5, 0.5]), premult)
    e = grey[edge][:, :3]
    sat = (e.max(axis=1) - e.min(axis=1)) if len(e) else np.array([0.0])
    inner = grey[al >= 0.95][:, :3]
    inner_sat = float((inner.max(axis=1) - inner.min(axis=1)).mean()) if len(inner) else 0.0
    fringe = float(sat.mean()) - inner_sat * 0.5          # edge colour beyond what the object itself carries
    mean = e.mean(axis=0) if len(e) else np.zeros(3)
    hue = colorsys.rgb_to_hsv(*mean)[0] * 360
    hue_name = "green" if 75 < hue < 165 else "blue" if 180 < hue < 260 else "warm" if hue < 60 or hue > 330 else "other"
    lum_edge = float(e.mean()) if len(e) else 0.5
    dark_halo = lum_edge < 0.35                             # straight alpha saved as premultiplied (or the reverse)
    tiles = [grey] + [over(px, rng.uniform(0.1, 0.9, 3) * np.array(c), premult) for c in ((1, .3, .3), (.3, .3, 1), (.3, 1, .3))]
    save(np.concatenate(tiles, axis=1), os.path.join(a.out, os.path.splitext(name)[0] + "_4up.png"))
    rows.append({"file": name, "edge_px": int(edge.sum()), "fringe": round(fringe, 4), "hue": hue_name,
                 "dark_halo": dark_halo, "result": "CHECK" if fringe > a.threshold or dark_halo else "PASS"})
    print(rows[-1], flush=True)

with open(os.path.join(a.out, "fringe_report.csv"), "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=["file", "edge_px", "fringe", "hue", "dark_halo", "result"]); w.writeheader(); w.writerows(rows)
print("report ->", os.path.join(a.out, "fringe_report.csv"))
