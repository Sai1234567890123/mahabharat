# Archive

Finished or abandoned experiments, kept for history. Nothing in the live pipeline depends on these folders, and nothing here is maintained: use the current folders instead. Files were moved with `git mv`, so history is intact (`git log --follow <path>`).

| Folder | What it was | Why archived |
|---|---|---|
| `ai-trailer-2026-10/` | The October 2026 AI-video trailer experiment: 170 Veo prompts (`PROMPTS.md`), 170 manga keyframes (`manga_sketches/`), a web studio (`index.html`, `motion_preview.html`) that compared them with reference frames (`shots/`), progress data, 5 `quality_refs/`, and the finished 66 MB pilot animatic. | The AI-video route was dropped on 16 Nov 2026 after four Veo tests; the series is now hand-animated 3D in `studio/`. The pilot's own documents and art are still in `preproduction/`. |
| `studio-cut-b/` | A second, parallel cut of the Arjuna vs Karna short (24 shots), made in November 2026 while `studio/` lived on its own branch. | Replaced by `studio/episodes/ep01_arjuna_vs_karna/`. Self-contained; its tools still run from here (`python3 archive/studio-cut-b/tools/build_docs.py ep01`). |

## Using the archived pages

Open `ai-trailer-2026-10/index.html` or `motion_preview.html` in a browser from a local web server started at the repo root (for example `python3 -m http.server`, then visit `/archive/ai-trailer-2026-10/index.html`). The pages link back into `mahabharat-research/` and `preproduction/` with relative paths, so open them from inside the repo.

## Rules for the frames in `shots/`

`ai-trailer-2026-10/shots/` holds frames from existing film and TV material that the old web studio used for side-by-side timing study. They are never input to any model and never a style reference. See [`../docs/cleanup-notes.md`](../docs/cleanup-notes.md) item 1: they are kept for now, and making the repo private is planned for later.
