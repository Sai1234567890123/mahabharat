# Budget rules for any paid generation (study 041), mapped to our money gates

Acrylic remade a 63-clip AI short for about $118 instead of $39,000 of credits. The rules below are his, rewritten
for our house rules (nothing paid without sai's go; daily budget USD 15; AI video rejected for finals in Nov 2026,
so these apply to stills, sheets and any approved test clip).

| His rule | Our version | Where |
|---|---|---|
| Headless character sheet: front/side/back bodies without heads + one medium close-up as the only face | When we make painted sheets for Vyasa, Ganesha, Brahma, keep ONE face panel per sheet; erase extra heads in Krita, never regenerate to fix | `studio/cast/<hero>/` (locked-reference law, `studio/bible.md`) |
| Image price is the same at 720p, 1K and 2K: always 2K | Check the quote per resolution before asking sai; pick the highest at the same price | quote line in the PR |
| Batches of 3, not 8 | Max 3 variants per prompt, logged in `studio/log.md` | bible law 2 |
| Draft at 480p, upscale only the picks | Drafts at 480p/720p are already the bible rule; upscale only approved selects | `studio/bible.md` money gates |
| One side of an exchange per generation, intercut later | One location + one camera side per shot card; coverage of each side is its own shot | `studio/episodes/s1e01_the_scribe/sc01/shots.md` |
| Fix in the edit first: trim, mirror, cut on the music | Trim and cut on beats yes; mirror NO for heroes (asymmetric costume and the locked screen direction); fix the camera instead with `screen_direction_check.py` | step 2 animatic |
| Always attach the prop reference (the watch changed when he forgot it) | Every @-tagged prop that appears in a close-up is attached, e.g. Ganesha's stylus and broken tusk in S08/S09 | `frame_prompts.md` |
