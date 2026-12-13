"""Import the cleaned NB3 TRELLIS.2 props into MahabharataWorld and dress L_Kurukshetra / L_Hastinapur.

Run inside Unreal 5.8 (works with -nullrhi):
  UnrealEditor.exe MahabharataWorld.uproject -nullrhi -unattended -ExecutePythonScript="<this file>"
Reads dress_config.json next to this file.

1. imports <clean_dir>/<id>.glb into /Game/Props/NB3/<id>/ (Interchange glTF), Nanite on;
2. per level: deletes actors labelled NB3_*, then scatters each set's props inside the view of every
   camera in the level (CineCameraActor), dropping them on the ground with a line trace and
   rejecting spots that overlap existing actors; small hand props are laid flat;
3. adds a close-up camera NB3_CAM_<n> on the busiest cluster of each camera view;
4. saves the levels, writes <out>/placed_<level>.json, quits the editor when --quit is set.
"""
import json
import math
import os
import random
import sys
import traceback

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
CFG = json.load(open(os.path.join(HERE, "dress_config.json")))
CLEAN = CFG["clean_dir"]
REPORT = json.load(open(os.path.join(CLEAN, "report.json")))
DEST = "/Game/Props/NB3"
GROUND_LABELS = set()
LOG = open(os.path.join(HERE, "logs", "ue_dress.log"), "a", encoding="utf-8")

eal = unreal.EditorAssetLibrary
actor_sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
level_sub = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)


def log(msg):
    unreal.log(f"[NB3] {msg}")
    LOG.write(msg + "\n")
    LOG.flush()


# ------------------------------------------------------------------ import
def mesh_for(rid):
    folder = f"{DEST}/{rid}"
    if not eal.does_directory_exist(folder):
        return None
    for p in eal.list_assets(folder, recursive=True, include_folder=False):
        a = eal.find_asset_data(p)
        if a.asset_class_path.asset_name == "StaticMesh":
            return eal.load_asset(p)
    return None


def import_all():
    todo = []
    for rid, r in sorted(REPORT.items()):
        if not r.get("ok") or r.get("sets") == "skip":
            continue
        if mesh_for(rid) is None or rid in CFG.get("reimport", []):
            t = unreal.AssetImportTask()
            t.filename = os.path.join(CLEAN, f"{rid}.glb")
            t.destination_path = f"{DEST}/{rid}"
            t.automated = True
            t.replace_existing = True
            t.save = True
            todo.append((rid, t))
    cap = int(os.environ.get("NB3_MAX_IMPORTS", "0") or 0)
    log(f"importing {len(todo)} props" + (f", {cap} this session" if cap else ""))
    if cap:
        todo = todo[:cap]
    tools = unreal.AssetToolsHelpers.get_asset_tools()
    for i in range(0, len(todo), 10):  # small chunks keep memory down on the 8 GB PC
        chunk = todo[i:i + 10]
        tools.import_asset_tasks([t for _, t in chunk])
        for rid, _ in chunk:
            m = mesh_for(rid)
            if m is None:
                log(f"  {rid} import FAILED")
                continue
            ns = m.get_editor_property("nanite_settings")
            ns.enabled = True
            m.set_editor_property("nanite_settings", ns)
            body = m.get_editor_property("body_setup")
            if body:
                body.set_editor_property("collision_trace_flag", unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
            eal.save_loaded_asset(m)
            log(f"  {rid} ok")
        unreal.SystemLibrary.collect_garbage()


# ------------------------------------------------------------------ placement
def world():
    return unreal.EditorLevelLibrary.get_editor_world()


def ground_at(x, y, top=60000.0, bottom=-20000.0, ignore=()):
    hit = unreal.SystemLibrary.line_trace_single(
        world(), unreal.Vector(x, y, top), unreal.Vector(x, y, bottom),
        unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, list(ignore),
        unreal.DrawDebugTrace.NONE, True)
    if hit is None:
        return None
    t = hit.to_tuple()
    blocking, z, actor = t[0], t[4].z, t[9]
    if not blocking:
        return None
    return z, actor


HEIGHTS = None


def grid_ground(x, y):
    """Height in cm from a build_kit.py terrain_heights.json grid (Blender coordinates, Y flipped)."""
    h = HEIGHTS
    fx = min(max((x / 100 - h["x0_m"]) / h["res_m"], 0), h["nx"] - 1.001)
    fy = min(max((-y / 100 - h["y0_m"]) / h["res_m"], 0), h["ny"] - 1.001)
    i, j = int(fx), int(fy)
    u, v = fx - i, fy - j
    c = h["cm"]
    return (c[j][i] * (1 - u) + c[j][i + 1] * u) * (1 - v) + (c[j + 1][i] * (1 - u) + c[j + 1][i + 1] * u) * v


def ground_or_grid(x, y):
    g = ground_at(x, y)
    if g is None and HEIGHTS is not None:
        return grid_ground(x, y), None
    return g


def free_spot(x, y, z, half, ground_actor, ignore):
    """True when a box of half-extents `half` (cm) standing on z touches nothing but the ground."""
    centre = unreal.Vector(x, y, z + half[2] + 15.0)
    types = [unreal.ObjectTypeQuery.OBJECT_TYPE_QUERY1, unreal.ObjectTypeQuery.OBJECT_TYPE_QUERY2]
    hits = unreal.SystemLibrary.box_overlap_actors(world(), centre, unreal.Vector(*half), types, None, list(ignore))
    hits = hits[1] if isinstance(hits, tuple) else hits
    for a in hits or []:
        if a != ground_actor and a.get_actor_label() not in GROUND_LABELS:
            return False
    return True


def cameras():
    cams = [a for a in actor_sub.get_all_level_actors() if isinstance(a, unreal.CameraActor)]
    cams = [c for c in cams if not c.get_actor_label().startswith("NB3_")]
    return sorted(cams, key=lambda c: c.get_actor_label())


def cam_fov(cam):
    if isinstance(cam, unreal.CineCameraActor):
        return cam.get_cine_camera_component().get_editor_property("field_of_view")
    return cam.camera_component.get_editor_property("field_of_view")


def spawn(rid, mesh, x, y, z, yaw, lay, dims_cm, folder):
    rot = unreal.Rotator(roll=90.0 if lay else 0.0, pitch=0.0, yaw=yaw)
    lift = dims_cm[1] / 2 if lay else 0.0
    a = actor_sub.spawn_actor_from_object(mesh, unreal.Vector(x, y, z + lift - 2.0), rot)
    a.set_actor_label(f"NB3_{rid}_{REPORT[rid]['name'].replace(' ', '')}")
    a.set_folder_path(f"NB3/{folder}")
    return a


def dress_level(lv):
    path = lv["map"]
    log(f"--- {path}")
    level_sub.load_level(path)
    for a in actor_sub.get_all_level_actors():
        if a.get_actor_label().startswith("NB3_"):
            actor_sub.destroy_actor(a)
    global HEIGHTS, GROUND_LABELS
    HEIGHTS = json.load(open(lv["heights"])) if lv.get("heights") else None
    GROUND_LABELS = set(lv.get("ground_labels", []))
    rng = random.Random(lv.get("seed", 7))
    meshes = {}
    for rid in {r for g in lv["groups"] for r in g["ids"]}:
        if rid in REPORT and REPORT[rid].get("ok"):
            m = mesh_for(rid)
            if m:
                meshes[rid] = m
    placed, clusters = [], []
    cams = cameras()
    only = lv.get("cameras")
    if only:
        cams = [c for c in cams if c.get_actor_label() in only]
    log(f"cameras: {[c.get_actor_label() for c in cams]}; props available: {len(meshes)}")
    for cam in cams:
        loc, rot = cam.get_actor_location(), cam.get_actor_rotation()
        half_fov = math.radians(cam_fov(cam)) * 0.42
        cam_here = []
        group_pts = {}
        gc = ground_or_grid(loc.x, loc.y)
        cam_h = (loc.z - gc[0]) / 100 if gc else 0.0
        for g in lv["groups"]:
            ids = [r for r in g["ids"] if r in meshes]
            if not ids:
                continue
            dmin, dmax = g["dist_m"]
            around = g.get("around")  # scatter round props already placed by another group in this view
            if around and not group_pts.get(around):
                continue
            if cam_h > 15 and not around:  # high establishing shot: small near props would sit under the frame
                if dmax < 40:
                    continue
                dmin, dmax = dmin * 3, dmax * 3
            for _ in range(g["count"]):
                rid = rng.choice(ids)
                d = [v * 100 for v in REPORT[rid]["dims_m"]]  # x, y, z in cm (glTF y-up swapped by importer)
                lay = g.get("lay", False)
                for _try in range(25):
                    dist = rng.uniform(dmin, dmax) * 100
                    if around:
                        c0 = rng.choice(group_pts[around])
                        ang = rng.uniform(0, 2 * math.pi)
                        x, y = c0[0] + dist * math.cos(ang), c0[1] + dist * math.sin(ang)
                    else:
                        ang = math.radians(rot.yaw) + rng.uniform(-half_fov, half_fov)
                        x, y = loc.x + dist * math.cos(ang), loc.y + dist * math.sin(ang)
                    gh = ground_or_grid(x, y)
                    if gh is None:
                        continue
                    z, gact = gh
                    if abs(z - loc.z) > g.get("max_drop_m", 60) * 100:
                        continue
                    if lay:  # rolled 90 degrees: height becomes the footprint, depth the height
                        r, h = max(d[0], d[2]) / 2, d[1] / 2
                    else:
                        r, h = max(d[0], d[1]) / 2, d[2] / 2
                    half = [r * 0.85, r * 0.85, h * 0.9]
                    if not free_spot(x, y, z, half, gact, []):
                        continue
                    a = spawn(rid, meshes[rid], x, y, z, rng.uniform(0, 360), lay, d,
                              f"{cam.get_actor_label()}/{g['name']}")
                    placed.append({"id": rid, "cam": cam.get_actor_label(), "group": g["name"],
                                   "loc": [round(x), round(y), round(z)]})
                    cam_here.append((x, y, z))
                    group_pts.setdefault(g["name"], []).append((x, y, z))
                    break
        n_close = lv.get("closeups", 1)
        if cam_here:
            # close-ups on points spread through the view: sort by distance, take evenly spaced ones
            pts = sorted(cam_here, key=lambda p: (p[0] - loc.x) ** 2 + (p[1] - loc.y) ** 2)
            for k in range(min(n_close, len(pts))):
                clusters.append((cam, pts[int((k + 0.5) * len(pts) / n_close)]))
        log(f"  {cam.get_actor_label()}: placed {len(cam_here)}")
    n = 0
    for cam, p in clusters:
        base = cam.get_actor_rotation().yaw
        best = None
        for back in (900.0, 1300.0, 600.0):
            for dyaw in (0, 30, -30, 60, -60, 90, -90, 135, -135, 180):
                yaw = base + dyaw
                cx, cy = p[0] - back * math.cos(math.radians(yaw)), p[1] - back * math.sin(math.radians(yaw))
                gh = ground_or_grid(cx, cy)
                cz = (gh[0] if gh else p[2]) + 170.0
                tgt = unreal.Vector(p[0], p[1], p[2] + 80)
                if not free_spot(cx, cy, cz - 60, [60, 60, 60], gh[1] if gh else None, []):
                    continue  # camera would sit inside something
                hit = unreal.SystemLibrary.line_trace_single(world(), unreal.Vector(cx, cy, cz), tgt,
                                                            unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [],
                                                            unreal.DrawDebugTrace.NONE, True)
                t = hit.to_tuple() if hit else None
                if t and t[0] and t[9] and not t[9].get_actor_label().startswith("NB3_"):
                    continue  # view blocked
                best = (cx, cy, cz, yaw, back, p)
                break
            if best:
                break
        if not best:
            log(f"  no clear close-up near {p}")
            continue
        cx, cy, cz, yaw, back, p = best
        pitch = math.degrees(math.atan2(p[2] + 80 - cz, back))
        n += 1
        c = actor_sub.spawn_actor_from_class(unreal.CineCameraActor, unreal.Vector(cx, cy, cz),
                                             unreal.Rotator(roll=0, pitch=pitch, yaw=yaw))
        c.set_actor_label(f"NB3_CAM_{lv['short']}_{n:02d}")
        c.set_folder_path("NB3/Cameras")
        c.get_cine_camera_component().set_editor_property("current_focal_length", 28.0)
    level_sub.save_current_level()
    json.dump(placed, open(os.path.join(HERE, "logs", f"placed_{lv['short']}.json"), "w"), indent=0)
    log(f"placed {len(placed)} props in {path}")


def main():
    try:
        if not CFG.get("skip_import"):
            import_all()
        if not os.environ.get("NB3_IMPORT_ONLY"):
            for lv in CFG["levels"]:
                dress_level(lv)
        log("DONE")
    except Exception:
        log("ERROR " + traceback.format_exc())
    if ("--quit" in sys.argv or CFG.get("quit")) and not os.environ.get("NB3_NO_QUIT"):
        unreal.SystemLibrary.quit_editor()


main()
