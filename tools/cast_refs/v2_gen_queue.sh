#!/bin/bash
# generates v2 art for each character as soon as its 100-ref set is ready; exits when collection finished and nothing left
cd "$(dirname "$0")"; B="C:/Users/dharm/.gemini/antigravity/brain/e5d2a741-ff14-4964-9ff7-ed3769a8187f"
while true; do
  did=0
  while read -r id name; do
    [ -f /d/mahabharat_refs/$id/v2/manifest.json ] || continue
    [ -f "$B/${id}_nb3_c1_left.png" ] && continue
    grep -qx "$id" v2_failed.txt 2>/dev/null && continue
    bash gen_v2.sh $id "$name" >> v2_gen.log 2>&1 || echo $id >> v2_failed.txt
    [ -f "$B/${id}_nb3_c1_left.png" ] || echo $id >> v2_failed.txt
    did=1
  done < <(python -c "import json;[print(c[0],c[1]) for c in json.load(open('chars90.json'))]")
  [ $did = 0 ] && grep -q V2_ALL_DONE v2_all.log && break
  [ $did = 0 ] && sleep 120
done
echo V2_GEN_ALL_DONE
