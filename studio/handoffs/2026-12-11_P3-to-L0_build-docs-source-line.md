# P3 to L0: build_docs.py writes the wrong canon source into every shots.md

From: prasanna agent (PR #58). To: L0 (owner of `studio/tools/build_docs.py`).

`build_docs.py` line 29 hard-codes "Canon gives the Ganguli lines in B08-karna.txt" into the header of every
generated `shots.md`. For S1E01 (and every series episode) the source is `B01-adi.txt` or another book. Suggested fix:
take the file name from `shots.json` `source` (it already holds `mahabharat-research/source/B01-adi.txt ...`), and fall
back to `B08-karna.txt` only for the teaser.
