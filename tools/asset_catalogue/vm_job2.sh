#!/usr/bin/env bash
# Runs ON the small cloud VM: (1) retries the research pages that got no answer,
# (2) copies the open-licence catalogue assets (fetch_assets.py), then powers off.
# Usage: bash vm_job2.sh gs://BUCKET/asset-catalogue
set -u
B="${1:?gs://bucket/asset-catalogue}"
cd "$(dirname "$0")"
sudo shutdown -h +290 "asset-catalogue job time limit" || true
(pip3 install --quiet --user gdown 2>/dev/null || pip3 install --quiet --user --break-system-packages gdown || (sudo apt-get -qq update && sudo apt-get -qq install -y python3-pip && pip3 install --quiet --user --break-system-packages gdown)) > pip.log 2>&1
export PATH="$HOME/.local/bin:$PATH"
mkdir -p pages picks
gsutil -q cp "$B/pages/manifest.csv" pages/manifest.csv
gsutil -q cp "$B/picks/*.csv" picks/ 2>/dev/null || true
( python3 fetch_pages.py --lists research --out pages --delay 5 --hosts 8 > fetch_retry.log 2>&1 ) &
PAGES=$!
python3 fetch_assets.py --catalogue catalogue.json --bucket "$B" --out picks > assets.log 2>&1
gsutil -q cp picks/*.csv assets.log "$B/picks/"
wait $PAGES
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
