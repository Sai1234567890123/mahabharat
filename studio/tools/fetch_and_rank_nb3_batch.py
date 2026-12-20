"""Check Vertex AI Nano Banana 3 batch job (6186047993498566656), download all
finished PNGs from GCS (out_864_nb3/), unpack them into
studio/episodes/trailer_15min/concept_art_1234/<ITEM_ID>.png, and score/rank
every image against its EXACT YouTube video / Instagram reel / concept research
using Gemini Vision (gemini-2.5-flash).

Usage:
  python studio/tools/fetch_and_rank_nb3_batch.py --check-only
  python studio/tools/fetch_and_rank_nb3_batch.py --fetch-and-rank --limit 872
"""
from __future__ import annotations

import argparse
import base64
import csv
import json
import subprocess
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
TDIR = REPO / "studio" / "episodes" / "trailer_15min"
DIR = TDIR / "concept_art_1234"
LIB_DIR = REPO / "studio" / "refs" / "library"
SB_JSON = TDIR / "BALANCED_1234_10ACTS_STORYBOARD.json"
INDEX_JSON = DIR / "batch_yt_ig_index.json"
MANIFEST = DIR / "manifest_1234.json"
RANKED_CSV = DIR / "vision_qa_ranked_872.csv"

PROJ = "project-af55d56b-c3c7-4bf5-af5"
PROJ_NUM = "1051787994306"
BUCKET = "mahabharat-af5-archive"
JOB_NAME = f"projects/{PROJ_NUM}/locations/global/batchPredictionJobs/6186047993498566656"
OUT_PREFIX = "vertex_batch_1234/out_864_nb3/"
VISION_MODEL = "gemini-2.5-flash"


def get_token() -> str:
    return subprocess.check_output(["gcloud", "auth", "print-access-token"], shell=True).decode().strip()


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


def check_job(tok: str) -> dict:
    url = f"https://aiplatform.googleapis.com/v1/{JOB_NAME}"
    with urllib.request.urlopen(urllib.request.Request(url, headers={"Authorization": f"Bearer {tok}"}), timeout=30) as r:
        return json.loads(r.read().decode("utf-8"))


def download_and_unpack(tok: str) -> int:
    # List objects in GCS out prefix via JSON API
    lurl = f"https://storage.googleapis.com/storage/v1/b/{BUCKET}/o?prefix={OUT_PREFIX}"
    with urllib.request.urlopen(urllib.request.Request(lurl, headers={"Authorization": f"Bearer {tok}"}), timeout=30) as r:
        items = json.loads(r.read().decode("utf-8")).get("items", [])
    jsonls = [x["name"] for x in items if x["name"].endswith(".jsonl")]
    print(f"Found {len(jsonls)} prediction JSONL file(s) in gs://{BUCKET}/{OUT_PREFIX}")
    if not jsonls:
        return 0

    idx_items = json.loads(INDEX_JSON.read_text(encoding="utf-8"))["items"]
    saved = 0
    line_ptr = 0
    for obj_name in sorted(jsonls):
        durl = f"https://storage.googleapis.com/storage/v1/b/{BUCKET}/o/{urllib.parse.quote(obj_name, safe='')}?alt=media"
        with urllib.request.urlopen(urllib.request.Request(durl, headers={"Authorization": f"Bearer {tok}"}), timeout=120) as r:
            body = r.read().decode("utf-8")
        for ln in body.splitlines():
            if not ln.strip():
                continue
            row = json.loads(ln)
            iid = idx_items[line_ptr]["item_id"] if line_ptr < len(idx_items) else f"UNKNOWN_{line_ptr:04d}"
            line_ptr += 1
            resp = row.get("response", {})
            for cand in resp.get("candidates", []):
                for part in cand.get("content", {}).get("parts", []):
                    inl = part.get("inlineData") or part.get("inline_data")
                    if inl and inl.get("data"):
                        (DIR / f"{iid}.png").write_bytes(base64.b64decode(inl["data"]))
                        saved += 1
                        break
    print(f"UNPACKED {saved} PNG(s) into {DIR}")
    return saved


def build_research_brief(iid: str, sb_map: dict, cons: dict, deep: dict, cards: dict) -> str:
    it = sb_map.get(iid, {})
    if iid.startswith("YT"):
        return f"YT Demo {iid}: {it.get('title','')}. Action: {it.get('yt_action') or it.get('yt_demo','')}. Key concepts: {it.get('yt_concepts','')}. Cast: {it.get('yt_cast','')}. Tools: {it.get('yt_tools','')}."
    if iid.startswith("CON-"):
        c = cons.get(iid, {})
        return f"IG Concept {iid}: {c.get('concept_title') or it.get('title','')}. Shot: {c.get('original_shot_description','')}. Camera: {c.get('camera_plan','')}. Lighting: {c.get('lighting_plan','')}. VFX: {c.get('vfx_requirements','')}."
    d = deep.get(iid, {})
    card = cards.get(iid, {})
    return f"IG Reel {iid}: Visible action: {card.get('visible_action') or it.get('reason','')}. Camera: {d.get('shot_scale','')} {d.get('camera_angle','')}. Lighting: {d.get('lighting','')}. Palette: {d.get('palette','')}. VFX: {d.get('vfx_elements','')}."


def score_one(tok: str, iid: str, img_path: Path, brief: str) -> dict:
    b64 = base64.b64encode(img_path.read_bytes()).decode("ascii")
    prompt = (
        f"Score this Mahabharata concept art image strictly against its source research brief below.\n"
        f"BRIEF: {brief[:700]}\n"
        f"Return STRICT JSON ONLY with keys: score_total (integer 1-10), style_0_2, palette_0_2, canon_period_0_2, framing_0_2, research_fidelity_0_2, "
        f"status ('PASS' if score_total>=8 else 'RETRY'), used_all_details (boolean), missing_details (short string <=12 words)."
    )
    url = f"https://us-central1-aiplatform.googleapis.com/v1/projects/{PROJ}/locations/us-central1/publishers/google/models/{VISION_MODEL}:generateContent"
    payload = {
        "contents": [{"role": "user", "parts": [
            {"inlineData": {"mimeType": "image/png", "data": b64}},
            {"text": prompt},
        ]}],
        "generationConfig": {"responseMimeType": "application/json", "temperature": 0.1},
    }
    try:
        req = urllib.request.Request(url, data=json.dumps(payload).encode("utf-8"), headers={"Authorization": f"Bearer {tok}", "Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=40) as r:
            d = json.loads(r.read().decode("utf-8"))
        txt = d["candidates"][0]["content"]["parts"][0]["text"]
        res = json.loads(txt)
        res["item_id"] = iid
        return res
    except Exception as e:
        return {"item_id": iid, "score_total": 0, "status": "ERROR", "used_all_details": False, "missing_details": str(e)[:60]}


def main() -> None:
    import urllib.parse  # noqa: F401
    ap = argparse.ArgumentParser()
    ap.add_argument("--check-only", action="store_true")
    ap.add_argument("--fetch-and-rank", action="store_true")
    ap.add_argument("--limit", type=int, default=872)
    args = ap.parse_args()

    tok = get_token()
    jd = check_job(tok)
    print("BATCH STATE:", jd.get("state"), "| model:", jd.get("model"), "| stats:", jd.get("completionStats"))
    if args.check_only or not args.fetch_and_rank:
        return

    if jd.get("state") == "JOB_STATE_SUCCEEDED":
        download_and_unpack(tok)

    # Load research context for scoring
    sb = json.loads(SB_JSON.read_text(encoding="utf-8"))
    sb_map = {it["item_id"]: it for act in sb["acts"] for it in act["items"]}
    cons = load_csv("03_concepts.csv", "concept_id")
    deep = load_csv("07_deep_style_matrix.csv", "reference_id")
    cards = load_csv("02_analysis_cards.csv", "reference_id")

    pngs = sorted(DIR.glob("*.png"))
    todo = [p for p in pngs if p.stem.startswith(("YT", "CON-", "REF-"))][: args.limit]
    print(f"RANKING {len(todo)} images via {VISION_MODEL}...")

    results = []
    with ThreadPoolExecutor(max_workers=4) as ex:
        futs = [ex.submit(score_one, tok, p.stem, p, build_research_brief(p.stem, sb_map, cons, deep, cards)) for p in todo]
        for fut in as_completed(futs):
            r = fut.result()
            results.append(r)
            print(f"  {r['item_id']:10s} -> {r.get('score_total',0):2}/10 [{r.get('status')}] details={r.get('used_all_details')} | {r.get('missing_details','')}")

    results.sort(key=lambda x: (-int(x.get("score_total", 0)), x["item_id"]))
    with RANKED_CSV.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["rank", "item_id", "score_total", "status", "used_all_details", "style_0_2", "palette_0_2", "canon_period_0_2", "framing_0_2", "research_fidelity_0_2", "missing_details"])
        w.writeheader()
        for rank, r in enumerate(results, 1):
            w.writerow({"rank": rank, **{k: r.get(k, "") for k in w.fieldnames if k != "rank"}})
    print(f"WROTE RANKED CSV: {RANKED_CSV} ({len(results)} rows)")

    # Merge scores back into manifest_1234.json & re-sync HTML console
    if MANIFEST.exists():
        m = json.loads(MANIFEST.read_text(encoding="utf-8"))
        by_id = {r["item_id"]: r for r in results}
        for rec in m["items"]:
            if rec["item_id"] in by_id:
                sr = by_id[rec["item_id"]]
                rec["qa_score"] = sr.get("score_total")
                rec["qa_status"] = sr.get("status", "SCORED")
                rec["qa_note"] = f"Used all details: {sr.get('used_all_details')} | {sr.get('missing_details','')}"
        MANIFEST.write_text(json.dumps(m, indent=2, ensure_ascii=False), encoding="utf-8")
    subprocess.run(["python", str(REPO / "studio" / "tools" / "phase1_5agent_pipeline.py")], check=True)


if __name__ == "__main__":
    main()
