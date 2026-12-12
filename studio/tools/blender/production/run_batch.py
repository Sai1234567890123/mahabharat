"""Batch runner for the production pipeline: runs the stage scripts in order for each asset, skips what is done.

  python3 -I run_batch.py --list assets.json [--stages retopo,texture,rig,face,anim,qa|prop,qa] [--jobs 1]
  python3 -I run_batch.py --scan DIR [--stages ...] [--jobs 1]      a folder of new TRELLIS GLBs (classified here)
  python3 -I run_batch.py --template                                 print an example assets.json for our assets
  common options: [--only name,name] [--force] [--dry-run] [--timeout 7200] [--out-root DIR] [--no-nice]

Stages and the scripts they call (all in this folder, each run as `nice -n 10 python3 -I <script> ...`):
  retopo   retopo.py  IN.glb NAME --kind character|head [--height H]            -> <name>_retopo.blend
  texture  texture.py <name>_retopo.blend NAME                                   -> <name>_textured.blend
  rig      body_rig.py <name>_textured.blend NAME [--height H]                   -> <name>_rigged.blend
  face     face_rig.py <name>_rigged.blend NAME                                  -> <name>_face.blend
  anim     anim_library.py <name>_face.blend (or _rigged) NAME                   -> <name>_anim.blend
  prop     props.py   IN NAME --type T [--size M]                                -> <name>_prop.blend
  qa       qa.py      <newest stage output> NAME                                 -> qa/<name>_qa.json
Characters run retopo, texture, rig, face, anim, qa; heads retopo, texture, qa; props prop, qa. --stages keeps only
the stages named. A stage is skipped when its output exists (the newest _vN counts), unless --force. A failed stage
stops that asset's chain; the batch goes on with the next asset. An asset may start later in the chain with
"start" (e.g. "anim" for an existing hero rig, its "input" then being that .blend).

assets.json: {"assets": [ {name, kind: character|head|prop, input, height?, type?, size?, start?, args?}, ... ]}
  kind decides the chain; type is the props.py type (bow|mace|chariot|weapon|static); args maps a stage to a list
  of extra arguments, e.g. {"retopo": ["--symmetry"]}. Relative paths are taken from the repo root.

--scan DIR: every *.glb in DIR is classified without opening Blender, from the GLB's own bounding box (glTF Y up)
  and its file name: a prop word (bow, gada, mace, sword, spear, chariot, ratha, shield, flag, horse ...) makes a
  prop of the matching type; a "head" word makes a head; a character word (hero names, warrior, soldier, king ...)
  or, failing a word, an upright shape (height 1.8-5x the larger footprint side, footprint not flat) makes a
  character; anything else is a prop (static). The list it made is written to the log folder as assets.json, so
  it can be corrected by hand and run again with --list.

Logs: /mnt/project-files/production_assets/batch_log/<stamp>/ (or OUT_ROOT/batch_log): batch.log, one
  <name>_<stage>.log per stage run, summary.json (per asset and stage: ran / skipped / failed / missing, seconds).
"""
import argparse, concurrent.futures as cf, json, os, pathlib, re, shlex, struct, subprocess, sys, threading, time

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[3]
OUT_ROOT = pathlib.Path(os.environ.get("PROD_OUT", "/mnt/project-files/production_assets"))

CHAINS = dict(character=["retopo", "texture", "rig", "face", "anim", "qa"],
              head=["retopo", "texture", "qa"],
              prop=["prop", "qa"])
SCRIPT = dict(retopo="retopo.py", texture="texture.py", rig="body_rig.py", face="face_rig.py",
              anim="anim_library.py", prop="props.py", qa="qa.py")
OUTPUT = dict(retopo="{n}_retopo.blend", texture="{n}_textured.blend", rig="{n}_rigged.blend", face="{n}_face.blend",
              anim="{n}_anim.blend", prop="{n}_prop.blend", qa="qa/{n}_qa.json")
# the stage whose output a stage reads, newest first (anim reads the face rig, or the body rig without one)
READS = dict(texture=["retopo"], rig=["texture"], face=["rig"], anim=["face", "rig"],
             qa=["anim", "face", "rig", "texture", "retopo", "prop"])

PROP_WORDS = {
    "bow": ["bow", "dhanus", "gandiva", "vijaya", "pinaka", "sharanga"],
    "mace": ["gada", "mace", "club", "hammer", "kaumodaki"],
    "chariot": ["chariot", "ratha", "cart", "wagon", "carriage"],
    "weapon": ["sword", "khadga", "spear", "lance", "javelin", "axe", "parashu", "dagger", "knife", "trident", "trishul",
               "arrow", "quiver", "chakra", "discus", "shield", "weapon", "shakti"],
    "static": ["flag", "banner", "dhwaja", "horse", "elephant", "tent", "pot", "vase", "throne", "seat", "pillar",
               "column", "tree", "rock", "stone", "wheel", "conch", "shankha", "helmet", "crown", "armour", "armor",
               "drum", "lamp", "altar", "box", "chest", "table", "prop", "palace", "gate", "wall", "camp"],
}
CHAR_WORDS = ["karna", "arjuna", "krishna", "bhima", "yudhishthira", "nakula", "sahadeva", "draupadi", "kunti",
              "duryodhana", "dushasana", "shakuni", "drona", "bhishma", "kripa", "ashwatthama", "shalya", "abhimanyu",
              "ghatotkacha", "dhritarashtra", "gandhari", "vidura", "sanjaya", "shikhandi", "drupada", "virata",
              "jayadratha", "satyaki", "eklavya", "ekalavya", "parashurama", "indra", "surya", "hero", "warrior",
              "soldier", "archer", "charioteer", "king", "queen", "prince", "princess", "sage", "rishi", "priest",
              "man", "woman", "boy", "girl", "guard", "character", "person", "figure", "body", "villager", "full"]
HEAD_WORDS = ["head", "bust", "face"]

TEMPLATE = {
    "assets": [
        {"name": "karna", "kind": "character", "input": "studio/cast/karna/model/trellis_out/karna_front_v3_1536_s2.glb",
         "height": 1.9},
        {"name": "arjuna", "kind": "character", "input": "studio/cast/arjuna/model/trellis_out/arjuna_web_front_1536.glb",
         "height": 1.85},
        {"name": "krishna", "kind": "character",
         "input": "studio/cast/krishna/model/trellis_out/krishna_web_front_1536.glb", "height": 1.8},
        {"name": "karna_head", "kind": "head", "input": "studio/cast/karna/model/trellis_out/karna_web_head_1024.glb"},
        {"name": "karna_hero_v4", "kind": "character", "start": "anim",
         "input": "studio/cast/karna/model/rig/karna_hero_v4.blend"},
        {"name": "arjuna_hero_v4", "kind": "character", "start": "anim",
         "input": "studio/cast/arjuna/model/rig/arjuna_hero_v4.blend"},
        {"name": "karna_bow", "kind": "prop", "type": "bow", "size": 1.9,
         "input": "studio/cast/karna/model/trellis_out/karna_bow_1536.glb"},
        {"name": "krk_gandiva", "kind": "prop", "type": "bow",
         "input": "world/kurukshetra/game_props/KRK_Gandiva/SM_KRK_Gandiva.blend"},
        {"name": "krk_bhimagada", "kind": "prop", "type": "mace",
         "input": "world/kurukshetra/game_props/KRK_BhimaGada/SM_KRK_BhimaGada.blend"},
        {"name": "krk_arjunaratha", "kind": "prop", "type": "chariot",
         "input": "world/kurukshetra/game_props/KRK_ArjunaRatha/SM_KRK_ArjunaRatha.blend"},
    ]
}

LOCK = threading.Lock()


class Log:
    def __init__(self, d):
        self.d = d
        self.f = open(d / "batch.log", "a")

    def __call__(self, *a):
        line = time.strftime("%H:%M:%S ") + " ".join(str(x) for x in a)
        with LOCK:
            print(line, flush=True)
            self.f.write(line + "\n"); self.f.flush()


# ---- scan --------------------------------------------------------------------------------------------------------
def glb_bbox(path):
    """(width x, height y, depth z) of a GLB from its POSITION accessors' min/max (glTF is Y up), no Blender needed.
    Node transforms are applied for translation and scale; rotations are ignored (TRELLIS GLBs have none)."""
    with open(path, "rb") as f:
        magic, ver, length = struct.unpack("<4sII", f.read(12))
        if magic != b"glTF":
            raise ValueError("not a GLB")
        clen, ctype = struct.unpack("<II", f.read(8))
        js = json.loads(f.read(clen))
    acc = js.get("accessors", [])
    lo, hi = [1e30] * 3, [-1e30] * 3
    meshes = js.get("meshes", [])
    nodes = js.get("nodes", []) or [{"mesh": i} for i in range(len(meshes))]
    for nd in nodes:
        if "mesh" not in nd:
            continue
        s = nd.get("scale", [1, 1, 1]); t = nd.get("translation", [0, 0, 0])
        for prim in meshes[nd["mesh"]].get("primitives", []):
            a = acc[prim["attributes"]["POSITION"]]
            if "min" in a and "max" in a:
                for i in range(3):
                    v0, v1 = a["min"][i] * s[i] + t[i], a["max"][i] * s[i] + t[i]
                    lo[i] = min(lo[i], v0, v1); hi[i] = max(hi[i], v0, v1)
    if lo[0] > hi[0]:
        return None
    return [hi[i] - lo[i] for i in range(3)]


def words(stem):
    return [w for w in re.split(r"[^a-z]+", stem.lower()) if w]


def classify(path):
    stem = path.stem
    ws = words(stem)
    def has(lst):
        return any(w in ws or any(w2.startswith(w) for w2 in ws if len(w) > 3) for w in lst)
    for t, lst in PROP_WORDS.items():
        if has(lst):
            return dict(kind="prop", type=t, why=f"name word for {t}")
    if has(HEAD_WORDS):
        return dict(kind="head", why="name word for a head")
    try:
        ext = glb_bbox(path)
    except Exception as e:                                           # unreadable: a prop, said why
        return dict(kind="prop", type="static", why=f"bbox unreadable ({e}): prop by default")
    if not ext:
        return dict(kind="prop", type="static", why="no bbox: prop by default")
    w, h, d = ext
    foot = max(w, d, 1e-9)
    aspect = h / foot
    flat = min(w, d) / foot
    shape = f"height/footprint {aspect:.2f}, footprint ratio {flat:.2f}"
    if has(CHAR_WORDS) and aspect > 1.1:
        return dict(kind="character", why=f"name word for a character, {shape}", aspect=round(aspect, 2))
    if 1.8 <= aspect <= 5.0 and flat >= 0.25:
        return dict(kind="character", why=f"upright figure: {shape}", aspect=round(aspect, 2))
    return dict(kind="prop", type="static", why=f"prop by default: {shape}", aspect=round(aspect, 2))


def scan(d):
    out = []
    for p in sorted(pathlib.Path(d).glob("*.glb")):
        c = classify(p)
        name = re.sub(r"[^a-z0-9]+", "_", p.stem.lower()).strip("_")
        a = dict(name=name, kind=c["kind"], input=str(p.resolve()), why=c["why"])
        if c["kind"] == "prop":
            a["type"] = c.get("type", "static")
        out.append(a)
    return out


# ---- running ------------------------------------------------------------------------------------------------------
def newest(path):
    """the newest of path, path_v2, path_v3 ... (common.no_overwrite names), or None"""
    p = pathlib.Path(path)
    best, bv = (p, 1) if p.exists() else (None, 0)
    for q in p.parent.glob(f"{p.stem}_v*{p.suffix}"):
        m = re.fullmatch(re.escape(p.stem) + r"_v(\d+)", q.stem)
        if m and int(m.group(1)) > bv:
            best, bv = q, int(m.group(1))
    return best


def resolve(p):
    p = pathlib.Path(p)
    return p if p.is_absolute() else (REPO / p)


def command(stage, a, inp, out_dir):
    name = a["name"]
    cmd = [sys.executable, "-I", str(HERE / SCRIPT[stage]), str(inp), name]
    if stage == "retopo":
        cmd += ["--kind", "head" if a["kind"] == "head" else "character"]
        if a.get("height"):
            cmd += ["--height", str(a["height"])]
    elif stage == "rig" and a.get("height"):
        cmd += ["--height", str(a["height"])]
    elif stage == "prop":
        cmd += ["--type", a.get("type", "static")]
        if a.get("size"):
            cmd += ["--size", str(a["size"])]
    if out_dir:
        cmd += ["--out", str(out_dir)]
    cmd += [str(x) for x in a.get("args", {}).get(stage, [])]
    return cmd


def run_asset(a, stages, opt, log, logdir):
    name = a["name"]
    root = pathlib.Path(opt.out_root) if opt.out_root else OUT_ROOT
    out = root / name
    chain = CHAINS.get(a.get("kind", "prop"), CHAINS["prop"])
    if a.get("start") in chain:
        chain = chain[chain.index(a["start"]):]
    head = chain[0]                                                   # the stage that reads the asset's own input
    chain = [s for s in chain if s in stages]
    res = dict(name=name, kind=a.get("kind"), stages={})
    for st in chain:
        t = time.time()
        target = out / OUTPUT[st].format(n=name)
        done = newest(target)
        if done and not opt.force:
            res["stages"][st] = dict(status="skipped", output=str(done))
            log(f"{name:24s} {st:8s} skip (have {done.name})")
            continue
        if not (HERE / SCRIPT[st]).exists():
            res["stages"][st] = dict(status="missing", script=SCRIPT[st])
            log(f"{name:24s} {st:8s} MISSING script {SCRIPT[st]}: chain stopped")
            break
        if st == head or st == "prop":
            inp = resolve(a["input"])
        else:
            inp = None
            for prev in READS.get(st, []):
                if prev not in CHAINS.get(a.get("kind", "prop"), []):
                    continue
                inp = newest(out / OUTPUT[prev].format(n=name))
                if inp:
                    break
            if inp is None and st == "qa":
                inp = resolve(a["input"]) if a.get("start") == "qa" else None
            if inp is None:
                prevs = [p for p in READS.get(st, []) if p in chain]
                inp = out / OUTPUT[prevs[0]].format(n=name) if (opt.dry_run and prevs) else None
        if inp is None:
            res["stages"][st] = dict(status="failed", error="no input from an earlier stage")
            log(f"{name:24s} {st:8s} FAILED: no input from an earlier stage")
            break
        cmd = command(st, a, inp, out if opt.out_root else None)
        if not opt.no_nice:
            cmd = ["nice", "-n", "10"] + cmd
        line = " ".join(shlex.quote(c) for c in cmd)
        if opt.dry_run:
            res["stages"][st] = dict(status="dry-run", cmd=line)
            log(f"{name:24s} {st:8s} would run: {line}")
            continue
        lf = logdir / f"{name}_{st}.log"
        log(f"{name:24s} {st:8s} run -> {lf.name}")
        env = dict(os.environ)
        if opt.out_root:
            env["PROD_OUT"] = str(root)
        try:
            with open(lf, "w") as fh:
                fh.write(line + "\n\n"); fh.flush()
                rc = subprocess.run(cmd, stdout=fh, stderr=subprocess.STDOUT, timeout=opt.timeout, env=env,
                                    cwd=str(HERE)).returncode
        except subprocess.TimeoutExpired:
            rc = "timeout"
        sec = round(time.time() - t, 1)
        if rc == 0:
            res["stages"][st] = dict(status="ran", seconds=sec, output=str(newest(target) or target), log=str(lf))
            log(f"{name:24s} {st:8s} ok in {sec}s")
        else:
            res["stages"][st] = dict(status="failed", rc=rc, seconds=sec, log=str(lf))
            log(f"{name:24s} {st:8s} FAILED rc={rc} after {sec}s (see {lf.name})")
            if st != "qa":
                break
    return res


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--list"); g.add_argument("--scan"); g.add_argument("--template", action="store_true")
    ap.add_argument("--stages", default="retopo,texture,rig,face,anim,prop,qa")
    ap.add_argument("--jobs", type=int, default=1)
    ap.add_argument("--only", help="comma separated asset names")
    ap.add_argument("--force", action="store_true"); ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--timeout", type=int, default=7200, help="seconds per stage")
    ap.add_argument("--out-root", help="output root instead of /mnt/project-files/production_assets")
    ap.add_argument("--no-nice", action="store_true")
    opt = ap.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:])
    if opt.template:
        print(json.dumps(TEMPLATE, indent=2))
        return 0
    stages = [s.strip() for s in opt.stages.replace("|", ",").split(",") if s.strip()]
    bad = [s for s in stages if s not in SCRIPT]
    if bad:
        raise SystemExit(f"unknown stages {bad}; known: {list(SCRIPT)}")
    root = pathlib.Path(opt.out_root) if opt.out_root else OUT_ROOT
    stamp = time.strftime("%Y%m%d_%H%M%S") + ("_dry" if opt.dry_run else "")
    logdir = root / "batch_log" / stamp
    logdir.mkdir(parents=True, exist_ok=True)
    log = Log(logdir)
    if opt.scan:
        assets = scan(opt.scan)
        (logdir / "assets.json").write_text(json.dumps(dict(assets=assets), indent=2))
        kinds = {}
        for a in assets:
            kinds[a["kind"]] = kinds.get(a["kind"], 0) + 1
            log(f"scan {a['name']:30s} {a['kind']:9s} {a.get('type', ''):8s} {a['why']}")
        log(f"scan {opt.scan}: {len(assets)} GLBs {kinds}; list written to {logdir / 'assets.json'}")
    else:
        assets = json.loads(pathlib.Path(opt.list).read_text())
        assets = assets["assets"] if isinstance(assets, dict) else assets
    if opt.only:
        keep = set(opt.only.split(","))
        assets = [a for a in assets if a["name"] in keep]
    log(f"batch: {len(assets)} assets, stages {stages}, jobs {opt.jobs}, out {root}, dry-run {opt.dry_run}")
    t0 = time.time()
    results = []
    if opt.jobs <= 1:
        for a in assets:
            results.append(run_asset(a, stages, opt, log, logdir))
    else:
        with cf.ThreadPoolExecutor(opt.jobs) as ex:
            futs = [ex.submit(run_asset, a, stages, opt, log, logdir) for a in assets]
            results = [f.result() for f in futs]
    summary = dict(stamp=stamp, seconds=round(time.time() - t0, 1), stages=stages, assets=results,
                   counts={k: sum(1 for r in results for s in r["stages"].values() if s["status"] == k)
                           for k in ("ran", "skipped", "failed", "missing", "dry-run")})
    (logdir / "summary.json").write_text(json.dumps(summary, indent=2))
    log(f"done in {summary['seconds']}s: {summary['counts']} -> {logdir / 'summary.json'}")
    return 1 if summary["counts"]["failed"] else 0


if __name__ == "__main__":
    sys.exit(main())
