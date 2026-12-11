"""Progress sheet + scores for the concept rebuild.

    python3 progress.py            # reads renders/preview/*.json (+ PNG), writes scores.csv and PROGRESS_SHEET.md

Wave 1 previews predate the frame-sanity gate, so their sanity is computed here from the PNG + stored coverage.
"""
from __future__ import annotations

import csv
import json
import os
import pathlib
import statistics
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
OUT = pathlib.Path(os.environ.get("CONCEPT_OUT", "/mnt/project-files/concept-rebuild/renders")) / "preview"
WAVE1 = {"CON-0001", "CON-0002", "CON-0003", "CON-0004", "CON-0005", "CON-0006", "CON-0007", "CON-0080", "CON-0081",
         "CON-0082", "CON-0083", "CON-0084", "CON-0085", "CON-0158", "CON-0159", "CON-0160", "CON-0161", "CON-0162",
         "CON-0163", "CON-0237", "CON-0238", "CON-0239", "CON-0240", "CON-0241", "CON-0242", "CON-0315", "CON-0316",
         "CON-0317", "CON-0318", "REF-0218"}
TOTAL = 722


def sanity(png, cov):
    import check  # needs bpy only at import; fine in the bpy python
    return check.frame_sanity(png, cov)


def rows():
    import targets
    ts = targets.load()
    out = []
    for spec in sorted((HERE / "specs").glob("*-*.py")):
        cid = spec.stem
        j = OUT / f"{cid}.json"
        r = dict(id=cid, kind="concept" if cid.startswith("CON") else "reel", wave="1" if cid in WAVE1 else "2+",
                 agent=ts.get(cid, {}).get("agent", ""), title=ts.get(cid, {}).get("title", "")[:70], rendered="no")
        if j.exists():
            d = json.loads(j.read_text())
            s = d.get("sanity") or sanity(OUT / f"{cid}.png", d.get("coverage", {}))
            ap, at = d.get("auto_pass") or 0, d.get("auto_total") or 0
            vtc = (d.get("vs_target_cell") or {}).get("score")
            gate = "pass" if s["ok"] and ap == at and (vtc is None or vtc >= 45) else "fail"
            vis = d.get("visual") or {}
            r.update(rendered="yes", auto=f"{ap}/{at}", auto_pass=ap, auto_total=at, sanity="ok" if s["ok"] else "; ".join(s["flags"]),
                     subject_cover=s.get("subject_cover"), lum_std=s.get("lum_std"), vs_target_cell=vtc,
                     vs_reel=(d.get("vs_reel") or {}).get("score"), gate=gate, render_s=d.get("render_s"),
                     visual=" | ".join(str(v) for v in vis.values()) if isinstance(vis, dict) else str(vis))
        out.append(r)
    return out


def main():
    rs = rows()
    cols = ["id", "kind", "wave", "agent", "title", "rendered", "auto", "sanity", "gate", "subject_cover", "lum_std",
            "vs_target_cell", "vs_reel", "render_s", "visual"]
    with open(HERE / "scores.csv", "w", newline="") as f:
        w = csv.DictWriter(f, cols, extrasaction="ignore")
        w.writeheader()
        w.writerows(rs)

    def stats(sel):
        r = [x for x in sel if x["rendered"] == "yes"]
        items = sum(x["auto_total"] for x in r); ok = sum(x["auto_pass"] for x in r)
        g = sum(x["gate"] == "pass" for x in r)
        san = sum(x["sanity"] == "ok" for x in r)
        sc = [x["vs_target_cell"] for x in r if x.get("vs_target_cell") is not None]
        return dict(n=len(sel), rendered=len(r), gate=g, sanity=san, items=f"{ok}/{items}",
                    item_rate=f"{100 * ok / items:.0f}%" if items else "-",
                    gate_rate=f"{100 * g / len(r):.0f}%" if r else "-",
                    closeness=f"{statistics.median(sc):.0f}" if sc else "n/a (originals not mounted)")
    w1 = stats([x for x in rs if x["wave"] == "1"])
    w2 = stats([x for x in rs if x["wave"] == "2+"])
    al = stats(rs)
    built = sum(1 for x in rs if x["rendered"] == "yes")
    passed = sum(1 for x in rs if x.get("gate") == "pass")
    L = ["# Concept rebuild progress sheet", "",
         f"Built (spec + preview render): **{built} / {TOTAL}** targets. Gate passed: **{passed}**.", "",
         "Gate = every auto checklist item passes AND the frame-sanity check is ok (not black, white or flat, no white",
         "void floor, named subjects cover at least 2 % of the frame, real edges) AND, when originals are mounted,",
         "closeness to the target cell >= 45.", "",
         "| Set | Targets | Rendered | Checklist items passed | Gate pass | Gate rate | Median closeness |",
         "|---|---|---|---|---|---|---|"]
    for name, s in (("Wave 1 (re-rendered and re-scored)", w1), ("Wave 2+", w2), ("All", al)):
        L.append(f"| {name} | {s['n']} | {s['rendered']} | {s['items']} ({s['item_rate']}) | {s['gate']} | {s['gate_rate']} | {s['closeness']} |")
    L += ["", "Closeness (vs_target_cell, 0-100) needs the original reel contact sheets and concept frames, which live on",
          "sai's PC and were not mounted in this container. Wave 1's median closeness was 43/100 (scored in the earlier",
          "container). Wave 2+ is scored on the checklist and the frame-sanity gate only; re-run `build.py` with",
          "`CONCEPT_ORIG` pointing at the originals to add closeness.", "",
          "| ID | Kind | Wave | Agent | Auto | Sanity | Gate | Title |", "|---|---|---|---|---|---|---|---|"]
    for x in rs:
        L.append(f"| {x['id']} | {x['kind']} | {x['wave']} | {x['agent']} | {x.get('auto', '-')} | {x.get('sanity', 'not rendered')} | "
                 f"{x.get('gate', '-')} | {x['title'].replace('|', '/')} |")
    (HERE / "PROGRESS_SHEET.md").write_text("\n".join(L) + "\n")
    print(f"built {built}/{TOTAL}, gate pass {passed}; wave1 {w1}; wave2+ {w2}")


if __name__ == "__main__":
    main()
