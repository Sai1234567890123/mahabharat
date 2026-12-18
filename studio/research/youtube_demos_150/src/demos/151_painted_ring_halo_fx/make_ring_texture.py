"""Generate a painted-looking concentric ring texture with alpha (study 151 demo). Python 3 + Pillow.

python make_ring_texture.py --out halo_rings.png [--size 1024] [--seed 7]
"""
import argparse
import math
import random

from PIL import Image, ImageChops, ImageDraw, ImageFilter

# (radius 0-1, width 0-1, hex colour, opacity 0-1, wobble 0-1) from the inside out; bible gold family
RINGS = [
    (0.20, 0.035, "#FFF6DC", 0.95, 0.10),   # bright inner edge (his white ring)
    (0.26, 0.060, "#FFE9A8", 0.80, 0.25),   # white-gold light
    (0.34, 0.070, "#FFB02E", 0.55, 0.40),   # solar gold
    (0.44, 0.080, "#D9A21B", 0.35, 0.60),   # carved gold, fading
    (0.56, 0.100, "#F4E6C8", 0.18, 0.80),   # cream wisps
]


def hex_rgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


def ring_layer(size, r, w, colour, alpha, wobble, rng):
    """One ring as soft brush dabs around a circle (rather than a perfect vector ring)."""
    lay = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    c = size / 2
    n = int(400 + 600 * r)
    phase = rng.random() * math.tau
    for i in range(n):
        t = i / n * math.tau
        rr = (r + wobble * 0.02 * math.sin(3 * t + phase) + rng.gauss(0, w * 0.15)) * c
        x, y = c + rr * math.cos(t), c + rr * math.sin(t)
        s = w * c * (0.35 + 0.3 * rng.random())
        a = int(255 * alpha * (0.5 + 0.5 * rng.random()))
        d.ellipse((x - s, y - s, x + s, y + s), fill=hex_rgb(colour) + (a,))
    return lay.filter(ImageFilter.GaussianBlur(w * c * 0.25))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="halo_rings.png")
    ap.add_argument("--size", type=int, default=1024)
    ap.add_argument("--seed", type=int, default=7)
    a = ap.parse_args()
    rng = random.Random(a.seed)
    img = Image.new("RGBA", (a.size, a.size), (0, 0, 0, 0))
    for r, w, col, op, wob in reversed(RINGS):          # paint back to front, like his layer stack
        img = Image.alpha_composite(img, ring_layer(a.size, r, w, col, op, wob, rng))
    # noise pass: break up banding in the alpha (his Filters > Noise, then blur)
    noise = Image.effect_noise((a.size, a.size), 40).filter(ImageFilter.GaussianBlur(2))
    alpha = ImageChops.multiply(img.getchannel("A"), noise.point(lambda v: 160 + v * 95 // 255))
    img.putalpha(alpha)
    img.save(a.out)
    print("wrote", a.out)


if __name__ == "__main__":
    main()
