#!/usr/bin/env python3
"""Build studio/refs/asset-catalogue/CREDITS.md from the picks and credits CSVs.
CC-BY items must be credited (title, author, source, licence) wherever the work is shown.
Rerun after any new picks: py tools/asset_catalogue/make_credits.py"""
import csv, os, collections
D = os.path.join(os.path.dirname(__file__), "..", "..", "studio", "refs", "asset-catalogue")
def rows(f):
    p = os.path.join(D, f)
    return list(csv.DictReader(open(p, encoding="utf-8"))) if os.path.exists(p) else []
LIC = {"CC-BY": "https://creativecommons.org/licenses/by/4.0/", "CC-BY 4.0": "https://creativecommons.org/licenses/by/4.0/",
       "CC-BY 3.0": "https://creativecommons.org/licenses/by/3.0/"}
def esc(s): return (s or "").replace("|", "/").replace("\n", " ").strip()
sk = rows("sketchfab_credits_ccby.csv"); fs = rows("freesound_credits_ccby.csv")
cnt = {f: len(rows(f + "_picks.csv")) for f in ["ambientcg", "polyhaven", "smithsonian", "sketchfab", "freesound", "mixamo_clips"]}
mx = rows("mixamo_clips.csv")
out = []
w = out.append
w("# Asset credits and licences\n")
w("Every third-party asset in the cloud catalogue, grouped by licence. The series may be monetised, so only licences that allow commercial use were taken: CC0, CC-BY, and the free-use terms of Fab, Adobe Mixamo and Epic. Nothing non-commercial (NC), no-derivatives (ND) or share-alike (SA) was taken.\n")
w("## What has to appear in the credits\n")
w("- **CC-BY items (must credit):** for each one actually used in an episode, show title, author, source link and licence, and say if it was modified. Put the episode's list in the end credits or the video description. The full lists are below; copy only the rows used.")
w("- **CC0 items:** no credit required. A general thank-you line is optional (below).")
w("- **Fab / Megascans, Mixamo, Epic Game Animation Sample:** no per-item credit required under their terms; a general line is optional.\n")
w("Suggested general line:\n")
w("> Environment scans: Quixel Megascans via Fab. Materials: ambientCG and Poly Haven (CC0). Museum references: Smithsonian Open Access (CC0). Animal models: Quaternius (CC0). Motion: Adobe Mixamo and Epic Games Game Animation Sample. Sound effects: Freesound contributors (see list).\n")
w("## CC-BY 3D models (Sketchfab), %d\n" % len(sk))
w("| Title | Author | Source | Licence |\n|---|---|---|---|")
for r in sorted(sk, key=lambda r: r["author"].lower()):
    w(f"| {esc(r['title'])} | {esc(r['author'])} | https://sketchfab.com/models/{r['id']} | [CC BY 4.0]({LIC['CC-BY']}) |")
w("\n## CC-BY sounds (Freesound), %d\n" % len(fs))
w("| Sound | Author | Source | Licence |\n|---|---|---|---|")
for r in sorted(fs, key=lambda r: (r["author"].lower(), r["title"].lower())):
    w(f"| {esc(r['title'])} | {esc(r['author'])} | {r['url']} | [{r['licence'].replace('CC-BY','CC BY')}]({LIC.get(r['licence'], LIC['CC-BY'])}) |")
w("\n## No credit required\n")
w("| Source | Items | Licence |\n|---|---|---|")
w(f"| ambientCG materials | {cnt['ambientcg']} | CC0 1.0 |")
w(f"| Poly Haven models and HDRIs | {cnt['polyhaven']} | CC0 1.0 |")
w(f"| Smithsonian Open Access 3D | {cnt['smithsonian']} | CC0 1.0 |")
w(f"| Sketchfab CC0 models | {sum(1 for r in rows('sketchfab_picks.csv') if r['licence']=='CC0')} | CC0 1.0 |")
w(f"| Freesound CC0 sounds | {sum(1 for r in rows('freesound_picks.csv') if r['licence']=='CC0')} | CC0 1.0 |")
w("| Quaternius Ultimate Animated Animals | 12 animals | CC0 1.0 |")
w("| Quixel Megascans (via Fab) | see megascans_picks.csv | Fab Standard License; free Megascans for use in Unreal Engine projects |")
w(f"| Adobe Mixamo animations | {len(mx)} clips | Mixamo terms: free for personal and commercial projects, royalty-free; not for resale as raw files |")
w("| Epic Game Animation Sample (retargeted) | 1,879 animations | Epic Content License; for use in Unreal Engine projects |")
w("\nThe licence notes here are short summaries, not legal advice: read each licence's current text before release.")
w("Raw asset files are kept in the project bucket for production only and are never redistributed.\n")
open(os.path.join(D, "CREDITS.md"), "w", encoding="utf-8").write("\n".join(out))
print("wrote CREDITS.md", len(sk), "sketchfab,", len(fs), "freesound")
