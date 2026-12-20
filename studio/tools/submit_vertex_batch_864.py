"""Upload clean 864-item YT+IG JSONL to GCS (gs://mahabharat-af5-archive, US-CENTRAL1)
and submit the Vertex AI Batch Prediction job (−50% cost, zero QPM 429s).
"""
from __future__ import annotations

import json
import subprocess
import urllib.error
import urllib.request
from pathlib import Path

PROJ = "project-af55d56b-c3c7-4bf5-af5"
LOC = "us-central1"
BUCKET = "mahabharat-af5-archive"
MODEL = "gemini-2.5-flash-image"

REPO = Path(__file__).resolve().parents[2]
DIR = REPO / "studio" / "episodes" / "trailer_15min" / "concept_art_1234"
SRC = DIR / "batch_yt_ig.jsonl"
CLEAN = DIR / "_batch_yt_ig_clean.jsonl"
STATE = DIR / "batch_job_state.json"


def main() -> None:
    lines = [json.loads(ln) for ln in SRC.read_text(encoding="utf-8").splitlines() if ln.strip()]
    with CLEAN.open("w", encoding="utf-8") as f:
        for obj in lines:
            f.write(json.dumps({"request": obj["request"]}, ensure_ascii=False) + "\n")
    print(f"Prepared {len(lines)} clean JSONL lines -> {CLEAN.name} ({CLEAN.stat().st_size / 1024:.1f} KB)")

    tok = subprocess.check_output(["gcloud", "auth", "print-access-token"], shell=True).decode().strip()
    gcs_in = f"gs://{BUCKET}/vertex_batch_1234/batch_yt_ig_clean.jsonl"
    gcs_out = f"gs://{BUCKET}/vertex_batch_1234/out_864/"
    # Upload directly via GCS JSON API (fast, reliable, avoids gcloud CLI hang)
    up_url = f"https://storage.googleapis.com/upload/storage/v1/b/{BUCKET}/o?uploadType=media&name=vertex_batch_1234/batch_yt_ig_clean.jsonl"
    up_req = urllib.request.Request(
        up_url,
        data=CLEAN.read_bytes(),
        headers={"Authorization": f"Bearer {tok}", "Content-Type": "application/jsonl"},
        method="POST",
    )
    with urllib.request.urlopen(up_req, timeout=45) as resp:
        up_res = json.loads(resp.read().decode("utf-8"))
    print(f"Uploaded to: {gcs_in} (size={up_res.get('size')})")

    url = f"https://{LOC}-aiplatform.googleapis.com/v1/projects/{PROJ}/locations/{LOC}/batchPredictionJobs"
    payload = {
        "displayName": "mahabharat-yt-ig-864-concept-art",
        "model": f"projects/{PROJ}/locations/{LOC}/publishers/google/models/{MODEL}",
        "inputConfig": {
            "instancesFormat": "jsonl",
            "gcsSource": {"uris": [gcs_in]},
        },
        "outputConfig": {
            "predictionsFormat": "jsonl",
            "gcsDestination": {"outputUriPrefix": gcs_out},
        },
    }
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Authorization": f"Bearer {tok}", "Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            res = json.loads(resp.read().decode("utf-8"))
        STATE.write_text(json.dumps(res, indent=2), encoding="utf-8")
        print("SUBMITTED BATCH JOB!")
        print("  name :", res.get("name"))
        print("  state:", res.get("state"))
        print("  out  :", gcs_out)
    except urllib.error.HTTPError as e:
        print(f"HTTP {e.code}: {e.read().decode('utf-8', errors='replace')[:1000]}")
        raise SystemExit(1)


if __name__ == "__main__":
    main()
