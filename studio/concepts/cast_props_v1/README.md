# Cast and props concept art, v1 (code-drawn)

Concept sheets for every character that has a passport in `studio/cast/` (162) and for their signature
props (225). Open `index.html` or `INDEX.md` for the contact sheets and links to every sheet.

These are **design sheets, not final art**. Every sheet says "code-drawn · not final" in its corner. They fix
silhouette, proportion, palette, costume layers, jewellery, headgear and props so modellers and the image pipeline
have one consistent reference. The locked approved sheets in `studio/cast/{krishna,arjuna,karna,arjuna_bare}/sheet.png`
were not touched; the specs here follow them.

## What is here

| Path | What |
|---|---|
| `specs/characters/<tag>.json` | One spec per cast passport: build, skin, hair, headgear, costume layers, jewellery, held props, variants, palette, callouts, drift check, canon notes, sources |
| `specs/props/<id>.json` | One spec per prop: type, length, colours, ornament, emblem, callouts, canon line, sources |
| `SCHEMA.md` | The spec format and its enums |
| `research/` | Period costume, textiles, jewellery, weapons, chariots and banner-emblem research, with sources; `period_palette.json` |
| `sheets/characters/<tag>.jpg` | 2400×1500 sheet: front, side and back turnaround at cast scale, variants, palette, callouts, drift check, tell, props strip, canon notes |
| `sheets/props/<id>.jpg` | 2000×1200 sheet: main and alternate view, length bar, palette, callouts, canon line |
| `contact/` | Cast contact sheets 1–5, props contact sheets 1–5, principal cast lineup at one scale, thumbnails |
| `tools/` | The renderer (figure, headgear, special extras, props, sheet layout, contact sheets) and the spec validator |
| `DECISIONS.md` | Canon and design questions that sai should settle |

## How it is made

No image model and no reference images. Each sheet is drawn by Python code into SVG (layered gradients, clip paths,
pattern bands) and rasterised with `cairosvg`. Specs were written from the cast passports, `studio/episodes/CANON_WARNINGS.md`
and the Ganguli text lines the passports cite, plus the research notes in `research/`. Nothing here calls a paid API;
`studio/tools/gen_sheets.py` (billed) was not run.

## Rebuild

```
pip install cairosvg pillow numpy
cd studio/concepts/cast_props_v1
python3 tools/validate_specs.py          # 0 errors expected
python3 tools/build_all.py               # all sheets + contact sheets (about 90 s on 4 cores)
python3 tools/build_all.py --only bhima,bhima_mace --no-contact
```

Edit a spec, not a JPG. The JPGs are build output (about 82 MB of sheets plus 14 MB of contact sheets, each under
400 KB); if the repo should not carry them, delete `sheets/` and `contact/` and rebuild locally.

## Known limits

- Figures are stylised paper-cut shapes: faces are small and simple, hands are mittens, poses are a neutral A-stance.
  They are for proportion, costume and colour, not acting or likeness.
- Some banner emblems from the text (swan, karnikara tree, moon, vulture, altar, sharabha) are drawn with the nearest
  emblem in the set; see `research/weapons_chariots_iconography.md` and `DECISIONS.md`.
- Chariots are one side view with a schematic team of horses.
- Long ropes and nooses (Yama's pasha, Maya's measuring cord) are drawn coiled at about 1.1 m, so the length bar on
  their prop sheet gives the real rope length, not the drawn coil.
- Aswasena is drawn as a true serpent (`"body_form": "serpent"` in his spec); his sheet height is the raised head and
  his body is about 6 m long, coiled.

## Checks run

- `validate_specs.py`: every spec against the schema enums, colours and prop links.
- Palette check against the passports: every spec palette shares its key colours with its passport hex codes
  (the 15 passports with no hex codes were checked by eye).
- Drift-check scan of every passport descriptor against the spec for beard, crown, footwear, jewellery and grey hair.
  The few hits were allowed exceptions in the passport itself (shell bangles, a copper ear-ring, sandals as an option).
