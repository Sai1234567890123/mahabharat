"""Write scNN/shots.md (the readable shot cards) from scNN/shots.json for the S1E02-S1E04 scenes (pure Python).

Same table as S1E01 and S1E02 sc01: Shot | In | Dur | Grade | Beat | Characters | Camera | The one action | Sound | Canon,
plus a Route column and a staging line per shot (set, zone per character, pose, lens) from the blockout.
shots.json is the source; shots.md is regenerated, never edited by hand.

    python3 shots_md.py            # write every new scene's shots.md (S1E02 sc01 keeps its hand-written one)
    python3 shots_md.py --all      # also rewrite S1E02 sc01
"""
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from blockout import EPISODE_DIRS, EPISODES, poses  # noqa: E402
from sets import SETS  # noqa: E402

KEEP = {("s1e02_the_river_and_the_vow", "sc01")}


def cell(text):
    return str(text).replace("|", "/").replace("\n", " ").strip()


def tc(sec):
    return f"{sec // 60}:{sec % 60:02d}"


def staging(s):
    b = s.get("blockout") or {}
    stage = b.get("stage") or {}
    pz = poses(s)
    who = ", ".join(f"{t} {stage.get(t, 'centre')}" + ("" if pz.get(t) == "standing" else f" ({pz[t].replace('_', ' ')})")
                    for t in s.get("chars", []))
    return f"{b.get('set', '?')} {b.get('at', '')}" + (f"; {who}" if who else "")


def render(data):
    sc = (data.get("scenes") or [{}])[0]
    shots = data["shots"]
    total = sum(int(s["dur"]) for s in shots)
    world = sc.get("world_code", "")
    lines = [
        f"# {data['title']}: shot cards ({total} s, {len(shots)} shots)",
        "",
        f"Source: {data['source']}. Aspect {data['aspect']}.",
        "",
    ]
    if data.get("location"):
        lines += [f"Location: {data['location']} World {world} ({SETS.get(world[:3], {}).get('name', 'proxy')}),"
                  f" UE level `{sc.get('matched_ue5_world', '')}`.", ""]
    if data.get("screen_direction"):
        lines += [f"Screen direction: {data['screen_direction']}", ""]
    lines += [
        "Rules: one action per shot; hook readable with the sound off in the first 3 s; no text in frame; no gore;"
        " no crowds in close shots; newborns only as cloth, light and water; the last shot holds its pose to the last"
        " frame.",
        "",
        "Grade (S/A/B/C) sets how much hand work a shot gets; Route is 3d (built and animated) or ai (painted key frame"
        " driven by our own layout render, decision A); Canon gives the Ganguli lines and the verdict (see"
        " canon_check.md). Staging is the layout blockout: set, zone, pose (read by `_series_layout/blockout.py`).",
        "",
    ]
    for act in data.get("acts", []):
        lines.append(f"- **{act['name']}:** {act['from']} to {act['to']}")
    lines += ["", "| Shot | In | Dur | Grade | Beat | Characters | Camera | The one action | Sound | Route | Canon |",
              "|---|---|---|---|---|---|---|---|---|---|---|"]
    t = 0
    for s in shots:
        canon = s.get("canon") or {}
        chars = ", ".join(s.get("chars", [])) or "none"
        route = s.get("route", "3d")
        lines.append("| " + " | ".join(cell(x) for x in (
            s["id"], tc(t), f"{s['dur']} s", s.get("grade", ""), s.get("beat", ""), chars, s.get("camera", ""),
            s.get("action", ""), s.get("sound", ""), route, f"{canon.get('lines', '')} {canon.get('verdict', '')}",
        )) + " |")
        t += int(s["dur"])
    lines += ["", f"Total: {total} s.", "", "## Frames and staging", ""]
    for s in shots:
        lines.append(f"- **{s['id']} `{s.get('panel', '')}`** ({s.get('shot_type', '')}, {s.get('lens_mm', '')} mm,"
                     f" {s.get('camera_move', '')}; {staging(s)}): {cell(s.get('frame', ''))}")
        for d in s.get("dialogue") or []:
            if isinstance(d, dict):
                lines.append(f"  - {d.get('who', '')}: “{cell(d.get('line', d.get('text', '')))}”")
        if s.get("route_note"):
            lines.append(f"  - Route note: {cell(s['route_note'])}")
    return "\n".join(lines) + "\n"


def main():
    every = "--all" in sys.argv
    n = 0
    for ep in EPISODE_DIRS:
        for p in sorted((EPISODES / ep).glob("sc[0-9][0-9]/shots.json")):
            if (ep, p.parent.name) in KEEP and not every:
                continue
            data = json.loads(p.read_text(encoding="utf-8"))
            (p.parent / "shots.md").write_text(render(data), encoding="utf-8")
            n += 1
    print(f"shots_md: wrote {n} shots.md")


if __name__ == "__main__":
    main()
