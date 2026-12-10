# Asset catalogue

A free, licence-checked library of 3D scans, materials, models, animation clips and sounds for all 18 parvas, so scenes can be dressed without buying or making everything. Built from late November 2026. This page explains what exists, where it lives and how to extend it.

## What it is

- **The plan:** `studio/refs/asset-catalogue/catalogue.json`, about 6,100 asset slots across the 18 parvas (5,300 free, 770 we build ourselves), with search terms per row. Research digests per parva are in `digests/P01_digest.md` to `P18_digest.md`; the link lists they were built from are in `research/`.
- **The picks:** one CSV per source in `studio/refs/asset-catalogue/`, listing every chosen asset with its id, licence and bucket path.
- **The files:** in a private Google Cloud Storage bucket, `gs://mahabharat-ue-render-07zg/asset-catalogue/`, Nearline storage class. Nothing from it is committed to git. The bucket is private because the Megascans and Fab terms bar raw redistribution.
- **The credits:** [`studio/refs/asset-catalogue/CREDITS.md`](../studio/refs/asset-catalogue/CREDITS.md) lists every CC-BY item that must be credited when it appears on screen (title, author, source, licence), and the suggested general credit line.
- **The inventory:** [`studio/refs/asset-catalogue/INVENTORY.md`](../studio/refs/asset-catalogue/INVENTORY.md) compares what is in the bucket with what is loaded in the Unreal project (snapshot of 4 Dec 2026: 9,939 files and 93.7 GB in the bucket; 7,014 assets and 15.5 GB in the project).

## Sources and licences

| Source | Licence | Pick list | Bucket folder |
|---|---|---|---|
| Quixel Megascans (via Fab) | Fab Standard licence; film use allowed; no raw redistribution | `megascans_picks.csv` (2,114 picks), `megaplants_picks.csv` | `megascans/scan/`, `megascans/surface/` |
| ambientCG | CC0 | `ambientcg_picks.csv` | `ambientcg/` |
| Poly Haven | CC0 | `polyhaven_picks.csv` | `polyhaven/hdri/`, `polyhaven/scan/` |
| Smithsonian Open Access 3D | CC0 | `smithsonian_picks.csv` | `smithsonian/` |
| Quaternius | CC0 | `quaternius_picks.csv` | `quaternius/` |
| Sketchfab (heritage scans, animals, furniture) | CC0 or CC-BY only | `sketchfab_picks.csv`, `sketchfab_credits_ccby.csv` | `sketchfab/scan/` |
| Freesound | CC0 or CC-BY only | `freesound_picks.csv`, `freesound_credits_ccby.csv` | `freesound/` |
| Adobe Mixamo | Mixamo terms | `mixamo_clips.csv` (434 listed clips) | `mixamo/` |
| Epic Game Animation Sample | Epic content licence | in the Unreal project | `gasp/` |

Fab, Quixel and UE Marketplace pages are listed in the research only; they are never scraped (their terms bar it). Anything with a non-commercial, no-derivatives or share-alike licence is excluded.

## Megascans: the batch loop

The 2,114 picks install in 43 batches of 50 on sai's PC. Fab installs need sai's own hands, so the loop is started by sai, not by an agent.

1. Run once, then wait one to two minutes for the editor to appear:
   `powershell -ExecutionPolicy Bypass -File C:\Users\dharm\MahabharatBuild\scratch\MegascansSample\install_megascans_batch.ps1`
   The script is a copy of `tools/asset_catalogue/install_megascans_batch.ps1`.
2. It opens Unreal 5.8 headless (`-nullrhi`), installs each pick at 4K through Epic's Fab plugin, cooks it, uploads the raw zip and the `.uasset` folder to the bucket, checks the upload, and deletes the local copy. It records progress in `batches_done.txt` and `sizes.csv` in its state folder, and a copy of `sizes.csv` goes to the bucket.
3. A batch takes about 1.5 to 4 hours. Keep the charger in and the PC awake. Do not restart the PC mid-batch. Re-running the command is safe: finished items are skipped, and an item that timed out is retried.
4. From batch 6 the pick order follows the story (Season 1 sets and the teaser first), not the asset category. Batches 1 to 5 were category-first.

Status on the afternoon of 5 Dec 2026: batches 1 to 7 are done (347 of 2,114 assets) and later batches are running. The live count is `megascans/sizes.csv` in the bucket.

To pull one asset into an Unreal project, copy its cooked `.uasset` folder from the bucket into the project's `Content/` (the command is in `INVENTORY.md`).

## Other sources: the cloud jobs

Open-licence copying runs on a small, cheap cloud VM that powers itself off when finished (no GPU needed).

| Script | What it does |
|---|---|
| `tools/asset_catalogue/fetch_pages.py` | Saves the research link lists politely (robots.txt, one request per host every 4 s, no logins) to the bucket. |
| `tools/asset_catalogue/fetch_assets.py` | Copies ambientCG, Poly Haven, Smithsonian and Quaternius assets that match each catalogue row's search terms. Resumes where it stopped. |
| `tools/asset_catalogue/fetch_sketchfab.py` | Sketchfab CC0/CC-BY models through the official download API. Reads its token from the `SKETCHFAB_TOKEN` environment variable. |
| `tools/asset_catalogue/fetch_freesound.py` | Freesound CC0/CC-BY previews. Reads its key from `FREESOUND_KEY`. |
| `tools/asset_catalogue/digest.py` | Turns saved pages into short per-parva digests. |
| `tools/asset_catalogue/make_credits.py` | Rebuilds `CREDITS.md` from the credit CSVs. Run it after every new pick. |
| `tools/asset_catalogue/vm_job*.sh` | The wrapper scripts that ran the above on the VM. |

Never pass keys on a command line or commit them. If a key was shared in chat, regenerate it after the job.

## What is still open

- The remaining Megascans batches (up to batch 43).
- Mixamo: the single clips still to download from `mixamo_clips.csv` (19 clips and 13 packs were in the bucket on 4 Dec). Needs more than 3 GB of free memory on the PC.
- Nine reed plants for the hermitage (Megaplants), which need the Fab step in Unreal.
- Sketchfab: heritage scans stopped at 69 of 80, furniture has 30 Sketchfab models (the furniture row is at 77 of 90 across all sources), animals have 44 (the row is complete). No usable jackal, parrot or palanquin; brass kalash and matka pots are thin.
- Refresh `CREDITS.md` and the inventory after each new batch of picks.

## Asset sheet (one page for everything)

`tools/asset_catalogue/build_sheet.py OUT [--thumbs DIR]` merges our own work (every image, video, .blend and .glb in the repo and project files, with the real image or the preview saved in the .blend), the FX library, every pick list above, the Unreal packs and the planned slots (catalogue gaps plus the main cast) into `data.json`, thumbnail atlases and `asset_sheet.csv`. `--thumbs` takes the folder written by `fetch_thumbs.py` on the PC (library previews, Megascans `sizes.csv`, `ue_inventory.csv`). The page is in `/mnt/project-files/asset-sheet/`.
