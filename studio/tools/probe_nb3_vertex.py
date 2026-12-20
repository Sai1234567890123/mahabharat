import json, subprocess, urllib.error, urllib.request

proj = "project-af55d56b-c3c7-4bf5-af5"
tok = subprocess.check_output(["gcloud", "auth", "print-access-token"], shell=True).decode().strip()

# 1. Check current job
try:
    jurl = f"https://us-central1-aiplatform.googleapis.com/v1/projects/{proj}/locations/us-central1/batchPredictionJobs/5705945493905866752"
    with urllib.request.urlopen(urllib.request.Request(jurl, headers={"Authorization": f"Bearer {tok}"}), timeout=30) as r:
        jd = json.loads(r.read().decode())
    print("CURRENT JOB:", jd.get("state"), "| model:", jd.get("model"), "| stats:", jd.get("completionStats"))
except Exception as e:
    print("JOB CHECK ERR:", e)

# 2. Probe Nano Banana 3 / Gemini 3 image model IDs
candidates = [
    ("global", "gemini-3-pro-image-preview"),
    ("global", "gemini-3.1-flash-image-preview"),
    ("global", "gemini-3-flash-image-preview"),
    ("global", "gemini-3-pro-image"),
    ("global", "gemini-3-flash-image"),
    ("us-central1", "gemini-3-pro-image-preview"),
    ("us-central1", "gemini-3.1-flash-image-preview"),
]
for loc, model in candidates:
    host = "aiplatform.googleapis.com" if loc == "global" else f"{loc}-aiplatform.googleapis.com"
    url = f"https://{host}/v1/projects/{proj}/locations/{loc}/publishers/google/models/{model}:generateContent"
    body = json.dumps({
        "contents": [{"role": "user", "parts": [{"text": "simple golden lotus flower, no text"}]}],
        "generationConfig": {"responseModalities": ["TEXT", "IMAGE"]},
    }).encode()
    req = urllib.request.Request(url, data=body, headers={"Authorization": f"Bearer {tok}", "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=25) as resp:
            d = json.loads(resp.read().decode())
            print(f"  AVAILABLE {loc}/{model}: keys={list(d.keys())}")
    except urllib.error.HTTPError as e:
        msg = e.read().decode("utf-8", errors="replace")[:140].replace("\n", " ")
        print(f"  HTTP {e.code} {loc}/{model}: {msg}")
    except Exception as e:
        print(f"  EXC {loc}/{model}: {e}")
