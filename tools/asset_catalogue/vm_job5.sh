#!/usr/bin/env bash
# Takes over from vm_job3/4: waits for the asset copiers and the Freesound job, uploads the picks
# lists, logs and pages summary, deletes the Freesound key file, then powers the VM off.
set -u
B="${1:?gs://bucket/asset-catalogue}"
cd "$(dirname "$0")"
export PATH="$HOME/.local/bin:$PATH"
while pgrep -f "python3 fetch_assets" > /dev/null; do sleep 30; done
gsutil -q cp picks/ambientcg_picks.csv picks/polyhaven_picks.csv picks/smithsonian_picks.csv picks/quaternius_picks.csv assets_*.log "$B/picks/"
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
while pgrep -f "python3 fetch_(freesound|sketchfab)" > /dev/null; do sleep 30; done
rm -f .fskey .sfkey
gsutil -q cp picks/freesound_*.csv picks/sketchfab_*.csv freesound.log sketchfab.log "$B/picks/" 2>/dev/null
echo DONE > done.txt; gsutil -q cp done.txt "$B/picks/done.txt"
sudo shutdown -h now
