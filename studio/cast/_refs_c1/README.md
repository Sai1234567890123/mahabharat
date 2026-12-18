# Cast concept art, reference rule c1 (Dec 2026)

Rule from sai: per character at most 10 TV-serial references (copyright), plus the best 90 concept-art references from ArtStation, Pinterest, DeviantArt, Behance and the wider web, ranked by Gemini from several hundred candidates. Nano Banana 3 then makes an ORIGINAL front, back and left turnaround that combines the best ideas without copying any single image or actor's face.

- Reference images are NOT committed (third-party copyright; this repo is public). Each character's `<id>.json` lists the source URL, title, Gemini score and what the image adds.
- Generated turnarounds: `studio/cast/<id>/model/tripo_in/c1_concept/<id>_c1_{front,back,left}.png`
- Scripts: `tools/cast_refs/` (collect + rank: concept90.py; generate: gen_v2.sh; Vertex call: nb3_fuse.py)
- Tripo credits are never spent without sai's approval.
