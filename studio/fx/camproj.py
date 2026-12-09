"""Project world points (metres, Blender axes) to 0..1 screen positions through a layout camera.

Matches studio/tools/layout_blender.py: camera at `pos` looking at `look_at` (track -Z, up Y, so the frame's up is as
close to world +Z as possible), then rolled about its view axis; focal length `lens_mm` on a 36 mm sensor width
(sensor fit horizontal for 16:9 frames). Returns (u, v) with u to the right and v down, plus the depth in metres.
"""
import math

import numpy as np


class Cam:
    def __init__(self, pos, look_at, lens_mm, roll_deg=0.0, aspect=16 / 9, sensor_w=36.0):
        self.pos = np.array(pos, float)
        f = np.array(look_at, float) - self.pos
        f /= np.linalg.norm(f)
        r = np.cross(f, [0.0, 0.0, 1.0])
        if np.linalg.norm(r) < 1e-6:                     # looking straight down or up: pick world +Y as up
            r = np.cross(f, [0.0, 1.0, 0.0])
        r /= np.linalg.norm(r)
        u = np.cross(r, f)
        a = math.radians(roll_deg)                       # roll about the view axis (counter-clockwise on screen)
        self.right = r * math.cos(a) + u * math.sin(a)
        self.up = -r * math.sin(a) + u * math.cos(a)
        self.fwd = f
        self.k = lens_mm / sensor_w                      # focal length in frame widths
        self.aspect = aspect

    @classmethod
    def from_json(cls, c, aspect=16 / 9):
        return cls(c["pos"], c["look_at"], c["lens_mm"], c.get("roll_deg", 0.0), aspect)

    def project(self, p):
        d = np.array(p, float) - self.pos
        z = d @ self.fwd
        if z <= 1e-4:
            return None
        x = (d @ self.right) / z * self.k
        y = (d @ self.up) / z * self.k * self.aspect
        return (0.5 + x, 0.5 - y, z)

    def uv(self, p):
        q = self.project(p)
        return None if q is None else (q[0], q[1])

    def size_at(self, p, metres):
        """screen height fraction that `metres` covers at the depth of p (for sizing effects)"""
        q = self.project(p)
        return 0.0 if q is None else metres / q[2] * self.k * self.aspect
