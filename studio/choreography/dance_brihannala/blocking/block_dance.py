"""Brihannala's Lesson (S4E15 sc03, shot E15-03-01): animation blocking for six dancers, 75 s at 24 fps (frames 1-1800).

Run (headless, Blender 5.3 bpy module):
    python3 block_dance.py [--out /mnt/project-files/choreography] [--no-fbx]

What it does
  1. builds one armature per dancer with the repo's stand-in builder
     (studio/tools/moves_automation/retarget_freemocap_10moves.build_standin_rig: Rigify FK names, 4x3 finger bones
     and a 3-bone thumb per hand), scaled to each dancer's height, plus proxy capsule meshes and a long skirt cone
     (modest full costume) parented to the bones;
  2. blocks the dance on the music grid (96 BPM, 8 counts per 5.0 s cycle, 15 cycles) from the shared brief's
     beats D1-D5 (or from moves.json next to this folder when it exists: see load_moves());
  3. keys every frame (object travel + yaw, torso height, FK bone rotations, finger curls for the hastas);
  4. checks: stamps land within 1 frame of their counts, dancers never closer than 0.6 m, feet never below the floor;
  5. saves the .blend, one FBX per dancer and a JSON check report.

Conventions: metres, Z up, rig front -Y (the stand-in's), world floor z=0, formation centre at the origin.
Teacher and pupil only: no hip isolations, no body-focused poses; the hips bone is never animated.
"""
from __future__ import annotations

import argparse
import json
import math
import pathlib
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[3]
sys.path.insert(0, str(REPO / "studio" / "tools" / "moves_automation"))

FPS = 24
F_START, F_END = 1, 1800
CYCLE = 5.0
COUNT = CYCLE / 8                      # 0.625 s = 15 frames at 24 fps (96 BPM)


def frame_of(t):
    return F_START + int(round(t * FPS))


def count_time(cycle, count):
    """cycle 1..15, count 1..8 (count 1 = the sam)"""
    return (cycle - 1) * CYCLE + (count - 1) * COUNT


# ----------------------------------------------------------------------------------------------- vocabulary
# arm lines: unit directions (upper arm, forearm, hand) for the LEFT arm in the body frame (front -Y, left +X, up Z);
# the right arm mirrors X.
ARMS = {
    "rest":   [(0.25, 0.0, -1.0), (0.15, -0.15, -1.0), (0.10, -0.15, -1.0)],
    "anjali": [(0.35, -0.35, -0.85), (-0.90, -0.45, 0.35), (-0.15, -0.20, 1.0)],      # palms joined at the chest
    "clap_open": [(0.35, -0.35, -0.85), (-0.45, -0.80, 0.30), (-0.10, -0.40, 1.0)],
    "natya":  [(1.0, 0.0, -0.05), (0.85, -0.45, 0.05), (0.30, -0.20, 1.0)],            # natyarambha: shoulder-high line
    "droop":  [(0.80, 0.0, -0.60), (0.60, -0.30, -0.75), (0.40, -0.20, -0.90)],        # the slip: elbow dropped
    "up":     [(0.55, -0.15, 0.80), (0.35, -0.25, 0.90), (0.30, -0.40, 0.85)],         # raised diagonal (alapadma)
    "chest":  [(0.40, -0.30, -0.85), (-0.60, -0.75, 0.25), (-0.20, -0.30, 0.95)],      # hasta held before the chest
    "front":  [(0.25, -0.97, 0.05), (0.05, -1.0, 0.10), (0.0, -0.40, 0.90)],           # both arms forward
    "point":  [(0.30, -0.90, -0.20), (0.10, -1.0, -0.05), (0.0, -1.0, 0.10)],          # teacher indicates the line
    "walk":   [(0.15, 0.0, -1.0), (0.10, -0.25, -1.0), (0.10, -0.25, -1.0)],
}
# hastas: curl per finger joint (index, middle, ring, little, thumb), radians
HASTAS = {
    "pataka":    (0.0, 0.0, 0.0, 0.0, 0.2),
    "tripataka": (0.0, 0.0, 0.9, 0.0, 0.2),
    "alapadma":  (0.10, 0.25, 0.40, 0.55, 0.10),
    "mayura":    (0.0, 0.0, 0.95, 0.0, 0.65),
    "mushti":    (1.2, 1.2, 1.2, 1.2, 0.6),
    "relaxed":   (0.25, 0.30, 0.35, 0.40, 0.20),
}
FINGERS = ("f_index", "f_middle", "f_ring", "f_pinky", "thumb")

# phrase P (8 counts): (left arm, right arm, left hasta, right hasta, stamping foot)
PHRASE = [
    ("natya", "natya", "pataka", "pataka", "R"),
    ("natya", "natya", "pataka", "pataka", "L"),
    ("up", "chest", "alapadma", "mayura", "R"),
    ("up", "chest", "alapadma", "mayura", "L"),
    ("chest", "up", "mayura", "alapadma", "R"),
    ("chest", "up", "mayura", "alapadma", "L"),
    ("front", "front", "tripataka", "tripataka", "R"),
    ("natya", "natya", "pataka", "pataka", "L"),
]

DANCERS = [  # name, height m, start xy, start facing (unit xy), proxy colour (RGB 0-1)
    ("brihannala", 1.80, (0.0, 3.0), (0.0, -1.0), (0.55, 0.55, 0.60)),   # neutral proxy (costume not approved yet)
    ("maiden_1", 1.55, (-2.0, -1.0), (0.0, 1.0), (0.85, 0.65, 0.45)),
    ("maiden_2", 1.57, (-1.0, -1.0), (0.0, 1.0), (0.55, 0.75, 0.70)),
    ("uttara", 1.58, (0.0, -1.0), (0.0, 1.0), (0.72, 0.62, 0.85)),       # pale lilac
    ("maiden_3", 1.60, (1.0, -1.0), (0.0, 1.0), (0.85, 0.75, 0.50)),
    ("maiden_4", 1.56, (2.0, -1.0), (0.0, 1.0), (0.60, 0.70, 0.85)),
]
GIRLS = [d[0] for d in DANCERS[1:]]


def yaw_of(f):
    """object yaw so the rig's front (-Y) points along f"""
    return math.atan2(f[0], -f[1])


def smooth(u):
    u = min(max(u, 0.0), 1.0)
    return u * u * (3 - 2 * u)


class Track:
    """keys (t, value) reached AT t; the move toward a key starts `lead` s before it (or at the previous key)"""

    def __init__(self, value, lead=None):
        self.keys = [(-1.0, np.asarray(value, float))]
        self.lead = lead

    def key(self, t, value, lead="default"):
        self.keys.append((t, np.asarray(value, float), self.lead if lead == "default" else lead))
        return self

    def sample(self, t):
        ks = sorted(self.keys[1:], key=lambda k: k[0])
        prev_t, prev_v = self.keys[0][0], self.keys[0][1]
        for kt, kv, lead in ks:
            if t < kt:
                start = prev_t if lead is None else max(prev_t, kt - lead)
                if t <= start:
                    return prev_v
                return prev_v + (kv - prev_v) * smooth((t - start) / (kt - start))
            prev_t, prev_v = kt, kv
        return prev_v


class Dancer:
    def __init__(self, name, height, xy, facing, colour):
        self.name, self.height, self.colour = name, height, colour
        self.pos = Track(xy)                                # world xy
        self.yaw = Track([yaw_of(facing)])
        self.drop = Track([0.0], lead=0.35)                 # aramandi depth, fraction of height
        self.stance = Track([0.0], lead=0.35)               # 0 samapada (feet together) .. 1 aramandi (turned out)
        self.arms = Track(arm_vec("rest", "rest"), lead=0.30)
        self.hasta = Track(hasta_vec("relaxed", "relaxed"), lead=0.25)
        self.head = Track([0.0, 0.0], lead=0.2)             # sideways tilt, nod (rad)
        self.stamps = []                                    # (t, side, lift fraction of height, rise time s)
        self.walk = []                                      # (t0, t1): small alternating steps while travelling

    # vocabulary helpers ---------------------------------------------------------------------------------------
    def pose(self, t, armL, armR, hL, hR, lead=None):
        self.arms.key(t, arm_vec(armL, armR), **({} if lead is None else {"lead": lead}))
        self.hasta.key(t, hasta_vec(hL, hR))

    def aramandi(self, t, depth=0.095, lead=0.4):
        self.drop.key(t, [depth], lead=lead); self.stance.key(t, [1.0], lead=lead)

    def stand(self, t, lead=0.4):
        self.drop.key(t, [0.0], lead=lead); self.stance.key(t, [0.0], lead=lead)

    def stamp(self, t, side, lift=0.055, rise=0.30):
        self.stamps.append((t, side, lift, rise))

    def move(self, t0, t1, xy):
        self.pos.key(t0, self.pos.sample(t0), lead=0.0)
        self.pos.key(t1, xy, lead=None)

    def face(self, t0, t1, f=None, yaw=None):
        y0 = float(self.yaw.sample(t0)[0])
        y1 = yaw_of(f) if yaw is None else yaw
        if yaw is None:                                     # shortest way round
            y1 = y0 + (y1 - y0 + math.pi) % (2 * math.pi) - math.pi
        self.yaw.key(t0, [y0], lead=0.0)
        self.yaw.key(t1, [y1], lead=None)

    def phrase(self, t0, speed=1.0, counts=range(8), mirror=False, slip=None):
        """phrase P from t0; speed 2 = double time; slip: counts where the right arm droops"""
        d = COUNT / speed
        for i in counts:
            aL, aR, hL, hR, foot = PHRASE[i]
            if mirror:
                aL, aR, hL, hR, foot = aR, aL, hR, hL, ("L" if foot == "R" else "R")
            if slip and i in slip:
                aR = "droop"
            t = t0 + (i - counts[0]) * d
            self.pose(t, aL, aR, hL, hR, lead=min(0.3, d * 0.8))
            self.stamp(t, foot, lift=0.055 if speed == 1 else 0.04, rise=min(0.30, d * 0.75))

    def claps(self, t0, n, every=COUNT):
        for i in range(n):
            t = t0 + i * every
            self.arms.key(t, arm_vec("anjali", "anjali"), lead=min(0.12, every * 0.4))
            self.arms.key(t + every * 0.5, arm_vec("clap_open", "clap_open"), lead=None)
            self.head.key(t, [0.0, 0.08], lead=0.12); self.head.key(t + every * 0.5, [0.0, 0.0], lead=None)
            self.hasta.key(t, hasta_vec("pataka", "pataka"))
        return t0 + n * every


def arm_vec(a, b):
    return np.concatenate([np.ravel(ARMS[a]), np.ravel(ARMS[b])])


def hasta_vec(a, b):
    return np.array(HASTAS[a] + HASTAS[b], float)


# ----------------------------------------------------------------------------------------------- choreography
def load_moves():
    p = HERE.parent / "moves.json"
    if p.exists():
        try:
            return json.loads(p.read_text())
        except Exception:
            return None
    return None


def choreograph(moves=None):
    """returns {name: Dancer}. Beat skeleton D1-D5 from the shared brief (times in seconds)."""
    D = {n: Dancer(n, h, xy, f, c) for n, h, xy, f, c in DANCERS}
    B, U = D["brihannala"], D["uttara"]
    girls = [D[n] for n in GIRLS]
    c = count_time

    # ---- D1 0-10 s (cycles 1-2): invocation. Brihannala claps every count and recites (head nods).
    B.claps(c(1, 1), 16)
    for g in girls:
        g.pose(0.0, "anjali", "anjali", "pataka", "pataka", lead=0.0)        # stillness, palms joined
        g.pose(c(1, 1) + 0.01, "anjali", "anjali", "pataka", "pataka")
        for k, tilt in zip((5, 6, 7, 8), (0.18, -0.18, 0.18, 0.0)):         # neck slides on counts 5-8
            g.head.key(c(1, k), [tilt, 0.0])
        # hands: open into the natyarambha line, then hastas count by count, sinking into aramandi
        seq = ["pataka", "alapadma", "mayura", "pataka", "alapadma", "mayura", "tripataka", "pataka"]
        for k, h in enumerate(seq, start=1):
            g.pose(c(2, k), "natya", "natya", h, h)
        g.aramandi(c(2, 5), depth=0.08, lead=1.2)
        g.stand(c(3, 1), lead=0.6)
        g.pose(c(3, 1), "rest", "rest", "relaxed", "relaxed", lead=0.5)

    # ---- D2 10-30 s (cycles 3-6): teaching
    # cycle 3: Brihannala demonstrates the phrase in aramandi; the girls watch
    B.aramandi(c(3, 1), lead=0.45)
    B.phrase(c(3, 1))
    B.stand(c(4, 1), lead=0.4)
    # cycle 4: Uttara mirrors (left-right swapped, as seen across the room); Brihannala keeps time
    B.claps(c(4, 1), 6)
    U.aramandi(c(4, 1), lead=0.45)
    U.phrase(c(4, 1), mirror=True)
    # Brihannala walks over to Uttara's side (count 7 of cycle 4 .. count 3 of cycle 5)
    corr = (-0.62, -0.22)
    B.pose(c(4, 7), "walk", "walk", "relaxed", "relaxed")
    B.move(c(4, 7), c(5, 3), corr)
    B.walk.append((c(4, 7), c(5, 3)))
    B.face(c(4, 7), c(4, 7) + 0.5, f=(corr[0] - 0.0, corr[1] - 3.0))
    B.face(c(5, 2), c(5, 3), f=(-corr[0], -1.0 - corr[1]))                # turn to Uttara
    # cycle 5: the slip (right arm line droops on counts 1-2), a quiet correction, Uttara fixes it on count 6
    U.phrase(c(5, 1), mirror=True, counts=range(2), slip={0, 1})
    U.pose(c(5, 3), "natya", "droop", "pataka", "pataka")                 # holds and listens
    B.pose(c(5, 4), "natya", "natya", "pataka", "pataka")                 # shows the correct line herself
    B.pose(c(5, 5), "natya", "point", "pataka", "pataka")                 # indicates the elbow height
    B.head.key(c(5, 5), [0.10, 0.12]); B.head.key(c(5, 7), [0.0, 0.0])
    B.pose(c(5, 7), "anjali", "anjali", "pataka", "pataka")               # steps back mentally: hands together
    U.pose(c(5, 6), "natya", "natya", "pataka", "pataka")                 # the line is lifted
    U.phrase(c(5, 7), mirror=True, counts=range(6, 8))
    # cycle 6: clean repeat by Uttara; Brihannala goes to the side wall (left of frame) and keeps time
    U.phrase(c(6, 1), mirror=True)
    U.stand(c(7, 1), lead=0.4)
    side = (-3.0, 1.3)
    B.pose(c(6, 1), "walk", "walk", "relaxed", "relaxed")
    B.face(c(6, 1), c(6, 1) + 0.6, f=(side[0] - corr[0], side[1] - corr[1]))
    B.move(c(6, 1), c(6, 5), side)
    B.walk.append((c(6, 1), c(6, 5)))
    B.face(c(6, 4), c(6, 5) + 0.3, f=(0.0 - side[0], -1.0 - side[1]))
    B.claps(c(6, 5) + 0.3 * 0 + 0.0, 4)

    # ---- D3 30-55 s (cycles 7-11): ensemble, line -> V -> circle, double time from 40 s
    B.claps(c(7, 1), 16)                                                   # cycles 7-8 at the count
    B.claps(c(9, 1), 48, every=COUNT / 2)                                  # cycles 9-11 double time
    line = {n: (x, -1.0) for n, x in zip(GIRLS, (-2.0, -1.0, 0.0, 1.0, 2.0))}
    vee = {"maiden_1": (-2.2, -1.7), "maiden_2": (-1.1, -0.95), "uttara": (0.0, -0.2),
           "maiden_3": (1.1, -0.95), "maiden_4": (2.2, -1.7)}
    cen, r = (0.0, -1.2), 1.5
    ang = {"uttara": 90, "maiden_2": 162, "maiden_1": 234, "maiden_4": 306, "maiden_3": 18}
    circ = {n: (cen[0] + r * math.cos(math.radians(a)), cen[1] + r * math.sin(math.radians(a))) for n, a in ang.items()}
    arc = {"maiden_1": (-2.4, -1.5), "maiden_2": (-1.25, -0.9), "uttara": (0.0, -0.4),
           "maiden_3": (1.25, -0.9), "maiden_4": (2.4, -1.5)}
    for g in girls:
        n = g.name
        g.aramandi(c(7, 1), lead=0.45)
        g.phrase(c(7, 1))                                                   # cycle 7: line, at the count
        g.phrase(c(8, 1), counts=range(2))                                  # cycle 8 counts 1-2: travel to the V
        g.move(c(8, 1) - 0.3, c(8, 3), vee[n])
        g.phrase(c(8, 3), counts=range(2, 8))
        for k in range(4):                                                  # 40-45 s: V, double time (twice)
            pass
        g.phrase(c(9, 1), speed=2); g.phrase(c(9, 5), speed=2)
        g.move(c(10, 1) - 0.15, c(10, 3), circ[n])                          # 45-46.25: to the circle
        g.face(c(10, 1), c(10, 3), f=(cen[0] - circ[n][0], cen[1] - circ[n][1]))
        g.phrase(c(10, 1), speed=2); g.phrase(c(10, 5), speed=2)
        g.face(c(11, 1), c(11, 3), f=(0.0, 1.0))                            # open the circle to the front
        g.phrase(c(11, 1), speed=2); g.phrase(c(11, 5), speed=2)

        # ---- D4 55-70 s (cycles 12-14): rapid footwork, turns, final pose on the sam at 70.0 s
        g.move(c(12, 1) - 0.1, c(12, 3), arc[n])
        g.pose(c(12, 1), "natya", "natya", "pataka", "pataka")
        for i in range(16):                                                 # 55-60: stamps every half count
            t = c(12, 1) + i * COUNT / 2
            g.stamp(t, "R" if i % 2 == 0 else "L", lift=0.04, rise=0.22)
        g.phrase(c(13, 1), speed=2, counts=range(8))                        # 60-62.5 phrase double time
        g.stand(c(13, 5), lead=0.25)
        g.pose(c(13, 5), "up", "natya", "alapadma", "pataka")
        g.face(c(13, 5), c(13, 7), yaw=float(g.yaw.sample(c(13, 5))[0]) + 2 * math.pi)   # turn 1
        g.aramandi(c(13, 7), lead=0.25)
        for i in range(4):
            g.stamp(c(13, 7) + i * COUNT / 2, "R" if i % 2 == 0 else "L", lift=0.04, rise=0.22)
        g.stand(c(14, 1), lead=0.25)
        g.pose(c(14, 1), "natya", "up", "pataka", "alapadma")
        g.face(c(14, 1), c(14, 3), yaw=float(g.yaw.sample(c(14, 1))[0]) - 2 * math.pi)   # turn 2 (other way)
        g.aramandi(c(14, 3), lead=0.25)
        g.pose(c(14, 3), "natya", "natya", "pataka", "pataka")
        for i in range(4):
            g.stamp(c(14, 3) + i * COUNT / 2, "R" if i % 2 == 0 else "L", lift=0.04, rise=0.22)
        g.stamp(c(14, 6), "R", lift=0.05, rise=0.3); g.stamp(c(14, 8), "L", lift=0.05, rise=0.3)
        # final pose, reached exactly at 70.0 s with a stamp on the sam
        left = arc[n][0] < -0.1
        fin = ("natya", "up", "pataka", "alapadma") if left else ("up", "natya", "alapadma", "pataka")
        g.arms.key(c(15, 1), arm_vec(fin[0], fin[1]), lead=1.2)
        g.hasta.key(c(15, 1), hasta_vec(fin[2], fin[3]), lead=1.2)
        g.drop.key(c(15, 1), [0.12], lead=1.2)
        g.head.key(c(15, 1), [0.12 if left else -0.12, 0.0], lead=1.0)
        g.stamp(c(15, 1), "R", lift=0.06, rise=0.35)
        g.arms.key(F_END / FPS, arm_vec(fin[0], fin[1]))                     # held tableau

    # Brihannala D4-D5: double-time claps to the sam, then hands to the chest, a small nod (quiet pride)
    B.claps(c(12, 1), 48, every=COUNT / 2)
    B.claps(c(15, 1), 1)
    B.pose(c(15, 3), "anjali", "anjali", "pataka", "pataka", lead=0.8)
    B.head.key(c(15, 3), [0.06, 0.10], lead=0.8); B.head.key(c(15, 7), [0.06, 0.0], lead=1.0)
    for g in girls:   # the girls' facing at the end of D3 is +Y; make sure the yaw track holds before turns
        pass
    if moves:
        apply_moves(D, moves)
    return D


MOVES_IDS = {"BRI": "brihannala", "UTT": "uttara", "M1": "maiden_1", "M2": "maiden_2", "M3": "maiden_3", "M4": "maiden_4"}
HASTA_MAP = {"pataka": "pataka", "tripataka": "tripataka", "alapadma": "alapadma", "mayura": "mayura",
             "anjali": "pataka", "hamsasya": "tripataka", "kapittha": "mushti", "pushpaputa": "alapadma",
             "pataka (swastika)": "pataka", "finger count": "relaxed"}


POSE_ARMS = {  # moves.json pose -> (left arm line, right arm line, aramandi?)
    "SAMA_ANJALI": ("anjali", "anjali", 0), "SAMA_REST": ("rest", "rest", 0), "SAMA_SHOW": ("natya", "natya", 0),
    "SAMA_SHOW_MAYURA": ("chest", "natya", 0), "ARA_NATYARAMBHA": ("natya", "natya", 1),
    "ARA_TRIPATAKA_R": ("natya", "front", 1), "ARA_TRIPATAKA_L": ("front", "natya", 1),
    "SIDE_ALAPADMA_R": ("natya", "up", 1), "SIDE_ALAPADMA_L": ("up", "natya", 1), "SLIP_R": ("natya", "droop", 1),
    "PIVOT_KAPITTHA": ("chest", "chest", 1), "TWIST_KAPITTHA": ("chest", "natya", 1),
    "ARA_MAYURA_R": ("natya", "chest", 1), "ARA_MAYURA_L": ("chest", "natya", 1), "MARK_HANDS": ("rest", "rest", 0),
    "CHASA_GLIDE": ("natya", "natya", 0), "KUDITTA_UP": ("natya", "natya", 1), "KUDITTA_DOWN": ("natya", "natya", 1),
    "BHRAMARI": ("up", "natya", 0), "TIR_SWASTIKA": ("front", "front", 1), "TIR_OPEN": ("natya", "natya", 1),
    "FINAL_CENTRE": ("up", "up", 1), "FINAL_KNEEL_L": ("up", "natya", 1), "FINAL_KNEEL_R": ("natya", "up", 1),
    "FINAL_STAND_L": ("up", "natya", 1), "FINAL_STAND_R": ("natya", "up", 1), "RELEASE": ("anjali", "anjali", 0),
    "BRI_TALI": ("anjali", "anjali", 0), "BRI_COUNT": ("clap_open", "clap_open", 0), "BRI_WAVE": ("rest", "natya", 0),
    "BRI_WALK": ("walk", "walk", 0), "BRI_CORRECT": ("natya", "point", 0), "BRI_PRIDE": ("anjali", "anjali", 0),
}


def apply_moves(D, moves):
    """follow moves.json (written by the choreography worker): its per-count floor positions, facings and hastas
    replace the brief-only blocking; arm lines, stamps and aramandi depth stay from choreograph().
    moves.json facing_deg: 0 = +X, counter-clockwise; a BHRAMARI pose adds one full turn."""
    keys = moves.get("keys", {})
    for mid, name in MOVES_IDS.items():
        if mid not in keys or name not in D:
            continue
        dr = D[name]
        ks = sorted(keys[mid], key=lambda k: k["t"])
        dr.pos = Track(ks[0]["pos"][:2]); dr.yaw = Track([0.0]); arms_keys = []
        prev_y, spin = None, 0.0
        for k in ks:
            dr.pos.key(k["t"], k["pos"][:2], lead=None)
            a = math.radians(k.get("facing_deg", 90.0))
            y = yaw_of((math.cos(a), math.sin(a)))
            if prev_y is not None:
                y = prev_y + (y - prev_y + math.pi) % (2 * math.pi) - math.pi
            if "BHRAMARI" in str(k.get("pose", "")) and prev_y is not None:
                y += 2 * math.pi
            prev_y = y
            dr.yaw.key(k["t"], [y], lead=None)
            pa = POSE_ARMS.get(str(k.get("pose", "")))
            if pa:
                arms_keys.append((k["t"], pa))
            h = k.get("hands") or {}
            if h:
                hl = HASTA_MAP.get(str(h.get("L", "")).lower()); hr = HASTA_MAP.get(str(h.get("R", "")).lower())
                if hl and hr:
                    # moves.json +x is the dancer's right; our L/R are the dancer's own sides, same naming
                    dr.hasta.key(k["t"], hasta_vec(hl, hr))
        dr.yaw.keys[0] = (-1.0, np.asarray([float(dr.yaw.keys[1][1][0])]))
        if arms_keys:   # arm lines and aramandi follow the moves.json poses (stamps stay on the counts)
            dr.arms = Track(arm_vec(*arms_keys[0][1][:2]), lead=0.30)
            dr.drop = Track([0.0], lead=0.35); dr.stance = Track([0.0], lead=0.35)
            for t, (aL, aR, ara) in arms_keys:
                dr.arms.key(t, arm_vec(aL, aR))
                depth = (0.12 if t >= 69.99 and ara else 0.095) if ara else 0.0
                dr.drop.key(t, [depth]); dr.stance.key(t, [float(ara)])
        if mid in moves.get("meta", {}).get("dancers", {}):
            dr.height = float(moves["meta"]["dancers"][mid].get("height_m", dr.height))


# ----------------------------------------------------------------------------------------------- maths
def swing(u, v):
    u = u / np.linalg.norm(u); v = v / np.linalg.norm(v)
    c = float(np.dot(u, v)); ax = np.cross(u, v); s = np.linalg.norm(ax)
    if s < 1e-9:
        if c > 0:
            return np.eye(3)
        p = np.cross(u, [1, 0, 0]) if abs(u[0]) < 0.9 else np.cross(u, [0, 1, 0])
        return rot(p / np.linalg.norm(p), math.pi)
    return rot(ax / s, math.atan2(s, c))


def rot(axis, a):
    x, y, z = axis; c, s = math.cos(a), math.sin(a); C = 1 - c
    return np.array([[c + x * x * C, x * y * C - z * s, x * z * C + y * s],
                     [y * x * C + z * s, c + y * y * C, y * z * C - x * s],
                     [z * x * C - y * s, z * y * C + x * s, c + z * z * C]])


def rotz(a):
    return rot(np.array([0.0, 0.0, 1.0]), a)


def to_quat(R):
    w = math.sqrt(max(0.0, 1 + R[0, 0] + R[1, 1] + R[2, 2])) / 2
    x = math.sqrt(max(0.0, 1 + R[0, 0] - R[1, 1] - R[2, 2])) / 2
    y = math.sqrt(max(0.0, 1 - R[0, 0] + R[1, 1] - R[2, 2])) / 2
    z = math.sqrt(max(0.0, 1 - R[0, 0] - R[1, 1] + R[2, 2])) / 2
    x = math.copysign(x, R[2, 1] - R[1, 2]); y = math.copysign(y, R[0, 2] - R[2, 0]); z = math.copysign(z, R[1, 0] - R[0, 1])
    q = np.array([w, x, y, z]); return q / np.linalg.norm(q)


def two_bone(H, A, l1, l2, pole):
    d = A - H; L = float(np.linalg.norm(d)); L = min(max(L, 1e-4), (l1 + l2) * 0.9995)
    u = d / np.linalg.norm(d)
    a = (l1 * l1 - l2 * l2 + L * L) / (2 * L); h = math.sqrt(max(l1 * l1 - a * a, 0.0))
    p = pole - u * np.dot(pole, u); p = p / np.linalg.norm(p)
    return H + u * a + p * h, H + u * L


# ----------------------------------------------------------------------------------------------- rigs
class RigData:
    def __init__(self, rig):
        self.rig = rig
        B = rig.data.bones
        self.rest = {b.name: np.array(b.matrix_local.to_3x3()) for b in B}
        self.head = {b.name: np.array(b.head_local) for b in B}
        self.tail = {b.name: np.array(b.tail_local) for b in B}
        self.parent = {b.name: (b.parent.name if b.parent else None) for b in B}
        self.rrel = {n: (self.rest[p].T @ self.rest[n] if p else self.rest[n]) for n, p in self.parent.items()}
        self.order = [b.name for b in B]                      # parents come before children in this list
        self.len = {n: float(np.linalg.norm(self.tail[n] - self.head[n])) for n in self.order}


def pose_frame(rd: RigData, k, dr, t):
    """local quaternions for every bone + torso offset, for dancer dr at time t. k = height scale"""
    arms = dr.arms.sample(t); hst = dr.hasta.sample(t)
    drop = float(dr.drop.sample(t)[0]) * dr.height; st = float(dr.stance.sample(t)[0])
    tilt, nod = dr.head.sample(t)
    A, Q = {}, {}
    # feet: stamps and walking steps lift one ankle; it lands exactly at the stamp time
    lift = {"L": 0.0, "R": 0.0}
    for ts, side, lf, rise in dr.stamps:
        if ts - rise <= t <= ts:
            u = (t - ts + rise) / rise
            lift[side] = max(lift[side], lf * dr.height * math.sin(math.pi * u) ** 0.8)
    for t0, t1 in dr.walk:
        if t0 <= t <= t1:
            ph = (t - t0) / 0.42
            side = "L" if int(ph) % 2 == 0 else "R"
            lift[side] = max(lift[side], 0.035 * dr.height * math.sin(math.pi * (ph % 1.0)))
    targets = {}
    for S, sx in (("L", 1.0), ("R", -1.0)):
        base = 0 if S == "L" else 9
        dirs = [np.array(arms[base + 3 * i: base + 3 * i + 3]) * np.array([sx, 1, 1]) for i in range(3)]
        targets[f"upper_arm_fk.{S}"], targets[f"forearm_fk.{S}"], targets[f"hand_fk.{S}"] = dirs
        # legs: hip lowered by the aramandi drop, ankle on the floor (+ lift), knee by two-bone IK
        H = rd.head[f"thigh_fk.{S}"] + np.array([0, 0, -drop])
        a0 = rd.head[f"foot_fk.{S}"]
        ax = a0[0] + sx * st * 0.04 * k
        Aank = np.array([ax, a0[1] + st * 0.03 * k, a0[2] + lift[S]])
        pole = np.array([sx * 0.9 * st, -1.0 + 0.55 * st, 0.0])
        K, Aank = two_bone(H, Aank, rd.len[f"thigh_fk.{S}"], rd.len[f"shin_fk.{S}"], pole)
        targets[f"thigh_fk.{S}"] = K - H
        targets[f"shin_fk.{S}"] = Aank - K
        yaw_out = rotz(sx * math.radians(45) * st)
        targets[f"foot_fk.{S}"] = yaw_out @ (rd.tail[f"foot_fk.{S}"] - rd.head[f"foot_fk.{S}"])
        targets[f"toe_fk.{S}"] = yaw_out @ (rd.tail[f"toe_fk.{S}"] - rd.head[f"toe_fk.{S}"])
    targets["head"] = np.array([math.sin(tilt), -math.sin(nod), math.cos(tilt) * math.cos(nod)])
    curl = {}
    for S, base in (("L", 0), ("R", 5)):
        for i, fn in enumerate(FINGERS):
            for j in ("01", "02", "03"):
                curl[f"{fn}.{j}.{S}"] = float(hst[base + i]) * (0.6 if (fn == "thumb" and j == "01") else 1.0)
    for n in rd.order:
        p = rd.parent[n]
        Ap = A[p] if p else np.eye(3)
        base = Ap @ rd.rrel[n]
        if n in targets:
            Ab = swing(base[:, 1], targets[n]) @ base
            L = rd.rrel[n].T @ Ap.T @ Ab
        elif n in curl:
            L = rot(np.array([1.0, 0, 0]), curl[n])
            Ab = base @ L
        else:
            L = np.eye(3); Ab = base
        A[n] = Ab
        Q[n] = to_quat(L)
    torso_loc = rd.rest["torso"].T @ np.array([0, 0, -drop])
    return Q, torso_loc, lift


def build(out, fbx=True):
    import bpy
    import retarget_core as rc
    import retarget_freemocap_10moves as rf
    from bpy_extras import anim_utils

    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.fps = FPS; sc.frame_start, sc.frame_end = F_START, F_END
    moves = load_moves()
    D = choreograph(moves)
    base = rc.HeroSkeleton()
    rigs = {}
    report = {"moves_json_used": bool(moves), "dancers": {}}
    for name, _h, xy, facing, colour in DANCERS:
        height = D[name].height
        k = height / base.height
        rig = rf.build_standin_rig(base.scaled(k, name), name=f"{name}_rig", with_mesh=False)
        rd = RigData(rig)
        add_costume(bpy, rig, rd, name, k, colour)
        rigs[name] = (rig, rd, k)
    # key every frame through F-curves (fast path)
    frames = np.arange(F_START, F_END + 1)
    world = {}
    for name, (rig, rd, k) in rigs.items():
        dr = D[name]
        act = bpy.data.actions.new(f"{name}_brihannala_lesson")
        rig.animation_data_create()
        slot = act.slots.new(id_type="OBJECT", name=rig.name)
        rig.animation_data.action = act
        rig.animation_data.action_slot = slot
        cb = anim_utils.action_ensure_channelbag_for_slot(act, slot)
        chans = {}

        def ch(path, n, group):
            for i in range(n):
                chans[(path, i)] = (cb.fcurves.new(path, index=i, group_name=group), [])
        ch("location", 3, "object"); ch("rotation_euler", 3, "object")
        ch('pose.bones["torso"].location', 3, "torso")
        for b in rd.order:
            if b == "root" or b.startswith("foot_ik"):
                continue
            ch(f'pose.bones["{b}"].rotation_quaternion', 4, b)
        prevq = {}
        lifts = []
        for f in frames:
            t = (f - F_START) / FPS
            Q, tl, lift = pose_frame(rd, k, dr, t)
            xy = dr.pos.sample(t); yw = float(dr.yaw.sample(t)[0])
            for i, v in enumerate((xy[0], xy[1], 0.0)):
                chans[("location", i)][1].append((f, v))
            for i, v in enumerate((0.0, 0.0, yw)):
                chans[("rotation_euler", i)][1].append((f, v))
            for i in range(3):
                chans[('pose.bones["torso"].location', i)][1].append((f, float(tl[i])))
            for b, q in Q.items():
                key = f'pose.bones["{b}"].rotation_quaternion'
                if (key, 0) not in chans:
                    continue
                if b in prevq and np.dot(prevq[b], q) < 0:
                    q = -q
                prevq[b] = q
                for i in range(4):
                    chans[(key, i)][1].append((f, float(q[i])))
            lifts.append((lift["L"], lift["R"]))
        for (path, i), (fc, pts) in chans.items():
            fc.keyframe_points.add(len(pts))
            fc.keyframe_points.foreach_set("co", [c for p in pts for c in p])
            fc.keyframe_points.foreach_set("interpolation", [1] * len(pts))   # LINEAR
            fc.update()
        for pb in rig.pose.bones:
            pb.rotation_mode = "QUATERNION"
    add_hall(bpy)
    cam = add_camera(bpy)
    # ---------------- evaluate in bpy for the checks (and the playblast data)
    names = list(rigs)
    track = {n: {"torso": [], "ankle": {"L": [], "R": []}, "toe": {"L": [], "R": []}} for n in names}
    bones_cache = {}
    for f in frames:
        sc.frame_set(int(f))
        for n in names:
            rig = rigs[n][0]; M = np.array(rig.matrix_world)
            pbs = rig.pose.bones
            bones_cache.setdefault(n, [])
            row = {}
            for pb in pbs:
                if pb.name.startswith(("foot_ik", "root")):
                    continue
                h = M @ np.append(np.array(pb.head), 1.0); tl = M @ np.append(np.array(pb.tail), 1.0)
                row[pb.name] = (h[:3].round(4).tolist(), tl[:3].round(4).tolist())
            bones_cache[n].append(row)
            track[n]["torso"].append(row["torso"][0])
            for S in "LR":
                track[n]["ankle"][S].append(row[f"foot_fk.{S}"][0])
                track[n]["toe"][S].append(row[f"toe_fk.{S}"][1])
    checks = run_checks(D, rigs, track, frames)
    report["checks"] = checks
    out_blend = out / "blend" / "dance"; out_blend.mkdir(parents=True, exist_ok=True)
    sc.frame_set(frame_of(70.0))
    bpy.ops.wm.save_as_mainfile(filepath=str(out_blend / "brihannala_lesson_blocking.blend"))
    # playblast data: compact json next to the blend
    cams = []
    for f in frames:
        sc.frame_set(int(f)); cams.append(np.array(cam.matrix_world))
    arrays = {"camera": np.array(cams, np.float32), "lens": np.array([cam.data.lens]), "frames": frames}
    meta = {"dancers": names, "bones": {}, "colour": {n: D[n].colour for n in names}, "height": {n: D[n].height for n in names}}
    for n in names:
        bn = list(bones_cache[n][0].keys()); meta["bones"][n] = bn
        arrays[n] = np.array([[row[b] for b in bn] for row in bones_cache[n]], np.float32)   # (F, nb, 2, 3)
    np.savez_compressed(out_blend / "playblast_data.npz", **arrays)
    (out_blend / "playblast_meta.json").write_text(json.dumps(meta))
    if fbx:
        for n in names:
            rig = rigs[n][0]
            for o in bpy.context.view_layer.objects:
                o.select_set(o is rig or o.parent is rig)
            bpy.context.view_layer.objects.active = rig
            try:
                bpy.ops.export_scene.fbx(filepath=str(out_blend / f"{n}_brihannala_lesson.fbx"), use_selection=True,
                                         object_types={"ARMATURE", "MESH"}, add_leaf_bones=False, bake_anim=True,
                                         bake_anim_use_all_actions=False, bake_anim_use_nla_strips=False,
                                         bake_anim_step=1.0, bake_anim_simplify_factor=0.0, axis_forward="-Y", axis_up="Z")
                report["dancers"].setdefault(n, {})["fbx"] = f"{n}_brihannala_lesson.fbx"
            except Exception as e:                                       # keep going; note it in the report
                report["dancers"].setdefault(n, {})["fbx_error"] = str(e)[:200]
    for n in names:
        report["dancers"].setdefault(n, {})["height_m"] = D[n].height
    (out_blend / "blocking_report.json").write_text(json.dumps(report, indent=1))
    return report


def run_checks(D, rigs, track, frames):
    res = {}
    # 1. stamps: the stamping foot's ankle reaches its lowest point (back on the floor) on the stamp frame
    worst, n_st, late = 0, 0, []
    for n, dr in D.items():
        rd = rigs[n][1]; k = rigs[n][2]
        for ts, side, lf, rise in dr.stamps:
            fs = frame_of(ts)
            z = np.array([p[2] for p in track[n]["ankle"][side]])
            floor = rd.head[f"foot_fk.{side}"][2]
            lo = max(F_START, fs - int(rise * FPS) - 1); hi = min(F_END, fs + 3)
            seg = z[lo - F_START: hi - F_START + 1]
            # landing frame = first frame after the peak where the ankle is back within 3 mm of the floor
            pk = int(np.argmax(seg))
            land = next((lo + i for i in range(pk, len(seg)) if seg[i] <= floor + 0.003), None)
            n_st += 1
            if land is None:
                late.append((n, round(ts, 3), "no landing")); worst = max(worst, 99); continue
            err = land - (F_START + ts * FPS)
            worst = max(worst, abs(err))
            if abs(err) > 1.0:
                late.append((n, round(ts, 3), round(err, 2)))
    res["stamps"] = {"count": n_st, "worst_error_frames": round(float(worst), 2), "outside_1_frame": late[:20],
                     "pass": not late}
    # 2. spacing: torso xy distance between every pair, every frame
    names = list(D); P = {n: np.array(track[n]["torso"])[:, :2] for n in names}
    mind, at = 99.0, None
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            d = np.linalg.norm(P[a] - P[b], axis=1); j = int(np.argmin(d))
            if d[j] < mind:
                mind, at = float(d[j]), (a, b, int(frames[j]))
    res["spacing"] = {"min_distance_m": round(mind, 3), "where": at, "pass": mind >= 0.6}
    # 3. feet: ankle never below its rest height, toe tips never below the floor
    lowest, low_at = 9.0, None
    for n in names:
        rd = rigs[n][1]
        for S in "LR":
            za = np.array([p[2] for p in track[n]["ankle"][S]]) - rd.head[f"foot_fk.{S}"][2]
            zt = np.array([p[2] for p in track[n]["toe"][S]])
            m = min(za.min(), zt.min())
            if m < lowest:
                lowest, low_at = float(m), (n, S)
        stand = sum(1 for i in range(len(frames)) if min(track[n]["toe"]["L"][i][2], track[n]["toe"]["R"][i][2]) < 0.03)
        res.setdefault("support", {})[n] = round(stand / len(frames), 3)
    res["feet"] = {"lowest_m": round(lowest, 4), "where": low_at, "pass": lowest > -0.01}
    res["final_pose_frame"] = frame_of(70.0)
    return res


def add_costume(bpy, rig, rd, name, k, colour):
    """capsules per limb, a fitted top and a long skirt cone (ankle length), parented to bones"""
    import bmesh
    from mathutils import Matrix, Vector
    mat = bpy.data.materials.new(f"{name}_proxy"); mat.diffuse_color = (*colour, 1.0)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = (*colour, 1.0); bsdf.inputs["Roughness"].default_value = 0.7
    skin = bpy.data.materials.new(f"{name}_skin")
    skin.use_nodes = True
    sb = skin.node_tree.nodes.get("Principled BSDF")
    tone = (0.55, 0.38, 0.25) if name != "brihannala" else (0.50, 0.36, 0.25)
    if sb:
        sb.inputs["Base Color"].default_value = (*tone, 1.0)
    skin.diffuse_color = (*tone, 1.0)

    def cyl(nm, bone, r1, r2, length, m, offset=(0, 0, 0), axis="Y", segs=12):
        me = bpy.data.meshes.new(nm); bm = bmesh.new()
        bmesh.ops.create_cone(bm, cap_ends=True, segments=segs, radius1=r1, radius2=r2, depth=length)
        # cone is along Z centred at 0: move so it spans 0..length (along +Y bone axis or -Z for skirts)
        if axis == "Y":
            bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(-math.pi / 2, 3, "X"))
            bmesh.ops.translate(bm, verts=bm.verts, vec=Vector((0, length / 2, 0)))
        bm.to_mesh(me); bm.free()
        ob = bpy.data.objects.new(nm, me); bpy.context.scene.collection.objects.link(ob)
        me.materials.append(m)
        for p in me.polygons:
            p.use_smooth = True
        ob.parent = rig; ob.parent_type = "BONE"; ob.parent_bone = bone
        L = rd.len[bone]
        ob.matrix_parent_inverse = Matrix.Identity(4)
        ob.matrix_basis = Matrix.Translation((0, -L, 0)) @ Matrix.Translation(offset)
        return ob

    def sphere(nm, bone, r, m, at=0.5):
        me = bpy.data.meshes.new(nm); bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=12, v_segments=8, radius=r)
        bm.to_mesh(me); bm.free()
        for p in me.polygons:
            p.use_smooth = True
        ob = bpy.data.objects.new(nm, me); bpy.context.scene.collection.objects.link(ob); me.materials.append(m)
        ob.parent = rig; ob.parent_type = "BONE"; ob.parent_bone = bone
        L = rd.len[bone]; ob.matrix_basis = Matrix.Translation((0, -L + L * at, 0))
        return ob

    for S in "LR":
        cyl(f"{name}_uarm.{S}", f"upper_arm_fk.{S}", 0.042 * k, 0.034 * k, rd.len[f"upper_arm_fk.{S}"], mat)
        cyl(f"{name}_farm.{S}", f"forearm_fk.{S}", 0.032 * k, 0.025 * k, rd.len[f"forearm_fk.{S}"], skin)
        cyl(f"{name}_hand.{S}", f"hand_fk.{S}", 0.022 * k, 0.018 * k, rd.len[f"hand_fk.{S}"], skin, segs=8)
        for fn in FINGERS:
            for j in ("01", "02", "03"):
                b = f"{fn}.{j}.{S}"
                cyl(f"{name}_{b}", b, 0.0075 * k, 0.0065 * k, rd.len[b], skin, segs=6)
        cyl(f"{name}_thigh.{S}", f"thigh_fk.{S}", 0.065 * k, 0.05 * k, rd.len[f"thigh_fk.{S}"], mat)
        cyl(f"{name}_shin.{S}", f"shin_fk.{S}", 0.045 * k, 0.035 * k, rd.len[f"shin_fk.{S}"], mat)
        cyl(f"{name}_foot.{S}", f"foot_fk.{S}", 0.035 * k, 0.03 * k, rd.len[f"foot_fk.{S}"], skin, segs=8)
        cyl(f"{name}_toe.{S}", f"toe_fk.{S}", 0.03 * k, 0.025 * k, rd.len[f"toe_fk.{S}"], skin, segs=8)
    # torso: a fitted top from the waist to the shoulders, on the chest bone (world-aligned rest: x=X, y=Y, z=Z)
    hc = (rd.head["thigh_fk.L"] + rd.head["thigh_fk.R"]) / 2
    sh_z = rd.head["upper_arm_fk.L"][2]
    top_len = sh_z - (hc[2] + 0.05 * k)
    t = cyl(f"{name}_top", "chest", 0.13 * k, 0.15 * k, top_len, mat, axis="Z")
    ch = rd.head["chest"]; L = rd.len["chest"]
    t.matrix_basis = Matrix.Translation((0, -L, 0)) @ Matrix.Translation((0, 0, (hc[2] + 0.05 * k + top_len / 2) - ch[2]))
    # long skirt cone on the torso bone (does not follow the legs: modest, ankle length)
    waist = hc[2] + 0.08 * k; hem = 0.07 * k
    s = cyl(f"{name}_skirt", "torso", 0.40 * k, 0.15 * k, waist - hem, mat, axis="Z", segs=20)
    to = rd.head["torso"]; L = rd.len["torso"]
    s.matrix_basis = Matrix.Translation((0, -L, 0)) @ Matrix.Translation((0, 0, (hem + waist) / 2 - to[2]))
    sphere(f"{name}_head", "head", 0.105 * k, skin, at=0.35)


def add_hall(bpy):
    import bmesh
    from mathutils import Vector

    def box(nm, size, loc, col):
        me = bpy.data.meshes.new(nm); bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
        for v in bm.verts:
            v.co = Vector((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2]))
        bm.to_mesh(me); bm.free()
        ob = bpy.data.objects.new(nm, me); ob.location = loc; bpy.context.scene.collection.objects.link(ob)
        m = bpy.data.materials.new(nm + "_m"); m.use_nodes = True
        m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*col, 1)
        m.diffuse_color = (*col, 1); me.materials.append(m)
        return ob
    box("hall_floor", (14, 10, 0.02), (0, 0, -0.01), (0.45, 0.33, 0.22))
    box("hall_back_wall", (14, 0.2, 5), (0, -5.1, 2.5), (0.62, 0.52, 0.40))
    box("hall_left_wall", (0.2, 10, 5), (-7.1, 0, 2.5), (0.60, 0.50, 0.38))
    for x in (-6.2, 6.2):
        for y in (-3.0, 0.0, 3.0):
            box(f"pillar_{x}_{y}", (0.4, 0.4, 4.5), (x, y, 2.25), (0.70, 0.62, 0.50))
    box("bedstead", (2.0, 1.4, 0.55), (-5.8, 4.1, 0.275), (0.30, 0.18, 0.10))       # pays off in sc07
    for x, y in ((-6.9, -2.0), (-6.9, 2.0), (-3.0, -4.95), (3.0, -4.95)):
        box(f"lamp_{x}_{y}", (0.15, 0.15, 0.25), (x, y, 2.2), (1.0, 0.8, 0.4))
        li = bpy.data.lights.new(f"lamp_light_{x}_{y}", "POINT"); li.energy = 250; li.color = (1.0, 0.75, 0.45)
        lo = bpy.data.objects.new(li.name, li); lo.location = (x * 0.97, y * 0.97, 2.3)
        bpy.context.scene.collection.objects.link(lo)
    sun = bpy.data.lights.new("window_sun", "SUN"); sun.energy = 2.5
    so = bpy.data.objects.new("window_sun", sun); so.rotation_euler = (0.9, 0.2, 2.6)
    bpy.context.scene.collection.objects.link(so)


def add_camera(bpy):
    from mathutils import Vector
    cd = bpy.data.cameras.new("cam_front_wide"); cd.lens = 32
    cam = bpy.data.objects.new("cam_front_wide", cd); bpy.context.scene.collection.objects.link(cam)
    bpy.context.scene.camera = cam
    sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y = 640, 360

    def aim(f, loc, tgt):
        cam.location = loc
        cam.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
        cam.keyframe_insert("location", frame=f); cam.keyframe_insert("rotation_euler", frame=f)
    aim(F_START, (2.2, 8.2, 2.5), (0.0, -0.6, 0.9))
    aim(frame_of(70.0), (2.2, 8.2, 2.5), (0.0, -0.6, 0.9))
    aim(F_END, (1.6, 8.2, 2.2), (-3.2, 1.5, 0.8))                # D5: drift toward the bedstead corner
    return cam


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="/mnt/project-files/choreography")
    ap.add_argument("--no-fbx", action="store_true")
    a = ap.parse_args(argv)
    rep = build(pathlib.Path(a.out), fbx=not a.no_fbx)
    print(json.dumps(rep["checks"], indent=1))


if __name__ == "__main__":
    main()
