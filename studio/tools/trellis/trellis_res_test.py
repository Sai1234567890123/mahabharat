"""Resolution test for TRELLIS.2 on a LOCAL GPU (RTX 5090, WSL2). Free: no VM, no cloud, never shuts the machine down.

One image, one tier, one GLB, one line of results. run_res_test.sh calls this once per image and tier, each in a fresh
process so every tier starts with an empty GPU.

  python trellis_res_test.py INPUT_PNG OUT_STEM TIER [--seed 1] [--tex 4096] [--faces 1000000] [--remesh 1]

TIER
  1024      1024_cascade (what worked on the 24 GB L4 for the heads)
  1536      1536_cascade with the stock token cap (49152). This is the setting that failed on the L4 for the heads.
            NOTE: with the stock cap TRELLIS.2 silently lowers the grid (1536 -> 1408 -> 1280 ...) when an object has
            too many surface voxels; ACTUAL_RES in the log shows what really ran.
  1536full  1536_cascade with the token cap lifted, so it really runs at 1536 (more VRAM, more detail)
  2048x     EXPERIMENTAL, NOT SUPPORTED by Microsoft: the 1536 cascade pointed at a 2048 grid, token cap lifted.
            The released models were trained up to 1536; this may give no extra detail, artefacts, or run out of memory.

Post-processing: first with remesh on (as our cloud runs did). The L4 failure was HERE, not in generation: the remeshed
head had about 42 million faces and CuMesh simplify ran out of GPU memory. If that happens again, this script frees memory
and retries the same mesh with remesh off (simplify straight from the TRELLIS surface), and records which path worked.

Output: OUTDIR/<stem>_<tier>[_s<seed>].glb (never overwritten) and one JSON line in OUTDIR/results.jsonl.
GPU memory is recorded twice: torch peak (the generator itself) and nvidia-smi peak (whole card, includes CuMesh and the
Windows desktop), sampled every 0.5 s.
"""
import argparse, gc, json, os, shutil, subprocess, sys, threading, time

os.environ.setdefault("PYTORCH_CUDA_ALLOC_CONF", "expandable_segments:True")
import torch  # noqa: E402
from huggingface_hub import snapshot_download  # noqa: E402
from PIL import Image  # noqa: E402

TIERS = {  # tier: (pipeline_type, max_num_tokens, target grid for the cascade)
    "1024": ("1024_cascade", 49152, None),
    "1536": ("1536_cascade", 49152, None),
    "1536full": ("1536_cascade", 10 ** 9, None),
    "2048x": ("1536_cascade", 10 ** 9, 2048),
}

ap = argparse.ArgumentParser()
ap.add_argument("inp"); ap.add_argument("stem"); ap.add_argument("tier", choices=TIERS)
ap.add_argument("--seed", type=int, default=1)
ap.add_argument("--tex", type=int, default=4096)
ap.add_argument("--faces", type=int, default=1000000)
ap.add_argument("--remesh", type=int, default=1, help="1 = remesh first, fall back to 0 on out-of-memory; 0 = never remesh")
ap.add_argument("--outdir", default=os.path.expanduser("~/trellis_out/res_test"))
a = ap.parse_args()

os.makedirs(a.outdir, exist_ok=True)
out = os.path.join(a.outdir, f"{a.stem}_{a.tier}" + (f"_s{a.seed}" if a.seed != 1 else "") + ".glb")
if os.path.exists(out):
    sys.exit(f"exists, not overwriting: {out}")
rec = {"stem": a.stem, "tier": a.tier, "seed": a.seed, "tex": a.tex, "faces_target": a.faces, "input": a.inp,
       "gpu": torch.cuda.get_device_name(0), "started": time.strftime("%Y-%m-%d %H:%M:%S")}


class SmiPeak(threading.Thread):
    """Samples whole-card memory with nvidia-smi (catches CuMesh, which allocates outside torch)."""
    def __init__(self):
        super().__init__(daemon=True); self.peak = 0; self.stop = False
    def run(self):
        while not self.stop:
            try:
                v = subprocess.run(["nvidia-smi", "--query-gpu=memory.used", "--format=csv,noheader,nounits", "-i", "0"],
                                   capture_output=True, text=True, timeout=5).stdout.strip().splitlines()[0]
                self.peak = max(self.peak, int(v))
            except Exception:
                pass
            time.sleep(0.5)


def is_oom(e):
    return isinstance(e, torch.cuda.OutOfMemoryError) or "out of memory" in str(e).lower()


def finish(**kw):
    rec.update(kw); rec["ended"] = time.strftime("%Y-%m-%d %H:%M:%S")
    rec["gpu_peak_gb_nvidia_smi"] = round(smi.peak / 1024, 2)
    smi.stop = True
    with open(os.path.join(a.outdir, "results.jsonl"), "a") as f:
        f.write(json.dumps(rec) + "\n")
    print("RESULT", json.dumps(rec), flush=True)
    sys.exit(0 if rec.get("ok") else 1)


smi = SmiPeak(); smi.start()

# Same model folder trick as trellis_one.py: BiRefNet (background remover) from its public repo, loaded in float32.
src = snapshot_download("microsoft/TRELLIS.2-4B")
local = os.path.expanduser("~/trellis2-4b-local")
shutil.rmtree(local, ignore_errors=True); os.makedirs(local)
for name in os.listdir(src):
    if name != "pipeline.json":
        os.symlink(os.path.join(src, name), os.path.join(local, name))
cfg = json.load(open(os.path.join(src, "pipeline.json")))
cfg["args"]["rembg_model"]["args"]["model_name"] = "ZhengPeng7/BiRefNet"
json.dump(cfg, open(os.path.join(local, "pipeline.json"), "w"), indent=2)

from trellis2.pipelines import Trellis2ImageTo3DPipeline  # noqa: E402
import o_voxel  # noqa: E402

pipe = Trellis2ImageTo3DPipeline.from_pretrained(local); pipe.cuda()
ptype, max_tokens, target = TIERS[a.tier]

# Wrap the cascade step to (a) record the grid that really ran and (b) for 2048x, aim the cascade at 2048.
_orig_cascade = pipe.sample_shape_slat_cascade
def _cascade(lr_cond, cond, flow_lr, flow, lr_res, res, coords, sampler_params={}, max_num_tokens=49152):
    if target and res == 1536:
        res = target
    slat, real = _orig_cascade(lr_cond, cond, flow_lr, flow, lr_res, res, coords, sampler_params, max_num_tokens)
    rec["actual_res"] = int(real); rec["tokens"] = int(slat.feats.shape[0])
    print("ACTUAL_RES", real, "TOKENS", slat.feats.shape[0], flush=True)
    return slat, real
pipe.sample_shape_slat_cascade = _cascade

torch.cuda.reset_peak_memory_stats()
t0 = time.time()
try:
    mesh = pipe.run(Image.open(a.inp), pipeline_type=ptype, seed=a.seed, max_num_tokens=max_tokens)[0]
except Exception as e:  # noqa: BLE001
    finish(ok=False, stage="generate", oom=is_oom(e), error=str(e)[:400],
           generate_s=round(time.time() - t0, 1), torch_peak_gb=round(torch.cuda.max_memory_allocated() / 1e9, 2))
rec["generate_s"] = round(time.time() - t0, 1)
rec["torch_peak_gb"] = round(torch.cuda.max_memory_allocated() / 1e9, 2)
print("GENERATE_SECONDS", rec["generate_s"], "TORCH_PEAK_GB", rec["torch_peak_gb"], flush=True)

del pipe; gc.collect(); torch.cuda.empty_cache()
t1 = time.time()
try:
    mesh.simplify(16777216)  # same pre-step as trellis_one.py
except Exception as e:  # noqa: BLE001
    finish(ok=False, stage="presimplify", oom=is_oom(e), error=str(e)[:400])
gc.collect(); torch.cuda.empty_cache()


def export(remesh):
    glb = o_voxel.postprocess.to_glb(vertices=mesh.vertices, faces=mesh.faces, attr_volume=mesh.attrs, coords=mesh.coords,
                                     attr_layout=mesh.layout, voxel_size=mesh.voxel_size,
                                     aabb=[[-0.5, -0.5, -0.5], [0.5, 0.5, 0.5]], decimation_target=a.faces,
                                     texture_size=a.tex, remesh=remesh, remesh_band=1, remesh_project=0, verbose=True)
    glb.export(out, extension_webp=True)


modes = [True, False] if a.remesh else [False]
for i, remesh in enumerate(modes):
    try:
        export(remesh)
        rec["remesh"] = remesh
        break
    except Exception as e:  # noqa: BLE001
        rec[f"post_error_remesh_{int(remesh)}"] = str(e)[:400]
        if not is_oom(e) or i == len(modes) - 1:
            finish(ok=False, stage="postprocess", oom=is_oom(e), post_s=round(time.time() - t1, 1))
        print("POSTPROCESS OUT OF MEMORY with remesh on; retrying with remesh off", flush=True)
        gc.collect(); torch.cuda.empty_cache()

rec["post_s"] = round(time.time() - t1, 1)
finish(ok=True, glb=out, glb_mb=round(os.path.getsize(out) / 1e6, 1))
