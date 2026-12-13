"""Collect the measured checks from every body-animation demo into RESULTS.md.

Reads the report/metrics json that each demo script writes next to its mp4 under
/mnt/project-files/body-anim/<group>/<asset>/ and prints one row per asset with
the contact check that matters for that kind of rig (foot slide, wheel slip,
grip drift, ground penetration ...).

    python3 studio/tools/blender/body_anim/results.py [--root DIR] [--out RESULTS.md]
"""
import argparse
import glob
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))


def mm(v):
    return f"{v * 1000:.1f} mm"


def walk_nums(d, pred, path=""):
    """Yield (path, value) for numeric leaves whose key path matches pred."""
    if isinstance(d, dict):
        for k, v in d.items():
            yield from walk_nums(v, pred, f"{path}.{k}" if path else k)
    elif isinstance(d, list):
        for v in d:
            yield from walk_nums(v, pred, path)
    elif isinstance(d, (int, float)) and not isinstance(d, bool):
        if pred(path):
            yield path, d


def worst(d, *words, exclude=()):
    vals = [v for p, v in walk_nums(d, lambda p: any(w in p for w in words)
                                     and not any(x in p for x in exclude))]
    return max((abs(v) for v in vals), default=None)


def headline(group, d):
    """Return (check name, value text) for one report."""
    if group == "characters":
        if "summary" in d:  # horse
            s = d["summary"]
            return "hoof drift in stance", f"{s['max_drift_mm']:.1f} mm max"
        v = worst(d, "foot_slide_max_mps")
        bad = worst(d, "slide_frames_over_0p25", "foot_slide_frames") or 0
        if v is None:
            return "foot slide", "see report"
        return "foot slide", f"{v:.2f} m/s peak, {int(bad)} frames over 0.25 m/s"
    if group == "props_rathas":
        v = max(w["total_slide_mm"] for w in d["wheel_slide"].values())
        return "wheel slip", f"{v:.1f} mm over {d['travel_m']:.1f} m"
    if group == "props_carts":
        m = d["measure"]
        if isinstance(m, dict) and "wheel_L" in m:
            return "wheel slip", f"{m['wheel_L']['slide_pct_of_travel']:.2f}% of travel"
        v = worst(m, "slide", "drift", "slip")
        if v is not None:
            return "contact drift", mm(v)
        text = m.get("ground_contact") or m.get("rack_base_contact")
        return "contact", (text or "see report")[:70]
    if group == "props_game":
        if "wheel_slip" in d:
            v = max(w["slip_total_mm"] for w in d["wheel_slip"].values())
            return "wheel slip", f"{v:.1f} mm"
        return "contact", str(d.get("contact", "see report"))[:60]
    if group == "props_banners":
        return "pole edge slip", mm(d["pole_edge_slip_m"])
    if group == "props_bows":
        if "string_contact_err_max_m" in d:
            return "string off nock", mm(d["string_contact_err_max_m"])
        return "tip slide after stick", mm(d["tip_slide_after_stick_m"])
    if group == "props_heavy":
        xy = d.get("head_slide_xy_over_hold_m", d["head_slide_over_hold_m"])
        return "head skid on the ground after impact", f"{mm(xy)} (dig {mm(d.get('overshoot_dig_m', 0))})"
    if group == "props_divine":
        v = worst(d, "rest_slide", "grip_slide", "pivot_contact_error")
        return "rest or grip drift", mm(v) if v is not None else "see report"
    if group == "props_carried":
        return "body lag (measured)", f"{d['body_lag_frames_measured']} frames"
    if group == "props_blades":
        m = d.get("metrics", {})
        if "end_vs_start_grip_m" not in m:
            return "end pose vs start", "see report"
        return ("end pose vs start (hand-held, no ground)",
                f"{mm(m['end_vs_start_grip_m'])} off start, tip peak {m.get('peak_tip_speed_mps', '?')} m/s")
    if group == "props_ritual":
        v = worst(d.get("metrics", {}), "penetration", "slide", "drift")
        return "ground contact", mm(v) if v is not None else "see report"
    if group == "props_regalia":
        v = worst(d, "slide", "drift", "gap", exclude=("span",))
        if v is not None:
            return "contact", mm(v)
        text = d.get("contact") if isinstance(d.get("contact"), str) else None
        return "contact", (text or "see report")[:70]
    if group == "arch":
        return "static part drift", f"{d['static_part_drift_mm']:.1f} mm"
    if group == "mocap":
        return "cleaned mocap", "see ARJUNA_mocap_metrics.json"
    return "", ""


def reports(root):
    """Yield (group, asset, report dict)."""
    for group in sorted(os.listdir(root)):
        gdir = os.path.join(root, group)
        if not os.path.isdir(gdir) or group == "process":
            continue
        combined = glob.glob(os.path.join(gdir, "*_results.json"))
        for f in combined:
            for asset, d in json.load(open(f)).items():
                if isinstance(d, dict) and "metrics" in d:
                    yield group, asset, d
        for adir in sorted(glob.glob(os.path.join(gdir, "*", ""))):
            asset = os.path.basename(os.path.dirname(adir))
            js = [j for j in glob.glob(os.path.join(adir, "*.json"))
                  if not j.endswith("static_list.json")]
            if not js:
                continue
            try:
                yield group, asset, json.load(open(sorted(js)[0]))
            except (OSError, ValueError):
                yield group, asset, {}


def demo_of(root, group, asset):
    for pat in (f"{asset}_demo.mp4", f"{asset}*.mp4", "*.mp4"):
        hits = [h for h in glob.glob(os.path.join(root, group, asset, pat))
                if os.path.getsize(h) > 10_000]
        if hits:
            return os.path.relpath(sorted(hits)[0], root)
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default="/mnt/project-files/body-anim")
    ap.add_argument("--out", default=os.path.join(HERE, "RESULTS.md"))
    a = ap.parse_args()
    rows = []
    for group, asset, d in reports(a.root):
        try:
            check, value = headline(group, d)
        except (KeyError, TypeError, ValueError):
            check, value = "", "see report"
        rows.append((group, asset, demo_of(a.root, group, asset), check, value))
    lines = [
        "# Body animation demo results",
        "",
        "Generated by `results.py` from the json each demo script writes. Renders and",
        "demo .blend files live outside git, under `/mnt/project-files/body-anim/`.",
        "",
        f"{sum(1 for r in rows if r[2])} of {len(rows)} rigged assets have a demo video.",
        "",
        "| Group | Asset | Demo video | Check | Measured |",
        "|---|---|---|---|---|",
    ]
    for g, asset, demo, check, value in rows:
        lines.append(f"| {g} | {asset} | {demo or 'missing'} | {check} | {value} |")
    open(a.out, "w").write("\n".join(lines) + "\n")
    print(f"wrote {a.out}: {len(rows)} assets")


if __name__ == "__main__":
    main()
