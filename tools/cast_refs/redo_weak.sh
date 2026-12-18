#!/bin/bash
# After the main collector finishes, redo characters whose image search came back thin (search was throttled),
# then (re)make their designs, plus designs that failed.
cd "$(dirname "$0")"
B="C:/Users/dharm/.gemini/antigravity/brain/e5d2a741-ff14-4964-9ff7-ed3769a8187f"
M="C:/Users/dharm/.gemini/antigravity-ide/scratch/mahabharat/studio/cast"
until grep -q V2_ALL_DONE v2_all.log; do sleep 120; done
weak=$(grep '^DONE' v2_all.log | python -c "
import sys,re
d={}
for l in sys.stdin:
    m=re.match(r'DONE (\S+) candidates=(\d+)',l); d[m[1]]=int(m[2])
print(' '.join(k for k,v in d.items() if v<150))")
echo "WEAK: $weak"
for id in $weak; do
  for t in 1 2 3; do
    rm -f D:/mahabharat_refs/$id/v2/candidates.json
    python concept90.py $id --rescore > redo_$id.log 2>&1
    n=$(grep -oP 'candidates=\K\d+' redo_$id.log | tail -1); echo "$id try$t candidates=$n"
    [ "${n:-0}" -ge 150 ] && break
    sleep 1200
  done
  for v in front back left; do [ -f $B/${id}_nb3_c1_$v.png ] && mv $B/${id}_nb3_c1_$v.png $B/${id}_nb3_c1weak_$v.png; done
done
todo="$weak $(cat v2_failed.txt 2>/dev/null)"; : > v2_failed.txt
python - "$todo" > redo_names.txt <<'P'
import json,sys
C={c[0]:c[1] for c in json.load(open('chars90.json'))}
for i in dict.fromkeys(sys.argv[1].split()): print(i, C[i])
P
while read id name; do
  [ -f $B/${id}_nb3_c1_left.png ] && continue
  bash gen_v2.sh $id "$name" >> v2_gen.log 2>&1 || echo $id >> v2_failed.txt
  [ -f $B/${id}_nb3_c1_left.png ] || { echo $id >> v2_failed.txt; }
done < redo_names.txt
echo REDO_DONE
