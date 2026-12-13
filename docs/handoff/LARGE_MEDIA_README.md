# Large media backup (13 Dec 2026)

The Claude project's shared folder (`/mnt/project-files`, about 1.2 GB, 1,959 files) holds renders, videos, meshes,
contact sheets and reference frames that do not belong in git. Small text files and a few small sheets from it are
copied into [`archive/project-files-2026-12-13/`](../../archive/project-files-2026-12-13/).

## Where the big files are

- **Full copy as 11 zips** in the Claude project's Library, folder `backup-2026-12-13/` (only the old Pro account
  can open it). Together the zips hold every file of the shared folder (only 2 `.pyc` cache files left out).
  sai downloads them to the PC, into `C:\Users\dharm\MahabharatBuild\project-files-backup-2026-12-13\`, so they
  stay reachable from any account.
- **Manifest:** [`LARGE_MEDIA_MANIFEST.csv`](LARGE_MEDIA_MANIFEST.csv) lists every non-text or >2 MB file with
  bytes, sha256 and the zip that holds it (1,197 rows, about 1.22 GB).
- A draft GitHub release was tried first, but cloud Claude sessions may not create releases. sai can still
  make one by hand on github.com (Releases > Draft a new release, keep it a draft) and attach the zips.

| Zip | Size |
|---|---|
| pf_root.zip (top-level files) | 366 MB |
| pf_arjuna-karna.zip | 380 MB |
| pf_kurukshetra.zip | 142 MB |
| pf_preproduction.zip | 141 MB |
| pf_concept-rebuild.zip | 55 MB |
| pf_uploads.zip (raw uploads) | 51 MB |
| pf_keyframes_nb3.zip | 30 MB |
| pf_mahabharat-research.zip | 22 MB |
| pf_asset-sheet.zip | 12 MB |
| pf_small-folders.zip (battle-arjuna-karna, asset-catalogue, world-concepts-nb3, rea-qa, research, trailer-analysis, trellis-5090, local-agents) | 9 MB |
| pf_style-reference.zip | 6 MB |

## Rules

- Never commit these zips or their media to git, and never make them public: some hold reference frames from
  films and other people's reels (style research only).
- Most renders and meshes from the PC also live on the PC itself (`claude projects\...`, `MahabharatBuild\...`)
  and in the GCS bucket named in `docs/PROJECT_MAP.md`.
