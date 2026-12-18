"""Audit the first N seconds of an episode shots.json against study 064's hook rules.

Usage: python hook_audit.py <shots.json> [--window 15] [--out report.md]
Pure Python 3, no dependencies. Read-only on the input.
"""
import argparse
import json
import re
import sys

WORDS = re.compile(r'"|\bVO\b|\btitle card\b|on-screen text|\bsays\b', re.I)


def load(path):
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    shots = data["shots"] if isinstance(data, dict) else data
    out, t = [], 0.0
    for s in shots:
        dur = float(s.get("dur", s.get("duration", 0)) or 0)
        out.append(dict(s, start=t, end=t + dur, dur=dur))
        t += dur
    return (data.get("title", "") if isinstance(data, dict) else ""), out


def audit(shots, window):
    inside = [s for s in shots if s["start"] < window]
    chars = {c for s in inside for c in s.get("chars", [])}
    checks = []
    checks.append(("hook beat at 0 s", bool(inside) and inside[0].get("beat") == "hook"))
    checks.append(("both rivals on screen",
                   any(c.startswith("@arjuna") for c in chars) and "@karna" in chars))
    worded = [s["id"] for s in inside if WORDS.search(s.get("sound", ""))]
    checks.append(("words (VO or text) inside window", bool(worded)))
    long_shots = [s["id"] for s in inside if s["dur"] > 5]
    checks.append(("no shot over 5 s", not long_shots))
    sounds = [s.get("sound", "").split(".")[0].strip().lower() for s in inside]
    checks.append(("sound changes between shots", len(set(sounds)) == len(sounds) and len(sounds) > 1))
    first_words = next((s for s in shots if WORDS.search(s.get("sound", ""))), None)
    return inside, checks, worded, long_shots, first_words


def report(title, shots, window):
    inside, checks, worded, long_shots, first_words = audit(shots, window)
    lines = [f"# Hook audit: {title} (first {window:g} s)", "",
             "| Shot | Start | Dur | Beat | Chars | Sound |", "|---|---|---|---|---|---|"]
    for s in inside:
        lines.append(f"| {s['id']} | {s['start']:g} | {s['dur']:g} | {s.get('beat','')} | "
                     f"{' '.join(s.get('chars', [])) or '-'} | {s.get('sound','')[:60]} |")
    lines += ["", "| Check | Result |", "|---|---|"]
    for name, ok in checks:
        lines.append(f"| {name} | {'PASS' if ok else 'FAIL'} |")
    lines.append("")
    if first_words:
        lines.append(f"First words in the cut: {first_words['id']} at {first_words['start']:g} s.")
    if long_shots:
        lines.append("Long shots in window: " + ", ".join(long_shots))
    lines.append("See hook_rules.md for options.")
    return "\n".join(lines) + "\n", all(ok for _, ok in checks)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("shots")
    ap.add_argument("--window", type=float, default=15)
    ap.add_argument("--out")
    a = ap.parse_args(argv)
    title, shots = load(a.shots)
    text, ok = report(title, shots, a.window)
    if a.out:
        with open(a.out, "w", encoding="utf-8") as f:
            f.write(text)
    print(text)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
