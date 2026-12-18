# Perceptual realism checklist for a painted world (from study 036)

The essay's point: viewers believed CG creatures more than a real actor because the CG world was dense, consistent and
physically logical, while other films hid unfinished worlds behind blur. "Perceptual realism" is not photorealism, so it
applies to our painted look too. Run through this on every S and A shot before render (step 10).

| # | Check | How we test it | Pass when |
|---|---|---|---|
| 1 | Deep focus where the story is the world | `living_layers.py` prints near/far sharp limits per camera | Wides S01, S03, S06 sharp from the altar to the tree line; only macro S08/S12 use shallow focus |
| 2 | Every depth band alive | Same script lists bands in frame | At least two of near / mid / far move in each wide (embers, mist, birds, leaves) |
| 3 | Weight | Scrub the animatic: does cloth settle, does the seated body sink into the mat? | No floating contact; feet and hands have contact shadows (study 030) |
| 4 | Light logic | Every light has a visible or implied source (study 029, 031 `motivation` note) | No light without a source |
| 5 | Colour logic ("biological" palette) | Each character's colours come from where they live and what they do (passport) | Vyasa = forest-hermit earth tones; Ganesha gold/red; Brahma lotus pinks and gold; no neon |
| 6 | Medium interaction | Where a character meets fire, smoke, water, dust: is there a response? | Smoke bends around Vyasa's hand in S02; dust lifts in S06 arrival |
| 7 | Garments complete | Cloth simulated as a whole piece, not only what the camera sees | Dhoti and uttariya simulate fully, pre-rolled |
| 8 | No hiding blur | Is any blur covering missing work? | Blur only for story focus, never to hide an unfinished background |
