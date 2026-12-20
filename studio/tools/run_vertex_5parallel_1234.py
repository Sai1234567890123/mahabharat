"""5-Parallel Vertex AI (`us-central1/gemini-2.5-flash-image`, Nano Banana family)
Concept-Art Batch Generator for all 1,234 Mahabharat concepts.

- Automatically refreshes GCP OAuth token via `gcloud auth print-access-token`.
- Builds bespoke prompts from REAL research data (YouTube 16 fields, 330-reel deep
  analysis cards, NB3 asset prompts, and 22-world W1-W8 prompts).
- Writes PNGs directly to `studio/episodes/trailer_15min/concept_art_1234/<ITEM_ID>.png`
  and auto-skips already generated items so it is 100% resumable.
- Automatically re-syncs `manifest_1234.json` + `PHASE1_1234_APPROVAL_CONSOLE.html`
  at completion.

Usage:
  python studio/tools/run_vertex_5parallel_1234.py --limit 10
  python studio/tools/run_vertex_5parallel_1234.py --limit 1234 --workers 5
"""
from __future__ import annotations

import argparse
import base64
import csv
import json
import subprocess
import threading
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
TDIR = REPO / "studio" / "episodes" / "trailer_15min"
SB_JSON = TDIR / "BALANCED_1234_10ACTS_STORYBOARD.json"
LIB_DIR = REPO / "studio" / "refs" / "library"
OUT_DIR = TDIR / "concept_art_1234"
OUT_DIR.mkdir(parents=True, exist_ok=True)

PROJECT = "project-af55d56b-c3c7-4bf5-af5"
LOCATION = "us-central1"
MODEL = "gemini-2.5-flash-image"
URL = f"https://{LOCATION}-aiplatform.googleapis.com/v1/projects/{PROJECT}/locations/{LOCATION}/publishers/google/models/{MODEL}:generateContent"

STYLE_LOCK = (
    "Painterly 3D animated epic film concept art (Mythic Arcane-Realism), visible soft brushwork, "
    "broad value shapes, crisp silhouettes, warm low-sun key light (#FFC27A) vs cool slate-blue shadow (#3E5A86), "
    "ancient India only. Original design, mustache-free clean-shaven Arjuna & Karna, zero gore, "
    "zero modern objects, zero Mughal domes/minarets, zero Western castles/armor, zero text/watermarks."
)

_tok_lock = threading.Lock()
_tok_val = ""
_tok_ts = 0.0


def get_token() -> str:
    global _tok_val, _tok_ts
    with _tok_lock:
        if not _tok_val or (time.time() - _tok_ts) > 2400:
            _tok_val = subprocess.check_output(["gcloud", "auth", "print-access-token"], shell=True).decode().strip()
            _tok_ts = time.time()
        return _tok_val


def load_csv(name: str, id_col: str) -> dict[str, dict[str, str]]:
    p = LIB_DIR / name
    out: dict[str, dict[str, str]] = {}
    if not p.exists():
        return out
    with p.open("r", encoding="utf-8-sig", errors="replace") as f:
        for r in csv.DictReader(f):
            k = (r.get(id_col) or "").strip()
            if k:
                out[k] = {ck.strip(): (cv or "").strip() for ck, cv in r.items()}
    return out


def build_prompt(it: dict, act_title: str, act_lens: str, act_pal: str, cons: dict, deep: dict, cards: dict) -> str:
    iid = it["item_id"]
    grp = it["group"]
    if grp == "NB3_ASSETS" and it.get("prompt"):
        return f"{it['prompt']} {STYLE_LOCK}"
    if grp == "WORLD_22_PROMPTS" and it.get("prompt"):
        return f"{it['prompt']} {STYLE_LOCK}"
    if grp == "YOUTUBE_150":
        return (
            f"16:9 widescreen concept art demonstrating Blender/film technique '{it['title']}' "
            f"applied to Mahabharata Trailer Act {it['balanced_act']} ({act_title}, {act_lens}, palette {act_pal}). "
            f"Scene action: {it.get('yt_action') or it.get('yt_demo') or it.get('reason')}. "
            f"Cast: {it.get('yt_cast') or 'Mahabharata warriors'}. "
            f"Visual style cue: {it.get('yt_concepts', '')[:220]}. {STYLE_LOCK}"
        )
    if grp == "CONCEPT_REBUILD_722":
        c = cons.get(iid, {})
        d = deep.get(iid, {})
        card = cards.get(iid, {})
        if c:
            return (
                f"16:9 widescreen cinematic keyframe: {c.get('concept_title') or it['title']} "
                f"(Act {it['balanced_act']} — {act_title}). "
                f"Shot: {c.get('original_shot_description','')}. "
                f"Camera: {c.get('camera_plan','')}. Lighting: {c.get('lighting_plan','')}. "
                f"VFX: {c.get('vfx_requirements','')}. {STYLE_LOCK}"
            )
        return (
            f"16:9 widescreen original Mahabharata adaptation of reel study {iid} "
            f"(Act {it['balanced_act']} — {act_title}, {act_lens}, palette {act_pal}). "
            f"Action: {card.get('visible_action') or it.get('reason')}. "
            f"Camera: {d.get('shot_scale','')} {d.get('camera_angle','')} {d.get('camera_movement','')}. "
            f"Lighting: {d.get('lighting','')}. Palette: {d.get('palette','')}. {STYLE_LOCK}"
        )
    return f"16:9 widescreen cinematic Mahabharata Act {it['balanced_act']} ({act_title}, {act_lens}, palette {act_pal}). {STYLE_LOCK}"


def gen_one(task: tuple[str, str, str]) -> tuple[str, bool, str]:
    iid, prompt, out_str = task
    out_p = Path(out_str)
    if out_p.exists() and out_p.stat().st_size > 10_000:
        return (iid, True, "SKIP_EXISTS")
    body = json.dumps({
        "contents": [{"role": "user", "parts": [{"text": prompt}]}],
        "generationConfig": {"responseModalities": ["TEXT", "IMAGE"]},
    }).encode("utf-8")

    for attempt in range(1, 4):
        try:
            tok = get_token()
            req = urllib.request.Request(
                URL, data=body,
                headers={"Authorization": f"Bearer {tok}", "Content-Type": "application/json"},
            )
            with urllib.request.urlopen(req, timeout=60) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            for cand in data.get("candidates", []):
                for part in cand.get("content", {}).get("parts", []):
                    inline = part.get("inlineData") or part.get("inline_data")
                    if inline and inline.get("data"):
                        raw = base64.b64decode(inline["data"])
                        out_p.write_bytes(raw)
                        return (iid, True, f"OK ({len(raw)//1024} KB)")
            return (iid, False, "NO_IMAGE_PART")
        except urllib.error.HTTPError as e:
            msg = e.read().decode("utf-8", errors="replace")[:160]
            if e.code in (429, 500, 503) and attempt < 3:
                time.sleep(3 * attempt)
                continue
            return (iid, False, f"HTTP {e.code}: {msg}")
        except Exception as e:
            if attempt < 3:
                time.sleep(2 * attempt)
                continue
            return (iid, False, f"EXC: {e}")
    return (iid, False, "MAX_RETRIES")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=10, help="Max new images to generate in this run")
    ap.add_argument("--workers", type=int, default=5, help="Parallel worker threads")
    ap.add_argument("--group", default="", help="Optional filter: YOUTUBE_150, CONCEPT_REBUILD_722, NB3_ASSETS, WORLD_22_PROMPTS")
    args = ap.parse_args()

    sb = json.loads(SB_JSON.read_text(encoding="utf-8"))
    cons = load_csv("03_concepts.csv", "concept_id")
    deep = load_csv("07_deep_style_matrix.csv", "reference_id")
    cards = load_csv("02_analysis_cards.csv", "reference_id")

    tasks: list[tuple[str, str, str]] = []
    for act_obj in sb["acts"]:
        for it in act_obj["items"]:
            iid = it["item_id"]
            if it["group"] == "ACT_KEYFRAMES_10" and iid != "ACT-08":
                continue
            if args.group and it["group"] != args.group:
                continue
            out_p = OUT_DIR / f"{iid}.png"
            if out_p.exists() and out_p.stat().st_size > 10_000:
                continue
            prompt = build_prompt(it, act_obj["title"], act_obj["lens"], act_obj["palette"], cons, deep, cards)
            tasks.append((iid, prompt, str(out_p)))

    todo = tasks[: args.limit]
    print(f"QUEUED: {len(todo)} of {len(tasks)} pending | WORKERS={args.workers} | MODEL={MODEL}")
    if not todo:
        print("Nothing to generate.")
        return

    ok_n = fail_n = 0
    t0 = time.time()
    with ThreadPoolExecutor(max_workers=args.workers) as ex:
        futs = [ex.submit(gen_one, t) for t in todo]
        for fut in as_completed(futs):
            iid, ok, info = fut.result()
            if ok:
                ok_n += 1
            else:
                fail_n += 1
            print(f"  [{'OK' if ok else 'FAIL'}] {iid}: {info}")
    print(f"FINISHED in {time.time()-t0:.1f}s -> OK={ok_n}, FAIL={fail_n}")

    # Re-sync manifest + HTML console automatically!
    subprocess.run(["python", str(REPO / "studio" / "tools" / "phase1_5agent_pipeline.py")], check=True)


if __name__ == "__main__":
    main()
