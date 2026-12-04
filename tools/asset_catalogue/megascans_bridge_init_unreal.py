# Scratch-project bridge for the Megascans batch script (tools/asset_catalogue/install_megascans_batch.ps1).
# cmd/<id>.json -> out/<id>.json
#   {"tool": "<FabToolset tool>", "args": {...}}   read tools always; InstallFabListing only while
#                                                  bridge/install_enabled.flag exists (the batch script,
#                                                  run by sai, creates it and removes it when done)
#   {"kind": "save"}                               save dirty assets under /Game
#   {"kind": "delete", "path": "/Game/..."}        delete an imported folder (never /Game/Python)
#   {"kind": "quit"}
import json, os, time, traceback
import unreal
BASE = "C:/Users/dharm/MahabharatBuild/scratch/bridge"; CMD, OUT = BASE + "/cmd", BASE + "/out"
FLAG = BASE + "/install_enabled.flag"
TOOLSET = "FabToolset.FabToolset"
READ = {"SearchFabListings", "SearchFabSellers", "GetFabListingDetails", "SearchFabMyLibrary"}
pending = {}; last = [0.0]

def write(cid, obj):
    t = OUT + "/" + cid + ".tmp"
    with open(t, "w", encoding="utf-8") as f: json.dump(obj, f)
    os.replace(t, OUT + "/" + cid + ".json")

def tick(dt):
    now = time.time()
    if now - last[0] < 0.5: return
    last[0] = now
    for cid, (res, t0) in list(pending.items()):
        if res.get_editor_property("is_complete"):
            err = res.get_editor_property("error")
            write(cid, {"ok": not err, "error": err, "value": res.get_editor_property("value")}); del pending[cid]
        elif now - t0 > 180:
            write(cid, {"ok": False, "error": "timeout"}); del pending[cid]
    for fn in sorted(os.listdir(CMD)):
        if not fn.endswith(".json"): continue
        cid = fn[:-5]; p = CMD + "/" + fn
        try:
            with open(p, encoding="utf-8") as f: c = json.load(f)
        except Exception: continue
        os.remove(p)
        try:
            kind = c.get("kind", "tool")
            if kind == "quit":
                write(cid, {"ok": True}); unreal.SystemLibrary.quit_editor(); return
            if kind == "save":
                ok = unreal.EditorAssetLibrary.save_directory("/Game", only_if_is_dirty=True, recursive=True)
                write(cid, {"ok": bool(ok)}); continue
            if kind == "delete":
                path = c.get("path", "")
                if not path.startswith("/Game/") or path.rstrip("/") in ("/Game", "/Game/Python"):
                    write(cid, {"ok": False, "error": "refused path " + path}); continue
                ok = unreal.EditorAssetLibrary.delete_directory(path) if unreal.EditorAssetLibrary.does_directory_exist(path) else True
                write(cid, {"ok": bool(ok)}); continue
            tool = c.get("tool")
            if tool not in READ and not (tool == "InstallFabListing" and os.path.exists(FLAG)):
                write(cid, {"ok": False, "error": "tool not allowed now: " + str(tool)}); continue
            pending[cid] = (unreal.ToolsetRegistry.execute_tool(TOOLSET, tool, json.dumps(c.get("args", {}))), now)
        except Exception:
            write(cid, {"ok": False, "error": traceback.format_exc()})

os.makedirs(CMD, exist_ok=True); os.makedirs(OUT, exist_ok=True)
unreal.register_slate_post_tick_callback(tick)
write("ready", {"ok": True, "t": time.time()})
