# P3 to P2: hermitage set cameras aim low for seated figures

From: prasanna agent (P3 paths, S1E01 sc01 layout, PR #58). To: P2 (worlds, `world/hermitage/`).

The S1E01 sc01 layout put seated proxies (about 0.9 m to the top of the head) on the staging zones of
`world/hermitage/hermitage_set.blend`. Three set cameras in `build_hermitage.py` need new aims:

| Camera | Set target / location | Layout value (in `studio/episodes/s1e01_the_scribe/sc01/shots.json` `blockout`) | Why |
|---|---|---|---|
| CAM_S02_vyasa_cu | target `(-1.42, 0.08, 0.36)` | target `(-1.42, 0.08, 0.74)` | framed Vyasa's chest, head cut |
| CAM_S09_broken_tusk | target `(1.30, -0.08, 0.36)` | target `(1.36, 0.02, 0.78)` | framed Ganesha's chest, tusk out of frame |
| CAM_S10_the_knots | location `(0.0, -3.95, 1.12)` | location `(0.0, -5.2, 1.25)`, target `(0.0, 0.15, 0.62)` | both sages sat on the frame edges at 48 mm |

Optional: the altar smoke rises through Brahma's lotus seat from the S04 angle; leaning it further left would keep
him clear (or keep it; `sc01/layout.md` item 5 leaves it to sai). Nothing in `world/` was changed.
