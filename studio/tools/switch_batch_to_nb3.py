"""Cancel the queued gemini-2.5-flash-image batch job (5705945493905866752)
and submit the 864-item YT+IG Batch Prediction job on the confirmed LIVE
endpoint: global/gemini-nano-banana-3 (1K resolution, Batch -50%, ~$14.69).
"""
from __future__ import annotations

import json
import subprocess
import urllib.error
import urllib.request
from pathlib import Path

PROJ = "project-af55d56b-c3c7-4bf5-af5"
PROJ_NUM = "1051787994306"
OLD_JOB = f"projects/{PROJ_NUM}/locations/us-central1/batchPredictionJobs/5705945493905866752"
GCS_IN = "gs://mahabharat-af5-archive/vertex_batch_1234/batch_yt_ig_clean.jsonl"
GCS_OUT = "gs://mahabharat-af5-archive/vertex_batch_1234/out_864_nb3/"

REPO = Path(__file__).resolve().parents[2]
DIR = REPO / "studio" / "episodes" / "trailer_15min" / "concept_art_1234"
STATE_NB3 = DIR / "batch_job_nb3_state.json"


def main() -> None:
    tok = subprocess.check_output(["gcloud", "auth", "print-access-token"], shell=True).decode().strip()

    # 1. Cancel old gemini-2.5-flash-image job cleanly
    cancel_url = f"https://us-central1-aiplatform.googleapis.com/v1/{OLD_JOB}:cancel"
    try:
        req = urllib.request.Request(cancel_url, data=b"{}", headers={"Authorization": f"Bearer {tok}", "Content-Type": "application/json"}, method="POST")
        with urllib.request.urlopen(req, timeout=30) as r:
            print("CANCELLED OLD 2.5-flash JOB -> HTTP", r.status)
    except urllib.error.HTTPError as e:
        print(f"CANCEL OLD NOTE: HTTP {e.code} {e.read().decode('utf-8','replace')[:180]}")
    except Exception as e:
        print(f"CANCEL OLD NOTE: {e}")

    # 2. Submit new Batch Prediction job on global/gemini-nano-banana-3 (1K)
    sub_url = f"https://aiplatform.googleapis.com/v1/projects/{PROJ}/locations/global/batchPredictionJobs"
    payload = {
        "displayName": "mahabharat-yt-ig-864-nano-banana-3-1k",
        "model": f"projects/{PROJ}/locations/global/publishers/google/models/gemini-nano-banana-3",
        "inputConfig": {
            "instancesFormat": "jsonl",
            "gcsSource": {"uris": [GCS_IN]},
        },
        "outputConfig": {
            "predictionsFormat": "jsonl",
            "gcsDestination": {"outputUriPrefix": GCS_OUT},
        },
    }
    req2 = urllib.request.Request(
        sub_url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Authorization": f"Bearer {tok}", "Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req2, timeout=30) as r2:
            res = json.loads(r2.read().decode("utf-8"))
        STATE_NB3.write_text(json.dumps(res, indent=2), encoding="utf-8")
        print("SUBMITTED NANO BANANA 3 (1K) BATCH JOB!")
        print("  name :", res.get("name"))
        print("  state:", res.get("state"))
        print("  model:", res.get("model"))
        print("  out  :", GCS_OUT)
    except urllib.error.HTTPError as e:
        print(f"SUBMIT NB3 HTTP {e.code}: {e.read().decode('utf-8','replace')[:600]}")
        raise SystemExit(1)


if __name__ == "__main__":
    main()
