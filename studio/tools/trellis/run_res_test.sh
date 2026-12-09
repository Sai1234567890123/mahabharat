#!/bin/bash
# TRELLIS.2 resolution test on the LOCAL RTX 5090 (WSL2). Free: no VM, no cloud. NEVER shuts the machine down.
#
#   bash studio/tools/trellis/run_res_test.sh            # all 4 test images, tiers 1024 1536 1536full 2048x
#   TIERS="1024 1536" bash studio/tools/trellis/run_res_test.sh     # only some tiers
#   IMAGES="karna_web_head" bash studio/tools/trellis/run_res_test.sh   # only some images
#
# Run from the repo root inside WSL2 (e.g. /mnt/c/dev/mahabharat or a clone in ~). Inputs come straight from the repo:
#   karna_web_head   studio/cast/karna/model/trellis_in/karna_web_head.png     1536 ran out of GPU memory on the L4 (22 Nov)
#   krishna_web_head studio/cast/krishna/model/trellis_in/krishna_web_head.png 1536 ran out of GPU memory on the L4 (22 Nov)
#   karna_chariot    studio/cast/karna/model/trellis_in/karna_chariot.png      never ran (spot preempted, then no L4 capacity)
#   arjuna_chariot   studio/cast/arjuna/model/trellis_in/arjuna_chariot.png    never ran (cut-out made 9 Dec from chariot_v1)
#
# Order: every image at 1024 first (quick, known to work), then 1536, then 1536full, then 2048x, so useful GLBs exist early.
# Each job is a fresh python process with a time limit (JOB_MIN, default 40). A failed or timed-out job is logged and the
# run moves on. Results: ~/trellis_out/res_test/results.jsonl, summary.md, run.log, and the GLBs.
# Env overrides: TRELLIS_DIR (~/TRELLIS.2), CONDA_ENV (trellis2), ATTN_BACKEND/SPARSE_ATTN_BACKEND (xformers), SEED (1),
#                TEX (4096), FACES (1000000), JOB_MIN (40), OUTDIR (~/trellis_out/res_test).
set -u
REPO="$(cd "$(dirname "$0")/../../.." && pwd)"
TIERS=${TIERS:-"1024 1536 1536full 2048x"}
IMAGES=${IMAGES:-"karna_web_head krishna_web_head karna_chariot arjuna_chariot"}
SEED=${SEED:-1}; TEX=${TEX:-4096}; FACES=${FACES:-1000000}; JOB_MIN=${JOB_MIN:-40}
OUTDIR=${OUTDIR:-$HOME/trellis_out/res_test}
declare -A SRC=(
  [karna_web_head]=studio/cast/karna/model/trellis_in/karna_web_head.png
  [krishna_web_head]=studio/cast/krishna/model/trellis_in/krishna_web_head.png
  [karna_chariot]=studio/cast/karna/model/trellis_in/karna_chariot.png
  [arjuna_chariot]=studio/cast/arjuna/model/trellis_in/arjuna_chariot.png
)

source ~/miniforge3/etc/profile.d/conda.sh
conda activate "${CONDA_ENV:-trellis2}"
cd "${TRELLIS_DIR:-$HOME/TRELLIS.2}" || { echo "TRELLIS.2 not found; set TRELLIS_DIR"; exit 1; }
cp "$REPO/studio/tools/trellis/trellis_res_test.py" ./trellis_res_test.py
export ATTN_BACKEND=${ATTN_BACKEND:-xformers} SPARSE_ATTN_BACKEND=${SPARSE_ATTN_BACKEND:-xformers}
mkdir -p "$OUTDIR"; LOG="$OUTDIR/run.log"

{ echo "=== res test $(date '+%F %T')"; nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv,noheader
  python -c "import torch;print('torch',torch.__version__,'cuda',torch.version.cuda,'arch',torch.cuda.get_arch_list())"; } | tee -a "$LOG"

for tier in $TIERS; do
  for img in $IMAGES; do
    f="$REPO/${SRC[$img]}"
    [ -f "$f" ] || { echo "missing $f" | tee -a "$LOG"; continue; }
    echo "START $img $tier $(date +%T)" | tee -a "$LOG"
    timeout --signal=INT --kill-after=60 "${JOB_MIN}m" \
      python trellis_res_test.py "$f" "$img" "$tier" --seed "$SEED" --tex "$TEX" --faces "$FACES" --outdir "$OUTDIR" >> "$LOG" 2>&1
    rc=$?
    [ $rc -eq 124 ] && echo "{\"stem\":\"$img\",\"tier\":\"$tier\",\"ok\":false,\"stage\":\"timeout ${JOB_MIN} min\"}" >> "$OUTDIR/results.jsonl"
    echo "END $img $tier rc=$rc $(date +%T)" | tee -a "$LOG"
  done
done

python - "$OUTDIR" <<'EOF' | tee "$OUTDIR/summary.md"
import json, sys, os
rows = [json.loads(l) for l in open(os.path.join(sys.argv[1], "results.jsonl")) if l.strip()]
print("| image | tier | ok | real grid | tokens | generate s | torch peak GB | card peak GB | remesh | post s | GLB MB | failed at |")
print("|---|---|---|---|---|---|---|---|---|---|---|---|")
for r in rows:
    g = lambda k: r.get(k, "")
    print(f"| {g('stem')} | {g('tier')} | {'yes' if r.get('ok') else 'NO'} | {g('actual_res')} | {g('tokens')} | {g('generate_s')} | "
          f"{g('torch_peak_gb')} | {g('gpu_peak_gb_nvidia_smi')} | {g('remesh')} | {g('post_s')} | {g('glb_mb')} | "
          f"{'' if r.get('ok') else g('stage')} |")
EOF
echo "ALL_DONE $(date +%T)  ->  $OUTDIR/summary.md" | tee -a "$LOG"
