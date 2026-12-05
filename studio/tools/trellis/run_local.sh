#!/bin/bash
# TRELLIS.2 on a LOCAL GPU (WSL2 Ubuntu on the RTX 5090 workstation). Free: no VM, no cloud.
# Unlike run_batch.sh / run_chariot.sh / run_web.sh (written for the cloud VM), this script NEVER shuts the machine down.
#
#   bash run_local.sh [RES] [SEED] [TEXTURE] [FACES]
#     RES      1536_cascade (default) or 1024_cascade
#     SEED     1 (default)
#     TEXTURE  4096 (default)
#     FACES    1000000 (default)
#
# Inputs: every ~/trellis_in/*.png (square cut-outs made with prep_input.py). One model at a time, each saved as soon as it is
# done to ~/trellis_out/<stem>_<res>[_s<seed>].glb; existing files are never overwritten (trellis_one.py refuses).
# Log: ~/trellis_out/batch_local.log. Copy GLBs back into studio/cast/<name>/model/trellis_out/ and log them in studio/log.md ($0).
#
# Env overrides: TRELLIS_DIR (default ~/TRELLIS.2), CONDA_ENV (default trellis2), ATTN_BACKEND / SPARSE_ATTN_BACKEND (default xformers).
set -u
RES=${1:-1536_cascade}; SEED=${2:-1}; TEX=${3:-4096}; FACES=${4:-1000000}
HERE="$(cd "$(dirname "$0")" && pwd)"
source ~/miniforge3/etc/profile.d/conda.sh
conda activate "${CONDA_ENV:-trellis2}"
cd "${TRELLIS_DIR:-$HOME/TRELLIS.2}" || { echo "TRELLIS.2 not found; set TRELLIS_DIR"; exit 1; }
cp "$HERE/trellis_one.py" ./trellis_one.py
export ATTN_BACKEND=${ATTN_BACKEND:-xformers} SPARSE_ATTN_BACKEND=${SPARSE_ATTN_BACKEND:-xformers}
mkdir -p ~/trellis_out; LOG=~/trellis_out/batch_local.log
nvidia-smi --query-gpu=name,memory.total --format=csv,noheader >> "$LOG"
shopt -s nullglob
inputs=(~/trellis_in/*.png)
[ ${#inputs[@]} -eq 0 ] && { echo "no PNGs in ~/trellis_in/"; exit 1; }
for f in "${inputs[@]}"; do
  stem=$(basename "$f" .png)
  echo "START $stem $RES seed $SEED $(date +%H:%M:%S)" | tee -a "$LOG"
  python trellis_one.py "$f" "$stem" "$RES" "$SEED" "$TEX" "$FACES" >> "$LOG" 2>&1
  echo "END $stem $(date +%H:%M:%S)" | tee -a "$LOG"
done
echo "ALL_DONE $(date +%H:%M:%S)" | tee -a "$LOG"
