"""Closeness score between a rebuild and its original (numpy + Pillow only, no AI model).

    python3 similarity.py ours.png reference.jpg            # one image vs one image
    python3 similarity.py ours.png sheet.jpg --sheet 10     # vs the best cell of a 10-column contact sheet

Score 0-100 = weighted mix of
  colour   palette match: Lab mean/spread + a*b* 2D histogram intersection         (35 %)
  light    tonal layout: correlation of an 8x8 grid of lightness (where bright/dark sit)  (35 %)
  shape    structure: correlation of edge-magnitude maps at 48x48 (composition lines)     (30 %)
It measures look and layout only. It cannot tell a horse from a pillar: the checklist covers content.
"""
from __future__ import annotations

import argparse
import json

import numpy as np
from PIL import Image, ImageFilter


def _srgb_to_lab(rgb):
    c = rgb / 255.0
    c = np.where(c > 0.04045, ((c + 0.055) / 1.055) ** 2.4, c / 12.92)
    M = np.array([[0.4124, 0.3576, 0.1805], [0.2126, 0.7152, 0.0722], [0.0193, 0.1192, 0.9505]])
    xyz = c @ M.T / np.array([0.9505, 1.0, 1.089])
    f = np.where(xyz > 0.008856, np.cbrt(xyz), 7.787 * xyz + 16 / 116)
    L = 116 * f[..., 1] - 16
    a = 500 * (f[..., 0] - f[..., 1])
    b = 200 * (f[..., 1] - f[..., 2])
    return np.stack([L, a, b], -1)


def _fit(img, aspect):
    """centre-crop img to aspect (w/h)"""
    w, h = img.size
    if w / h > aspect:
        nw = int(h * aspect)
        return img.crop(((w - nw) // 2, 0, (w - nw) // 2 + nw, h))
    nh = int(w / aspect)
    return img.crop((0, (h - nh) // 2, w, (h - nh) // 2 + nh))


def _corr(x, y):
    x = x.ravel() - x.mean(); y = y.ravel() - y.mean()
    d = np.sqrt((x * x).sum() * (y * y).sum())
    return float((x * y).sum() / d) if d > 1e-9 else 0.0


def features(img, aspect):
    img = _fit(img.convert("RGB"), aspect)
    small = np.asarray(img.resize((64, max(8, int(64 / aspect))), Image.BILINEAR)).astype(np.float64)
    lab = _srgb_to_lab(small)
    grid = np.asarray(img.convert("L").resize((8, 8), Image.BOX)).astype(np.float64)
    edges = np.asarray(img.convert("L").resize((96, 96), Image.BILINEAR).filter(ImageFilter.FIND_EDGES)
                       .filter(ImageFilter.GaussianBlur(2)).resize((24, 24), Image.BOX)).astype(np.float64)
    hist, _ = np.histogramdd(lab.reshape(-1, 3), bins=(4, 6, 6), range=[[0, 100], [-45, 45], [-45, 45]])
    return dict(lab_mean=lab.reshape(-1, 3).mean(0), lab_std=lab.reshape(-1, 3).std(0), hist=hist / hist.sum(),
                grid=grid, edges=edges)


def compare(fa, fb):
    dmean = np.abs(fa["lab_mean"] - fb["lab_mean"]) / np.array([50.0, 30.0, 30.0])
    dstd = np.abs(fa["lab_std"] - fb["lab_std"]) / np.array([30.0, 20.0, 20.0])
    pal = max(0.0, 1 - (dmean.mean() * 0.7 + dstd.mean() * 0.3)) ** 2
    inter = float(np.minimum(fa["hist"], fb["hist"]).sum())
    colour = 0.5 * pal + 0.5 * inter
    light = max(0.0, _corr(fa["grid"], fb["grid"]))
    light = 0.75 * light + 0.25 * max(0.0, 1 - abs(fa["lab_mean"][0] - fb["lab_mean"][0]) / 40)
    shape = max(0.0, _corr(fa["edges"], fb["edges"]))
    total = 100 * (0.35 * colour + 0.35 * light + 0.30 * shape)
    return dict(score=round(total, 1), colour=round(100 * colour, 1), light=round(100 * light, 1), shape=round(100 * shape, 1))


def sheet_cells(sheet, cols=10, cell_aspect=None):
    """split a contact sheet into cells; rows follow from the cell aspect (vertical reels: 9:16)"""
    W, H = sheet.size
    cw = W / cols
    if cell_aspect is None:                    # guess the reel aspect: the one that tiles the sheet best
        def err(a):
            r = H / (cw / a)
            return abs(r - round(r)) / max(1, round(r)) if round(r) >= 1 else 9
        cell_aspect = min((9 / 16, 3 / 4, 1.0, 4 / 3, 16 / 9), key=lambda a: (round(err(a), 3), a != 9 / 16))
    ch = cw / cell_aspect
    rows = max(1, int(round(H / ch)))
    ch = H / rows
    cells = []
    for r in range(rows):
        for c in range(cols):
            box = (int(c * cw), int(r * ch), int((c + 1) * cw), int((r + 1) * ch))
            cells.append(((r, c), sheet.crop(box)))
    return cells


def _informative(img):
    a = np.asarray(img.convert("L").resize((16, 16))).astype(np.float64)
    return a.std() > 12 and 15 < a.mean() < 245      # skip black title cards and blank frames


def score(ours_path, ref_path, sheet_cols=0):
    ours = Image.open(ours_path)
    aspect = ours.size[0] / ours.size[1]
    fo = features(ours, aspect)
    if not sheet_cols:
        return dict(compare(fo, features(Image.open(ref_path), aspect)), ref=str(ref_path))
    best = None
    scores = []
    for rc, cell in sheet_cells(Image.open(ref_path), sheet_cols):
        if not _informative(cell):
            continue
        s = compare(fo, features(cell, aspect))
        scores.append(s["score"])
        if best is None or s["score"] > best["score"]:
            best = dict(s, cell=rc)
    if best is None:
        return dict(score=0.0, note="no usable cells")
    best["median_cell_score"] = round(float(np.median(scores)), 1)
    best["ref"] = str(ref_path)
    return best


def score_cell(ours_path, sheet_path, rc, cols=10):
    """closeness to one chosen cell (row, col) of a contact sheet"""
    ours = Image.open(ours_path)
    aspect = ours.size[0] / ours.size[1]
    for k, cell in sheet_cells(Image.open(sheet_path), cols):
        if k == tuple(rc):
            return dict(compare(features(ours, aspect), features(cell, aspect)), cell=list(rc))
    raise ValueError(f"no cell {tuple(rc)} in {sheet_path}: grid is {k[0] + 1} rows x {cols} cols")


def save_cell(sheet_path, rc, out_path, cols=10, height=640):
    """crop one cell, enlarged, to look at it (never commit or publish it: third-party frame)"""
    for k, cell in sheet_cells(Image.open(sheet_path), cols):
        if k == tuple(rc):
            w, h = cell.size
            cell.resize((int(w * height / h), height), Image.LANCZOS).save(out_path)
            return out_path


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("ours"); ap.add_argument("ref"); ap.add_argument("--sheet", type=int, default=0)
    a = ap.parse_args()
    print(json.dumps(score(a.ours, a.ref, a.sheet)))
