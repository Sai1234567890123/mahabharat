"""Write <episode>/scenes.md: the index of an episode's scene shot cards (S1E02-S1E04, pure Python).

One row per scene folder (scNN/shots.json): title, Ganguli lines, verdict, shots, seconds, 3d/ai split, grades, the
blockout sets its shots use, and links to the scene's shots.md, canon_check.md and layout script. Under the table it
gathers every scene's "Questions for sai" so they can be answered in one place. Regenerated, never hand-edited.

    python3 index_md.py
"""
import collections
import json
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from blockout import EPISODE_DIRS, EPISODES  # noqa: E402
from sets import SETS  # noqa: E402


def questions(canon_md):
    if not canon_md.exists():
        return []
    text = canon_md.read_text(encoding="utf-8")
    m = re.search(r"^## Questions for sai\s*\n(.*?)(?=^## |\Z)", text, re.S | re.M)
    if not m:
        return []
    items, cur = [], None
    for line in m.group(1).splitlines():
        if re.match(r"^\d+\.\s", line):
            if cur:
                items.append(cur)
            cur = re.sub(r"^\d+\.\s+", "", line).strip()
        elif cur is not None and line.strip():
            cur += " " + line.strip()
    if cur:
        items.append(cur)
    return items


def episode_index(ep_dir):
    epi = json.loads((ep_dir / "shots.json").read_text(encoding="utf-8"))
    title = epi.get("title", ep_dir.name)
    rows, qs, used = [], [], collections.Counter()
    tot_shots = tot_s = tot_ai = 0
    for p in sorted(ep_dir.glob("sc[0-9][0-9]/shots.json")):
        d = json.loads(p.read_text(encoding="utf-8"))
        sc = (d.get("scenes") or [{}])[0]
        sh = d["shots"]
        secs = sum(int(s["dur"]) for s in sh)
        ai = sum(1 for s in sh if s.get("route") == "ai")
        grades = collections.Counter(s.get("grade", "") for s in sh)
        sets = []
        for s in sh:
            code = (s.get("blockout") or {}).get("set", "")
            if code and code not in sets:
                sets.append(code)
            used[code] += 1
        name = d["title"].split(": ", 1)[-1].rsplit(" (Scene", 1)[0]
        n = p.parent.name
        rows.append(f"| {n[2:]} | {name} | {sc.get('lines', '')} | {sc.get('verdict', '')} | {len(sh)} | {secs} s | "
                    f"{len(sh) - ai} / {ai} | {' '.join(f'{k}{grades[k]}' for k in 'SABC' if grades[k])} | "
                    f"{' + '.join(sets)} | [cards]({n}/shots.md) · [canon]({n}/canon_check.md) · "
                    f"[layout]({n}/layout_{n}.py) |")
        tot_shots += len(sh)
        tot_s += secs
        tot_ai += ai
        for q in questions(p.parent / "canon_check.md"):
            qs.append(f"- **{n}:** {q}")
    out = [
        f"# {title}: scene shot cards",
        "",
        f"{len(rows)} scenes, {tot_shots} shots, {tot_s} s ({tot_s // 60} min {tot_s % 60:02d} s); "
        f"{tot_shots - tot_ai} shots 3d, {tot_ai} ai (decision A: ai only for establishing_wide, crowd, sky and water"
        " plates, each driven by our own layout render).",
        "",
        "Each scene folder holds `shots.json` (the cards, the source of truth), `shots.md` (the readable table, made by"
        " `../_series_layout/shots_md.py`), `canon_check.md` (Ganguli lines, verdicts, look checklist, questions) and"
        " `layout_scNN.py` (the starter Blender scene: proxy set, staged proxies, one animated camera per shot; see"
        " `../_series_layout/README.md`). The episode-level `shots.json` and `sound_cues.md` are unchanged: the scene"
        " cards expand its anchor shots (each scene lists the anchors it covers) and replace them once sai approves.",
        "",
        "| Sc | Title | Ganguli lines | Verdict | Shots | Time | 3d / ai | Grades | Sets | Files |",
        "|---|---|---|---|---|---|---|---|---|---|",
        *rows,
        "",
        "Sets (blockout proxy worlds): " + "; ".join(f"{k} {SETS[k]['name']} ({used[k]} shots)"
                                                   for k in SETS if used[k]) + ".",
        "",
        "## Questions for sai",
        "",
        "Gathered from each scene's canon_check.md; answer there or here and the scene files follow.",
        "",
        *(qs or ["None."]),
        "",
    ]
    (ep_dir / "scenes.md").write_text("\n".join(out), encoding="utf-8")
    return len(rows), tot_shots, tot_s, len(qs)


def main():
    for ep in EPISODE_DIRS:
        print(ep, *episode_index(EPISODES / ep))


if __name__ == "__main__":
    main()
