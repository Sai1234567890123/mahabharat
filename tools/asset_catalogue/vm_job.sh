#!/usr/bin/env bash
# Runs ON the small cloud VM. Saves the research pages, uploads them to the
# bucket, then powers the VM off. Usage: bash vm_job.sh gs://BUCKET/PREFIX
set -u
DEST="${1:?gs:// destination}"
cd "$(dirname "$0")"
# Hard stop no matter what: VM powers off after 5 h.
sudo shutdown -h +300 "asset-catalogue page job time limit" || true
python3 fetch_pages.py --lists research --out pages --delay 4 --hosts 8 > fetch.log 2>&1
# second pass retries network errors only
python3 fetch_pages.py --lists research --out pages --delay 6 --hosts 8 >> fetch.log 2>&1
python3 - <<'PY' > summary.txt
import csv,collections
r=list(csv.DictReader(open('pages/manifest.csv',encoding='utf-8')))
c=collections.Counter((x['reason'] or 'saved') for x in r)
print('urls',len(r)); print('bytes_saved',sum(int(x['bytes'] or 0) for x in r if not x['reason']))
for k,v in c.most_common(): print(k,v)
PY
cp fetch.log summary.txt pages/
gsutil -m -q rsync -r pages "$DEST"
du -sb pages > pages/size.txt; gsutil cp pages/size.txt "$DEST/size.txt"
echo "uploaded to $DEST"; cat summary.txt
sudo shutdown -h now
