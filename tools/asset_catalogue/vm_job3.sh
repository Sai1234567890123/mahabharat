#!/usr/bin/env bash
# Second stage on the VM: copy the open-licence assets, one process per source in parallel,
# then write the pages summary, upload, and power off. Usage: bash vm_job3.sh gs://BUCKET/asset-catalogue
set -u
B="${1:?gs://bucket/asset-catalogue}"
cd "$(dirname "$0")"
export PATH="$HOME/.local/bin:$PATH"
for s in ACG PH SI QK; do
  python3 fetch_assets.py --catalogue catalogue.json --bucket "$B" --out picks --sources $s --work /tmp/assets_$s > assets_$s.log 2>&1 &
done
wait
gsutil -q cp picks/*.csv assets_*.log "$B/picks/"
python3 - <<'PY' > summary.txt
import csv,collections
last={}
for x in csv.DictReader(open('pages/manifest.csv',encoding='utf-8')): last[x['url']]=x
r=list(last.values()); c=collections.Counter((x['reason'] or 'saved') for x in r)
print('urls',len(r)); print('bytes_saved',sum(int(x['bytes'] or 0) for x in r if not x['reason']))
for k,v in c.most_common(): print(k,v)
PY
cp fetch_retry.log summary.txt pages/
gsutil -m -q rsync -r pages "$B/pages"
echo DONE > done.txt; gsutil -q cp done.txt "$B/picks/done.txt"
sudo shutdown -h now
