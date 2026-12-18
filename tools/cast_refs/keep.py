import json, pathlib, subprocess, sys
cid = sys.argv[1]; keep = {int(x) for x in sys.argv[2].split(",") if x} if len(sys.argv) > 2 and sys.argv[2] != "-" else set()
k = json.loads((pathlib.Path(r"D:\mahabharat_refs") / cid / "candidates.json").read_text())
rej = [str(x["n"]) for x in k if x["n"] not in keep] or ["0"]
subprocess.run([sys.executable, "-I", "refs100.py", "final", cid, ",".join(rej)])
