# Asset-catalogue research pages

`research/` (in `studio/refs/asset-catalogue/research/`) holds the link lists for all
18 parvas: 8,495 rows, 7,265 unique URLs. `fetch_pages.py` saves each page once,
politely (robots.txt, one request per site every 4 s or the site's Crawl-delay,
generic User-Agent, no logins). Fab, Quixel and UE Marketplace pages are listed
only and never fetched (their terms bar scraping).

Run in the cloud, not on the PC, on a small CPU VM (no GPU needed):

1. `gcloud compute instances create asset-pages-cpu --project cs-project-07zg2j2c --zone us-central1-a --machine-type e2-small --image-family debian-12 --image-project debian-cloud --boot-disk-size 20GB --scopes storage-rw --max-run-duration 6h --instance-termination-action STOP`
2. Copy `tools/asset_catalogue/` plus `studio/refs/asset-catalogue/research/` (as `research/`) to the VM with `gcloud compute scp --recurse`.
3. `gcloud compute ssh asset-pages-cpu ... --command "nohup bash ~/asset_catalogue/vm_job.sh gs://mahabharat-ue-render-07zg/asset-catalogue/pages > ~/job.out 2>&1 &"`
4. The VM powers itself off when done (and after 5 h at most). Check with
   `gcloud compute instances describe asset-pages-cpu --format="value(status)"` → `TERMINATED`.
   Result: `gs://mahabharat-ue-render-07zg/asset-catalogue/pages/` with `manifest.csv`, `summary.txt`, `size.txt`.

Cost: e2-small is about $0.017/hour (about ₹1.5), so a 3 to 5 hour run is under ₹10.
The stopped VM's 20 GB disk costs about ₹70 a month until it is deleted.
