# Conventions

The rules and habits that keep the repo consistent. The creative laws (look, tone, never-list) live in [`studio/bible.md`](../studio/bible.md); this page covers how files, branches and assets are handled.

## House rules

1. **Money.** Nothing paid happens without sai's own go that names the command, the folder and the cost. One paid step at a time. Report the real cost afterwards. Any rented GPU gets a deadline set on the machine itself (for example `sudo shutdown -h +N`), never only a timer on a PC that may sleep.
2. **Inputs to AI models.** Only sai's own paintings (`studio/refs/concept/`) and our own sheets, renders and models. Never film or TV frames, other artists' work, or the reference frames in `archive/ai-trailer-2026-10/shots/`. The public-domain paintings in `studio/refs/iconography/` are for study.
3. **People.** No real-actor likeness. Every face is an original design. No gore.
4. **Locked looks.** The Karna, Arjuna, Krishna and crownless-Arjuna sheets (`studio/cast/*/sheet*.png`) are final. Do not regenerate them. Sai's notes on the locks are in the passports.
5. **Canon.** Check every shot against the Ganguli lines in `mahabharat-research/source/` and mark it canon, dramatised, added or changed in `canon_check.md`.
6. **Licences.** Only assets that allow commercial use: CC0, CC-BY, and the free-use terms of Fab/Megascans, Mixamo and Epic's Game Animation Sample. Each CC-BY item that appears in an episode is credited ([`studio/refs/asset-catalogue/CREDITS.md`](../studio/refs/asset-catalogue/CREDITS.md)). Never describe the project as non-commercial on a licence form.
7. **Secrets.** Never commit tokens, API keys or sign-in details. This repository is public.

## Where new things go

| You made | Put it in |
|---|---|
| A character passport or sheet | `studio/cast/<tag>/` |
| A TRELLIS mesh or Blender rig | `studio/cast/<tag>/model/trellis_out/` or `model/rig/` |
| An episode's shots, canon check, layouts | `studio/episodes/<episode>/` |
| A production script | `studio/tools/` (Blender in `blender/`, TRELLIS in `trellis/`, Unreal in `unreal/`) |
| An environment | `world/<place>/` |
| A script that serves the whole repo | `tools/` |
| A reference image or study note | `studio/refs/` |
| A hand-off note between agents | `studio/handoffs/<date>_<who>_<n>.md` |
| A finished or abandoned experiment | `archive/<name>/`, with a line in `archive/README.md` |
| A document about the repo itself | `docs/` |

## Naming and versions

- Versioned files carry `_vN` (`karna_hero_v4.blend`, `front_v2.png`). The highest `N` is current unless the passport or the status table in `studio/pipeline.md` says otherwise. Say in the commit message which version replaces which.
- Episode ids: `s<season>e<ep>_<slug>` for the series (`s1e01_the_scribe`); the duel keeps `ep01_arjuna_vs_karna` because it was built first.
- Shot ids: `A01`, `A02` … within an episode; scenes `sc01` …
- Generated files (`shots.md`, `frame_prompts.md`, `animatic.html`) are rebuilt from `shots.json`; edit the JSON, then run the commands in `studio/README.md`.
- Blender files in the repo are saved with Blender 5.3. Older versions cannot open them without data loss, so update the PC install.

## Branches and pull requests

- Work happens on a feature branch; `main` only changes through a pull request that sai merges.
- Open pull requests as drafts, with a short summary, what changed and how it was checked.
- Do not force-push a branch someone else may have pulled. If a pull request has merged, start the next piece of work from the latest `main` (a new branch, or the same name restarted).
- One topic per branch. Unmerged work that sits on a stale branch is easy to lose, so merge or close branches (see [`cleanup-notes.md`](cleanup-notes.md)).

## Large files

- Git holds code, documents, previews, passports, and the rigs and `.glb` files that production needs to run (about 1.3 GB today).
- Raw downloads (Megascans, sound packs), render outputs and anything over about 100 MB go to the cloud bucket. Record the bucket path in the relevant pick list or document instead of committing the file.
- Before committing a new `.blend`, check whether it replaces an older version; if it does, say so in the commit message so the old one can be archived later.

## Cloud and machines

- The cloud container is wiped when a session ends. Start each session with `bash studio/setup/install_cloud.sh`.
- Sai's PC runs Blender, Unreal Engine and the Megascans install loop. It has a small GPU and 8 GB of RAM, so fights are animated and rendered in Blender in the cloud, and Unreal is used only for background plates.
- Stop every rented VM when it is idle. Leftover disks and snapshots are deleted only with sai's go.
