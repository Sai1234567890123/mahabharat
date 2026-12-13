#!/usr/bin/env python3
"""Generate ORIGINAL temp scratch tracks for the two choreography sequences.

Everything here is synthesised from scratch with numpy (no samples, no
downloads). These tracks are TEMP ONLY: they lock timing for animation and
the animatic. The final score must be composed and recorded separately.

Outputs (48 kHz, 16-bit stereo WAV, written with the stdlib wave module):
  battle_temp.wav  90.0 s  S6E22 sc10 "The Mace Duel"
  dance_temp.wav   75.0 s  S4E15 sc03 "Brihannala's Lesson"
  dance_click.wav  75.0 s  click on every count, accent on the sam

Usage:
  python3 gen_temp_score.py [out_dir]
  default out_dir: /mnt/project-files/choreography/audio/score

Licence: original generated audio, CC0 by the author's choice.
Plan and timecodes: score_plan.md next to this file.
"""
import os
import sys
import wave

import numpy as np

SR = 48000
RNG = np.random.default_rng(22)


# ----------------------------------------------------------------- helpers
def t_axis(dur):
    return np.arange(int(dur * SR)) / SR


def new_buf(dur):
    return np.zeros((2, int(round(dur * SR))))


def add(buf, sig, at, gain=1.0, pan=0.0):
    """Mix mono sig into stereo buf at time `at` (s), constant-power pan."""
    i0 = int(round(at * SR))
    if i0 >= buf.shape[1] or len(sig) == 0:
        return
    if i0 < 0:
        sig = sig[-i0:]
        i0 = 0
    n = min(len(sig), buf.shape[1] - i0)
    a = (pan + 1) * np.pi / 4
    buf[0, i0:i0 + n] += sig[:n] * gain * np.cos(a)
    buf[1, i0:i0 + n] += sig[:n] * gain * np.sin(a)


def band_noise(n, lo, hi, seed=None):
    """White noise band-limited by an FFT mask (cheap, no scipy)."""
    rng = np.random.default_rng(seed) if seed is not None else RNG
    x = rng.standard_normal(n)
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(n, 1 / SR)
    X[(f < lo) | (f > hi)] = 0
    y = np.fft.irfft(X, n)
    return y / (np.max(np.abs(y)) + 1e-9)


def env_ad(n, attack, decay):
    t = np.arange(n) / SR
    e = np.exp(-t / decay)
    na = max(1, int(attack * SR))
    e[:na] *= np.linspace(0, 1, na)
    return e


def fade(sig, fin=0.01, fout=0.05):
    sig = sig.copy()
    a, b = int(fin * SR), int(fout * SR)
    if a:
        sig[:a] *= np.linspace(0, 1, a)
    if b:
        sig[-b:] *= np.linspace(1, 0, b)
    return sig


def swell(n, rise, fall):
    """Smooth rise/hold/fall amplitude curve (raised cosine ends)."""
    e = np.ones(n)
    r, f = int(rise * n), int(fall * n)
    if r:
        e[:r] = 0.5 - 0.5 * np.cos(np.linspace(0, np.pi, r))
    if f:
        e[-f:] = 0.5 + 0.5 * np.cos(np.linspace(0, np.pi, f))
    return e


# -------------------------------------------------------- instrument models
_ks_cache = {}


def karplus(freq, dur, decay=0.998, bright=0.5, soft=False, seed=0):
    """Karplus-Strong plucked string, vectorised one period at a time.
    bright: weight of y[n-N] vs y[n-N-1] (0.5 = classic, higher = buzzier,
    a crude stand-in for the tanpura's jivari)."""
    key = (round(freq, 3), dur, decay, bright, soft, seed)
    if key in _ks_cache:
        return _ks_cache[key]
    N = max(2, int(round(SR / freq - 0.5)))
    total = int(dur * SR)
    y = np.zeros(total + N + 2)
    rng = np.random.default_rng(seed)
    exc = rng.uniform(-1, 1, N + 1)
    if soft:  # finger pluck: smooth the burst
        exc = np.convolve(exc, np.ones(4) / 4, mode="same")
    y[:N + 1] = exc
    s = N + 1
    while s < len(y):
        e = min(s + N, len(y))
        y[s:e] = decay * (bright * y[s - N:e - N] + (1 - bright) * y[s - N - 1:e - N - 1])
        s = e
    out = fade(y[:total], 0.002, 0.08)
    out /= np.max(np.abs(out)) + 1e-9
    _ks_cache[key] = out
    return out


def tanpura(buf, sa, start, end, cycle=4.8, gain=0.22, pan=0.0):
    """Pa(mandra)-Sa-Sa-Sa(low) plucking cycle, the classic tanpura order."""
    notes = [sa * 0.75, sa, sa, sa * 0.5]
    t = start
    k = 0
    while t < end:
        for j, f in enumerate(notes):
            tt = t + j * cycle / 4
            if tt >= end:
                break
            s = karplus(f, 5.5, decay=0.9995, bright=0.62, soft=True, seed=j + 10 * (k % 3))
            remain = end - tt
            if remain < 5.5:
                s = fade(s[:int(remain * SR)], 0.0, min(0.6, remain * 0.8))
            add(buf, s, tt, gain, pan + (j - 1.5) * 0.15)
        t += cycle
        k += 1


def membrane(f0, dur, drop=0.5, pdecay=0.03, decay=0.3, ratios=(1.0,), amps=(1.0,),
             noise=0.0, nlo=200, nhi=4000, seed=None):
    """Pitched membrane: modes whose pitch falls fast after the strike."""
    t = t_axis(dur)
    n = len(t)
    out = np.zeros(n)
    glide = 1 + drop * np.exp(-t / pdecay)
    for r, a in zip(ratios, amps):
        f = f0 * r * glide
        ph = 2 * np.pi * np.cumsum(f) / SR
        out += a * np.sin(ph) * np.exp(-t / (decay / (0.6 + 0.4 * r)))
    if noise:
        out += noise * band_noise(n, nlo, nhi, seed) * np.exp(-t / 0.012)
    out = fade(out, 0.0008, 0.02)
    return out / (np.max(np.abs(out)) + 1e-9)


def boom():  # large war drum (dundubhi / taiko-like)
    return membrane(46, 3.0, drop=1.1, pdecay=0.05, decay=1.1,
                    ratios=(1.0, 1.59, 2.14, 2.65), amps=(1.0, 0.45, 0.25, 0.12),
                    noise=0.5, nlo=40, nhi=900, seed=1)


def nagara(pitch=120, seed=2):  # kettle drum stick stroke
    return membrane(pitch, 0.7, drop=0.7, pdecay=0.02, decay=0.22,
                    ratios=(1.0, 1.5, 1.98, 2.44), amps=(1.0, 0.5, 0.35, 0.2),
                    noise=0.8, nlo=300, nhi=5000, seed=seed)


def mridangam(stroke, sa):
    """Mridangam/tabla-like strokes. The treble head has near-harmonic modes."""
    harm = (1.0, 2.0, 3.0, 4.0, 5.0)
    if stroke == "nam":   # ringing treble
        return membrane(sa, 0.9, drop=0.06, pdecay=0.01, decay=0.5, ratios=harm,
                        amps=(1, 0.6, 0.45, 0.3, 0.15), noise=0.25, nlo=1500, nhi=7000, seed=3)
    if stroke == "dhin":  # treble + some bass
        a = membrane(sa, 0.9, drop=0.05, pdecay=0.01, decay=0.45, ratios=harm,
                     amps=(1, 0.5, 0.35, 0.2, 0.1), noise=0.2, nlo=1500, nhi=7000, seed=4)
        b = membrane(sa * 0.4, 0.9, drop=0.8, pdecay=0.04, decay=0.25)
        return (a + 0.6 * b) / 1.6
    if stroke == "thom":  # open bass head (thoppi)
        return membrane(sa * 0.38, 0.8, drop=0.9, pdecay=0.05, decay=0.3,
                        ratios=(1.0, 1.6), amps=(1, 0.2), noise=0.3, nlo=100, nhi=1200, seed=5)
    if stroke == "ta":    # dry damped treble
        return membrane(sa * 1.02, 0.15, drop=0.1, pdecay=0.005, decay=0.03, ratios=harm,
                        amps=(1, 0.7, 0.5, 0.4, 0.3), noise=0.8, nlo=1200, nhi=9000, seed=6)
    if stroke == "ki":    # dry finger tip
        return membrane(sa * 1.5, 0.1, drop=0.1, pdecay=0.004, decay=0.02, ratios=(1.0, 2.3),
                        amps=(1, 0.5), noise=1.0, nlo=2000, nhi=10000, seed=7)
    if stroke == "tha":   # damped bass slap
        return membrane(sa * 0.42, 0.25, drop=0.5, pdecay=0.02, decay=0.06, ratios=(1.0, 1.6),
                        amps=(1, 0.3), noise=0.6, nlo=150, nhi=2500, seed=8)
    raise ValueError(stroke)


def harmonic_tone(f0, dur, formants, nharm=40, vib=(0.0, 5.0), bend=None):
    """Additive harmonic source shaped by formant peaks (freq, bw, gain).
    Used for the conch and the celestial chorus."""
    t = t_axis(dur)
    f = f0 * (1 + vib[0] * np.sin(2 * np.pi * vib[1] * t))
    if bend is not None:
        f = f * bend(t)
    ph = 2 * np.pi * np.cumsum(f) / SR
    out = np.zeros(len(t))
    for k in range(1, nharm + 1):
        fk = k * f0
        if fk > 16000:
            break
        w = sum(g * np.exp(-0.5 * ((fk - fc) / bw) ** 2) for fc, bw, g in formants)
        w = w / k ** 0.5 + 0.02 / k
        out += w * np.sin(k * ph + 0.3 * k)
    return out / (np.max(np.abs(out)) + 1e-9)


def conch(dur=4.0, f0=233.0, seed=11):
    """Shankh: saw-rich tone through conch formants, upward bend, slow swell,
    breath noise on top."""
    bend = lambda t: 0.93 + 0.07 * (1 - np.exp(-t / 0.5))
    tone = harmonic_tone(f0, dur, [(700, 220, 1.0), (1250, 300, 0.7), (2700, 500, 0.35)],
                         nharm=60, vib=(0.004, 5.5), bend=bend)
    n = len(tone)
    br = band_noise(n, 900, 4000, seed) * 0.08
    sig = (tone + br) * swell(n, 0.4, 0.3)
    return sig / (np.max(np.abs(sig)) + 1e-9)


_metal_partials = None


def metal(dur, bowed=True, seed=12):
    """Bowed (slow swell) or struck (ping) cymbal/gong: inharmonic partials."""
    global _metal_partials
    rng = np.random.default_rng(seed)
    if _metal_partials is None:
        _metal_partials = np.sort(rng.uniform(380, 6500, 36))
    t = t_axis(dur)
    out = np.zeros(len(t))
    for i, fp in enumerate(_metal_partials):
        a = 1.0 / (1 + i * 0.15)
        trem = 1 + 0.3 * np.sin(2 * np.pi * rng.uniform(0.2, 1.5) * t + rng.uniform(0, 6))
        out += a * trem * np.sin(2 * np.pi * fp * t + rng.uniform(0, 6))
    if bowed:
        out *= swell(len(t), 0.55, 0.35)
    else:
        out *= env_ad(len(t), 0.001, 0.9)
    return out / (np.max(np.abs(out)) + 1e-9)


def bell(f0, dur=4.0, decay=1.6):
    """Temple bell: classic inharmonic bell partials, higher ones die faster."""
    ratios = (0.5, 1.0, 1.183, 1.506, 2.0, 2.514, 2.662, 3.011, 4.166)
    amps = (0.6, 1.0, 0.7, 0.5, 0.6, 0.35, 0.3, 0.25, 0.15)
    t = t_axis(dur)
    out = np.zeros(len(t))
    for r, a in zip(ratios, amps):
        out += a * np.sin(2 * np.pi * f0 * r * t) * np.exp(-t * r / decay)
    out = fade(out, 0.001, 0.2)
    return out / (np.max(np.abs(out)) + 1e-9)


def talam(dur=0.8):
    """Small hand cymbals (nattuvangam-like) 'ting'."""
    t = t_axis(dur)
    out = sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t / d)
              for f, a, d in ((2730, 1, 0.35), (4120, 0.6, 0.25), (6050, 0.4, 0.15), (7880, 0.25, 0.1)))
    out += 0.3 * band_noise(len(t), 5000, 12000, 13) * np.exp(-t / 0.01)
    return out / (np.max(np.abs(out)) + 1e-9)


def clap(seed=14):
    """Palm clap: three micro-bursts of band-passed noise."""
    n = int(0.18 * SR)
    out = np.zeros(n)
    for k, off in enumerate((0.0, 0.006, 0.013)):
        b = band_noise(n, 700, 3500, seed + k) * env_ad(n, 0.0005, 0.004 if k < 2 else 0.035)
        i = int(off * SR)
        out[i:] += b[:n - i]
    return out / (np.max(np.abs(out)) + 1e-9)


VOWELS = {"a": [(730, 90, 1.0), (1090, 110, 0.5), (2440, 160, 0.2)],
          "i": [(300, 60, 1.0), (2250, 150, 0.4), (3000, 200, 0.2)],
          "o": [(570, 80, 1.0), (840, 90, 0.6), (2410, 160, 0.15)]}


def syllable(vowel="a", f0=140, cons=True, seed=15):
    """Placeholder for a recited dance syllable (sollu): consonant click
    plus a short formant vowel. Not speech, just the rhythm of it."""
    dur = 0.16
    v = harmonic_tone(f0, dur, VOWELS[vowel], nharm=30) * swell(int(dur * SR), 0.15, 0.6)
    if cons:
        n = len(v)
        v[:n] += 0.6 * band_noise(n, 2000, 7000, seed) * env_ad(n, 0.0005, 0.008)
    return v / (np.max(np.abs(v)) + 1e-9)


def flute(freq, dur, seed=16):
    """Bansuri/venu-like: sine + light harmonics, delayed vibrato, breath."""
    t = t_axis(dur)
    vib = 1 + 0.006 * np.sin(2 * np.pi * 5.2 * t) * np.clip(t / 0.6, 0, 1)
    ph = 2 * np.pi * np.cumsum(freq * vib) / SR
    out = np.sin(ph) + 0.18 * np.sin(2 * ph) + 0.06 * np.sin(3 * ph)
    out += 0.05 * band_noise(len(t), 1500, 6000, seed)
    out *= swell(len(t), min(0.3, 0.08 / dur * 4), 0.25)
    return out / (np.max(np.abs(out)) + 1e-9)


def chorus_pad(sa, dur, seed=17):
    """Soft 'aa' chorus of detuned voices on Sa-Pa-Sa' (celestial shimmer)."""
    out = np.zeros(int(dur * SR))
    for i, (ratio, det) in enumerate(((1, -0.003), (1.5, 0.002), (2, 0.004), (1, 0.005), (3, -0.002))):
        v = harmonic_tone(sa * ratio * (1 + det), dur, VOWELS["a"], nharm=20, vib=(0.004, 4.6 + i * 0.3))
        out += v * (0.7 if ratio > 1.5 else 1.0)
    out *= swell(len(out), 0.35, 0.4)
    return out / (np.max(np.abs(out)) + 1e-9)


# ------------------------------------------------------------------ BATTLE
BATTLE_HITS = [9.0, 38.0, 50.0, 53.5, 63.0, 68.0, 71.5, 78.0]  # music plays DRY here


def make_battle():
    dur = 90.0
    mus = new_buf(dur)
    SA = 130.81  # C3 drone tonic
    B = boom()
    # Drone bed throughout; sub swell under it.
    tanpura(mus, SA, 0.0, 90.0, cycle=4.8, gain=0.16)
    sub = np.sin(2 * np.pi * SA / 2 * t_axis(90.0)) * 0.05
    sub *= np.interp(t_axis(90.0), [0, 4, 30, 38, 45, 60, 81, 88, 90], [0, 1, 1, 1.4, 1, 1.2, 0.6, 1, 0])
    add(mus, sub, 0.0)

    # M1 Approach 0-8.65: heartbeat booms accelerating, conch call, nagara roll.
    t, gap = 1.0, 1.25
    while t < 8.4:
        add(mus, B, t, 0.55 + 0.4 * (t / 8.4), -0.2)
        t += gap
        gap = max(0.32, gap * 0.82)
    add(mus, conch(4.5), 1.2, 0.35, 0.3)
    for k in range(int(2.1 * 14)):
        tt = 6.5 + k / 14
        add(mus, nagara(130 + (k % 2) * 15, seed=k), tt, 0.15 + 0.45 * k / 29, 0.35 if k % 2 else -0.35)

    # Recoil re-entry 9.6-15
    add(mus, B, 10.2, 0.6)
    add(mus, metal(4.5), 10.4, 0.12, 0.5)

    # M2 Mandalas 15-37.65: Misra Chapu feel (7 beats = 3+2+2) at 84 BPM, 5 s cycle.
    beat = 60 / 84
    pat = [("B", 1.0), (None, 0), ("n", 0.5), ("N", 0.8), (None, 0), ("N", 0.8), ("n", 0.5)]
    c0 = 15.0
    while c0 < 37.6:
        intensity = 0.55 + 0.45 * (c0 - 15) / 22
        for i, (kind, g) in enumerate(pat):
            tt = c0 + i * beat
            if kind is None or tt > 37.6:
                continue
            if kind == "B":
                add(mus, B, tt, 0.7 * intensity)
            else:
                add(mus, nagara(110 if kind == "N" else 150, seed=i), tt, g * 0.5 * intensity,
                    -0.3 if kind == "N" else 0.3)
        c0 += 7 * beat
    for f in (18.5, 23.2, 27.6, 33.4):  # feints: struck metal
        add(mus, metal(2.0, bowed=False), f, 0.12, 0.6)
    for k in range(int(2.0 * 16)):  # roll into the head blow
        add(mus, nagara(140, seed=50 + k), 35.6 + k / 16, 0.1 + 0.4 * k / 32, 0.2)

    # 38.6-45: watchers wonder. No drums: bowed metal + drone.
    add(mus, metal(6.2), 38.7, 0.2, -0.4)
    add(mus, B, 45.0, 0.6)  # both in guard

    # M3 45-49.65: accelerating nagara toward the hurl.
    t, gap = 45.4, 0.5
    while t < 49.6:
        add(mus, nagara(125, seed=int(t * 10)), t, 0.25 + 0.4 * (t - 45) / 4.6, 0.3)
        t += gap
        gap = max(0.08, gap * 0.86)
    # 51.0 Kausika jump: a high flam lift (music accent, not a clash)
    add(mus, nagara(180, seed=70), 50.98, 0.5, -0.4)
    add(mus, nagara(200, seed=71), 51.02, 0.6, 0.4)
    for k in range(8):  # pulse into the chest blow
        add(mus, B, 51.3 + k * 0.24, 0.25 + 0.04 * k)
    # 54.1-60: Bhima stupefied. Drone, bowed metal, slow heartbeat.
    add(mus, metal(5.8), 54.2, 0.18, 0.4)
    for tt in (55.0, 57.0, 59.0):
        add(mus, B, tt, 0.4)

    # M4 60-75: the exchanges. 8ths at 120 BPM between hits.
    def drive(a, b, g0, g1):
        t = a
        k = 0
        while t < b:
            g = g0 + (g1 - g0) * (t - a) / max(0.01, b - a)
            if k % 4 == 0:
                add(mus, B, t, 0.7 * g)
            add(mus, nagara(115 + 20 * (k % 2), seed=k), t, 0.35 * g, -0.3 if k % 2 else 0.3)
            t += 0.25
            k += 1
    drive(60.0, 62.65, 0.5, 1.0)
    drive(63.6, 67.65, 0.6, 1.0)
    drive(68.6, 71.15, 0.8, 1.1)
    # 71.5 the fall: music silent (earth boom is SFX). 72.3-74 held tension.
    add(mus, metal(2.0), 72.2, 0.14, -0.3)
    # 74.0 rises like an elephant from a lake: conch + boom
    add(mus, conch(3.5, f0=220), 73.5, 0.45, -0.2)
    add(mus, B, 74.0, 0.9)
    drive(75.0, 77.65, 0.7, 1.1)

    # M5 78.6-90: after Bhima goes down. Drone, then celestial shimmer from 81.
    pad = chorus_pad(SA * 2, 7.6)
    add(mus, pad, 80.8, 0.16, 0.0)
    shim = np.random.default_rng(81)
    for k in range(18):
        tt = 81.0 + k * 0.38 + shim.uniform(0, 0.15)
        add(mus, bell(shim.choice([1046.5, 1174.7, 1568.0, 1760.0, 2093.0]), 3.0, 0.9),
            tt, 0.05, shim.uniform(-0.8, 0.8))
    add(mus, metal(6.5), 81.3, 0.07, 0.6)
    # 88.0 Bhima rises: boom + short conch + roll out
    add(mus, B, 88.0, 0.85)
    add(mus, conch(2.0, f0=233), 88.0, 0.35, 0.2)
    for k in range(10):
        add(mus, nagara(130, seed=90 + k), 88.4 + k * 0.12, 0.35 - 0.025 * k, 0.3)

    # Dry windows: music drops out around every clash so the SFX plays alone.
    tt = t_axis(dur)
    mask = np.ones_like(tt)
    for h in BATTLE_HITS:
        a, b = h - 0.35, h + 0.6
        ramp = 0.03
        m = np.clip(np.maximum((a - tt) / ramp, (tt - b) / ramp), 0, 1)
        mask = np.minimum(mask, m)
    mus *= mask
    # Final fade 89.3-90
    end = tt > 89.3
    mus[:, end] *= np.linspace(1, 0, end.sum())
    return mus


# ------------------------------------------------------------------- DANCE
BPM = 96
BEAT = 60 / BPM          # 0.625 s
CYCLE = 8 * BEAT         # 5.0 s, Adi tala-like (4 + 2 + 2)
DANCE_SA = 146.83        # D3

PHRASE_A = [0, None, 2, 4, 7, None, 9, 7, 9, 12, 11, 9, 7, None, 4, 2]   # 16 eighths
PHRASE_B = [7, 9, 12, None, 14, 12, 11, 9, 7, 5, 4, None, 2, 4, 0, None]
# Bilahari-like colours: ascent S R2 G3 P D2 S', descent adds N3 and M1.


def semis(s, base=DANCE_SA):
    return base * 2 ** (s / 12)


def play_phrase(buf, phrase, start, step, inst="veena", gain=0.3, octave=0, pan=-0.3):
    for i, s in enumerate(phrase):
        if s is None:
            continue
        tt = start + i * step
        f = semis(s + 12 * octave)
        if inst == "veena":
            add(buf, karplus(f, 1.6, decay=0.997, bright=0.55, seed=s % 5), tt, gain, pan)
        else:
            # flute: hold to the next note
            ln = step
            j = i + 1
            while j < len(phrase) and phrase[j] is None:
                ln += step
                j += 1
            add(buf, flute(f * 2, ln * 1.05), tt, gain, pan)


BASIC = ["thom", "ki", "nam", "ta", "dhin", "ki", "nam", "ta",
         "thom", "ta", "dhin", "ki", "thom", "ki", "nam", "ta"]
BASIC_G = [1, .4, .7, .5, .9, .4, .7, .5, .9, .5, .8, .4, .9, .4, .7, .5]


def make_dance():
    dur = 75.0
    mus = new_buf(dur)
    SA = DANCE_SA
    mr = {s: mridangam(s, SA * 2) for s in ("nam", "dhin", "thom", "ta", "ki", "tha")}
    CL = clap()
    TL = talam()
    tanpura(mus, SA, 0.0, 75.0, cycle=4.0, gain=0.14)

    def cyc(c):  # start time of cycle c (1-based)
        return (c - 1) * CYCLE

    # Kriya claps (Adi: clap 1, finger counts 2-4, clap 5, wave 6, clap 7, wave 8)
    for c in range(1, 15):
        g = 0.45 if c <= 2 else (0.3 if c <= 6 else 0.18)
        for b in range(8):
            tt = cyc(c) + b * BEAT
            if b in (0, 4, 6):
                add(mus, CL, tt, g, 0.25)
            elif b in (1, 2, 3) and c <= 6:
                add(mus, CL, tt, g * 0.25, 0.25)  # soft finger taps
    # Recited syllables (placeholders) in cycles 1-3 and the correction (5)
    sol = [("a", True), ("a", True), ("i", True), ("i", False), ("a", True), ("o", True), ("i", True), ("o", False)]
    for c in (1, 2, 3, 5):
        for b, (v, cons) in enumerate(sol):
            add(mus, syllable(v, 140, cons, seed=b), cyc(c) + b * BEAT, 0.22 if c != 5 else 0.12, 0.1)
    # Talam (hand cymbals) on beats from cycle 2
    for c in range(2, 15):
        for b in range(8):
            tt = cyc(c) + b * BEAT
            g = 0.16 if b == 0 else 0.08
            add(mus, TL, tt, g, -0.15)
            if c >= 9:  # double speed: half-beats too
                add(mus, TL, tt + BEAT / 2, 0.05, -0.15)
    # D1 invocation: slow flute alap over cycles 1-2
    for tt, s, ln in ((0.6, 0, 1.8), (2.5, 4, 1.2), (3.8, 7, 2.2), (6.2, 9, 1.0), (7.3, 7, 1.0), (8.4, 4, 1.5)):
        add(mus, flute(semis(s) * 2, ln), tt, 0.18, 0.35)

    # Mridangam
    def mrid(c, speed=1, g=1.0, fill=False):
        n = 16 * speed
        step = CYCLE / n
        for i in range(n):
            s = BASIC[i % 16]
            gg = BASIC_G[i % 16]
            if fill and i % 4 == 0:
                s, gg = "dhin", 1.0
            add(mus, mr[s], cyc(c) + i * step, 0.38 * gg * g, 0.0)
    for c in range(3, 9):
        mrid(c, 1, 0.6 if c == 5 else 1.0)
    for c in range(9, 12):
        mrid(c, 2, 1.0)
    for c in (12, 13):
        mrid(c, 2, 1.15, fill=True)

    # Veena / flute melody
    play_phrase(mus, PHRASE_A, cyc(3), BEAT / 2, "veena", 0.32)       # demonstration
    play_phrase(mus, PHRASE_A, cyc(4), BEAT / 2, "veena", 0.26)       # Uttara mirrors
    play_phrase(mus, PHRASE_A[:8], cyc(5), BEAT / 2, "veena", 0.16)   # slip: phrase stops
    add(mus, karplus(semis(7), 3.0, decay=0.999, seed=3), cyc(5) + 4 * BEAT, 0.14, -0.3)  # held note
    play_phrase(mus, PHRASE_A, cyc(6), BEAT / 2, "veena", 0.32)       # clean repeat
    play_phrase(mus, PHRASE_A, cyc(7), BEAT / 2, "veena", 0.3)        # ensemble
    play_phrase(mus, PHRASE_B, cyc(8), BEAT / 2, "veena", 0.3)
    play_phrase(mus, PHRASE_A, cyc(7), BEAT / 2, "flute", 0.12, pan=0.35)
    play_phrase(mus, PHRASE_B, cyc(8), BEAT / 2, "flute", 0.12, pan=0.35)
    for c in range(9, 14):                                            # double speed
        play_phrase(mus, PHRASE_A + PHRASE_B, cyc(c), BEAT / 4, "veena", 0.28)
        if c >= 12:
            play_phrase(mus, PHRASE_A + PHRASE_B, cyc(c), BEAT / 4, "flute", 0.1, pan=0.35)

    # Cycle 14 (65-70): tihai, 5 strokes + 1 rest, three times, the 17th eighth = sam at 70.0
    tihai_strokes = ["tha", "dhin", "ki", "ta", "thom"]
    tihai_notes = [4, 7, 9, 11, 12]
    e = BEAT / 2
    k = 0
    for rep in range(3):
        for j in range(5):
            tt = 65.0 + k * e
            add(mus, mr[tihai_strokes[j]], tt, 0.45 + 0.05 * rep, 0.0)
            add(mus, karplus(semis(tihai_notes[j]), 1.2, decay=0.997, seed=j), tt, 0.25 + 0.03 * rep, -0.3)
            k += 1
        k += 1  # rest
    # k-1 strokes in: last stroke time
    last = 65.0 + (k - 2) * e
    assert abs(last - 70.0) < 1e-6, last
    # 70.0 final pose: everyone on the sam
    add(mus, mr["thom"], 70.0, 0.6)
    add(mus, mr["dhin"], 70.0, 0.5)
    add(mus, CL, 70.0, 0.4, 0.25)
    add(mus, TL, 70.0, 0.3, -0.15)
    add(mus, bell(587.3, 5.0, 2.0), 70.0, 0.18, 0.2)
    # Tableau 70-75: held flute Sa, one soft bell, drone fades
    add(mus, flute(semis(12) * 2, 4.6), 70.1, 0.14, 0.35)
    add(mus, bell(880.0, 2.5, 1.2), 72.5, 0.07, -0.4)
    tt = t_axis(dur)
    end = tt > 72.0
    mus[:, end] *= np.linspace(1, 0, end.sum()) ** 1.5
    return mus


def make_click():
    dur = 75.0
    buf = new_buf(dur)
    def tick(f, d=0.03):
        t = t_axis(d)
        return np.sin(2 * np.pi * f * t) * np.exp(-t / 0.008)
    sam, anga, beat, off = tick(2000), tick(1500), tick(1000), tick(800, 0.02)
    n_beats = int(round(dur / BEAT))
    for i in range(n_beats):
        tt = i * BEAT
        b = i % 8
        if b == 0:
            add(buf, sam, tt, 0.9)
        elif b in (4, 6):
            add(buf, anga, tt, 0.6)
        else:
            add(buf, beat, tt, 0.45)
        if 40.0 <= tt < 70.0:  # double speed section: soft off-beat ticks
            add(buf, off, tt + BEAT / 2, 0.2)
    return buf


# ------------------------------------------------------------------- write
def write_wav(path, buf, peak_db=-1.0):
    peak = np.max(np.abs(buf)) + 1e-9
    buf = buf * (10 ** (peak_db / 20) / peak)
    data = (np.clip(buf.T, -1, 1) * 32767).astype("<i2").tobytes()
    with wave.open(path, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(data)


def wav_seconds(path):
    with wave.open(path, "rb") as w:
        return w.getnframes() / w.getframerate()


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "/mnt/project-files/choreography/audio/score"
    os.makedirs(out, exist_ok=True)
    jobs = [("battle_temp.wav", make_battle, 90.0),
            ("dance_temp.wav", make_dance, 75.0),
            ("dance_click.wav", make_click, 75.0)]
    for name, fn, want in jobs:
        p = os.path.join(out, name)
        write_wav(p, fn())
        got = wav_seconds(p)
        print(f"{name}: {got:.3f} s (target {want:.1f}) {'OK' if abs(got - want) < 1e-3 else 'MISMATCH'}")


if __name__ == "__main__":
    main()
