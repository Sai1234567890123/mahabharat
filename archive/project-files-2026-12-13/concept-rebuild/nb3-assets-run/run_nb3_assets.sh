#!/bin/bash
# Runs ON krk-trellis-l4. One GLB per ~/trellis_in/A###.png (NB3 asset images only), skipping any already done.
# VM-side deadline: the VM powers itself off after MAX_MIN minutes even if this script or the PC session dies,
# and powers off as soon as the batch ends. Log: ~/trellis_out/nb3_batch.log
MAX_MIN=${MAX_MIN:-600}
sudo shutdown -h +$MAX_MIN "nb3 batch deadline"
source ~/miniforge3/etc/profile.d/conda.sh
conda activate trellis2
cd ~/TRELLIS.2 && cp ~/trellis_one.py ./trellis_one.py
export ATTN_BACKEND=xformers SPARSE_ATTN_BACKEND=xformers
mkdir -p ~/trellis_out; LOG=~/trellis_out/nb3_batch.log
for f in ~/trellis_in/A*.png; do
  stem=$(basename "$f" .png)
  if ls ~/trellis_out/${stem}_*.glb >/dev/null 2>&1; then echo "SKIP $stem" >> $LOG; continue; fi
  echo "START $stem 1024 $(date -u +%H:%M:%S)" >> $LOG
  python trellis_one.py "$f" "$stem" 1024_cascade 1 2048 300000 >> $LOG 2>&1
  echo "END $stem $(ls ~/trellis_out/${stem}_*.glb 2>/dev/null | wc -l) $(date -u +%H:%M:%S)" >> $LOG
done
echo "ALL_DONE $(date -u +%H:%M:%S)" >> $LOG
sudo shutdown -h +1 "nb3 batch done"
