"""Steps for the Unreal side, run one at a time through remote Python so shaders can compile between them.
  exec(open(r"C:/Users/dharm/MahabharatBuild/youtube_demos/ue/run_ue_all.py").read()); step("study")
"""
import importlib, json, os, sys, traceback
sys.path.insert(0, r"C:/Users/dharm/MahabharatBuild/youtube_demos/ue")
import yt_ue
importlib.reload(yt_ue)
import unreal

R = r"C:/Users/dharm/MahabharatBuild/youtube_demos"
LOG = R + "/out_ue/ue_log.json"


def _log(k, v):
    d = json.load(open(LOG)) if os.path.exists(LOG) else {}
    d[k] = v
    json.dump(d, open(LOG, "w"), indent=1)


def step(name):
    if name == "study":
        for fn in ("demo_073", "demo_039", "demo_061", "demo_032", "demo_106"):
            try:
                _log(fn, {"ok": True, "result": str(getattr(yt_ue, fn)())})
            except Exception:
                _log(fn, {"ok": False, "error": traceback.format_exc()[-1500:]})
    elif name == "scenes":
        glbs = json.load(open(R + "/out_ue/glbs.json"))
        _log("scenes", {"placed": str(yt_ue.scenes_level([(g["id"], g["title"], g["glb"]) for g in glbs]))})
    elif name == "gallery":
        cards = [c for c in json.load(open(R + "/cards_all.json")) if c["png"]]
        _log("gallery", {"cards": yt_ue.gallery([(c["id"], c["title"], c["png"]) for c in cards])})
    return json.load(open(LOG)) if os.path.exists(LOG) else {}
