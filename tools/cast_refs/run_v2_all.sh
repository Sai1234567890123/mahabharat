#!/bin/bash
cd "$(dirname "$0")"
for id in $(python -c "import json;print(' '.join(c[0] for c in json.load(open('chars90.json'))))"); do
  [ -f /d/mahabharat_refs/$id/v2/manifest.json ] && continue
  df=$(df -m /d | tail -1 | awk '{print $4}'); [ "$df" -lt 600 ] && { echo "LOW DISK D: $df MB"; exit 1; }
  timeout 3000 python -I concept90.py $id 2>&1 | grep -E "^(DONE|$id|gemini)" 
done
echo V2_ALL_DONE
