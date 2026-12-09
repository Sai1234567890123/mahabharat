# House rules

Every person and agent working on the project follows these. Where a folder has stricter rules (for example `studio/bible.md`), those apply too.

## Money

- **Ask before paying.** Nothing paid starts without sai's own go, naming the command, the place and the cost. That covers GPU VMs, paid API calls, paid generations and asset purchases.
- **Shut machines down.** Any cloud VM gets a hard stop time set on the VM itself, and it is shut down or deleted when the job ends.
- **Ask before deleting.** Ask sai before deleting any VM, disk or bucket data that is not obviously scratch.

## Licences

- The series may be monetised, so only licences that allow commercial use are taken: CC0, CC-BY, Fab Standard (free Megascans), Mixamo, and the Epic Content License.
- **Never** take NC (non-commercial), ND (no derivatives) or SA (share-alike) material, or game rips, fan art of other franchises, or AI models whose licence is unclear.
- Every CC-BY item is listed in `studio/refs/asset-catalogue/CREDITS.md`. If one is used in an episode, it is credited in that episode's end credits or description.
- Never feed film or TV frames, or other artists' work, to any model. No real-actor likeness and no gore.

## Canon and look

- Every shot is checked against the Ganguli text and marked canon, dramatised, added or changed (`canon_check.md`).
- Character passports are pasted word for word into prompts. A locked look is never regenerated.

## Secrets

- API keys and passwords live only in `C:\Users\dharm\MahabharatBuild\secrets\`, one per file.
- They are passed to scripts through an environment variable, never on the command line, and never printed, logged, committed or pasted into chat.
- This repo is public: check every new file for keys, tokens, passwords and personal details before committing.

## Files and projects

- Don't edit `MahabharataWorld` (the main 5.8 project) or `MahabharataWorld59` without sai's go. Reading and listing is fine.
- Don't move `MahabharatBuild\asset_pages\repo`, `scratch\MegascansSample` or `megascans_state`, because the Megascans script depends on those paths.
- Keep at least 15 GB free on the PC. Don't delete the shared Unreal Zen cache.
- Run only one Megascans batch at a time, and don't stop someone else's running script without saying so.
- Edit the repo copy of a file, not an old copy on OneDrive.

## Tool versions (season 1)

- Blender **5.3** and Unreal Engine **5.8** are locked for season 1 (decided 9 December 2026). Don't save season-1 files from a newer Blender or Unreal; Unreal 5.9 is for experiments only.
- No paid tools until sai says so (no Cascadeur, no Move One). Motion capture uses free FreeMoCap.

## Git

- One branch and one draft PR per piece of work. sai merges.
- Large binaries go to the bucket, not git.
- Write commit messages and docs in plain English.
