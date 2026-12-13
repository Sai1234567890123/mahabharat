# Spec schema for the cast and props concept sheets (v1)

One JSON file per character in `specs/characters/<tag>.json` (tag = folder name in `studio/cast/`), one per prop in
`specs/props/<prop_id>.json`. The renderer (`tools/`) draws every sheet from these files only, so every visual fact
must be in the spec. Colours are `#RRGGBB`. Values marked *enum* must be one of the listed words exactly.
`python3 tools/validate_specs.py` checks all files.

## Character spec

```json
{
  "tag": "bhishma",
  "name": "Bhishma",
  "title": "Kuru grandsire",
  "stage": "Grandsire, S1E05 to S5E16 (main descriptor)",
  "passport": "studio/cast/bhishma/passport.md",
  "kind": "human",
  "sex": "male",
  "age": 78,
  "height_cm": 192,
  "build": "heroic",
  "skin": "#9A6440",
  "hair":     {"style": "shoulder", "color": "#EDEBE4"},
  "beard":    {"style": "long", "color": "#EDEBE4"},
  "headgear": {"type": "turban", "color": "#F2EFE6", "accent": "#D9A21B", "crest": "palm", "feather": false},
  "mark":     {"type": "vertical_line", "color": "#F2EFE6"},
  "upper":    {"type": "bare", "color": "#F2EFE6", "accent": "#D9A21B"},
  "uttariya": {"type": "left_shoulder", "color": "#F2EFE6", "border": "#D9A21B"},
  "lower":    {"type": "dhoti_long", "color": "#F2EFE6", "border": "#D9A21B", "pattern": "plain"},
  "girdle":   {"type": "sash", "color": "#D9A21B"},
  "jewellery": {"metal": "#D9A21B", "collar": "broad", "earrings": "studs", "armlets": true, "bracelets": "wide",
                "anklets": false, "necklace": "none", "sacred_thread": false, "garland": "none"},
  "feet": "bare",
  "held": {"right": null, "left": "bhishma_white_bow", "back": null},
  "extras": [],
  "pose": "hands_folded",
  "palette": [{"name": "White", "hex": "#F2EFE6"}, {"name": "Silver", "hex": "#C9CDD2"}, {"name": "Gold", "hex": "#D9A21B"}],
  "callouts": ["White turban, gold palmyra crest (never a gold crown)", "Beard to mid-chest", "..."],
  "drift_check": "White turban with gold palm crest; white beard; white dhoti.",
  "tell": "Stands absolutely still, hands folded, while others argue.",
  "props": ["bhishma_white_bow", "bhishma_palmyra_standard", "bhishma_conch"],
  "variants": [
    {"label": "Kurukshetra (S5E17-18)", "override": {"upper": {"type": "scale_mail", "color": "#E8E6E0", "accent": "#C9CDD2"}}}
  ],
  "canon_notes": ["CANON_WARNINGS row or passport note, short"],
  "sources": ["Ganguli B06 2687-2690 (white head-gear, palmyra standard)"]
}
```

### Enums

- `kind`: human, deity, rakshasa, naga, sage, child, animal_form, celestial
- `sex`: male, female
- `build`: slim, athletic, heroic, heavy, giant, elder_frail, child, petite
- `hair.style`: bald, shaved_tuft, short, shoulder, long_loose, curly_long, top_knot, jata, braid, bun, wild
- `beard.style`: none, stubble, moustache, short, full, long, long_white_sage
- `headgear.type`: none, crown_tall, crown_flame, crown_low, diadem, turban, jata_crescent, cobra_hood, helmet, veil, flower_wreath, hood_cloth
- `headgear.crest`: none, palm, peacock_feather, jewel, sun_disc, crescent, lotus, plume
- `mark.type`: none, tilak_u, tripundra, bindi, vertical_line, ash
- `upper.type`: bare, cuirass, scale_mail, breast_band, bark, deerskin, shawl_wrap, kancuka_armour, skins_rough
- `uttariya.type`: none, left_shoulder, both_shoulders, over_head, waist_tied
- `lower.type`: dhoti_short, dhoti_long, antariya_pleated, skirt_long, bark_skirt, loincloth, tiger_skin
- `lower.pattern`: plain, stripes, checks, floral_border, temple_border, dots
- `girdle.type`: none, sash, gold_belt, plaque_girdle, rope
- `jewellery.collar`: none, thin, broad, layered;  `earrings`: none, studs, hoops, kundala, lotus, serpent;
  `bracelets`: none, thin, stacked, wide;  `necklace`: none, pearls, rudraksha, beads, medallion, kaustubha;
  `garland`: none, flowers, vaijayanti, skulls_none_for_now, lotus
- `feet`: bare, sandals, wrapped
- `pose`: stand, hands_folded, holds_weapon_low, weapon_shoulder, namaste, blessing (abhaya mudra), staff
- `extras` (list, any of): quiver, shield, halo, extra_arms_4, third_eye, fangs, tusks, tail, wings, horns,
  blindfold, cobra_hoods_5, cobra_hoods_7, river_waves, flames, crescent_moon, elephant_head, monkey_face,
  sun_rays, lotus_seat, water_pot, rosary, ash_body, tattoos

Heights: use the passport's rig spec; if absent, adult male 172, adult female 160, child by age.
`held` values are prop ids (or `null`). Put up to 8 short callouts (under 60 characters each) and 4 to 6 palette swatches,
taken from the passport palette where it has one. `variants` (0 to 2) are drawn as small front figures; an override
replaces whole sub-objects of the main spec.

## Prop spec

```json
{
  "id": "bhishma_conch",
  "name": "Bhishma's conch",
  "owners": ["bhishma"],
  "type": "conch",
  "length_m": 0.32,
  "palette": [{"name": "Shell white", "hex": "#F1ECE0"}, {"name": "Silver band", "hex": "#C9CDD2"}],
  "params": {"body": "#F1ECE0", "metal": "#C9CDD2", "accent": "#D9A21B", "ornament": "band"},
  "callouts": ["Plain white conch", "Silver mouth band (design)"],
  "canon": "Blown with a lion's roar to open the battle (B06 3475-3477); name not given in Ganguli.",
  "sources": ["Ganguli B06 3475-3477"]
}
```

- `type` (enum): bow, longbow, arrow, quiver, mace, sword, spear, trident, axe, discus, conch, chariot, banner,
  umbrella, flute, crown, vessel, kamandalu, garland, shield, plough, noose, staff, vajra, lotus, dice, rosary,
  pot, lamp, fan, jewel, book, chain, club
- `params` common keys: `body`, `metal`, `accent`, `wood`, `cloth` (colours); `ornament` (enum: none, band, rings, filigree,
  gems, lotus, serpent, sun, palm, ape, peacock, elephant, flag); `emblem` (for banners: ape, palm, elephant, serpent,
  peacock, bull, lion, boar, sun, garuda, star, plough, flag); `count` (int, e.g. horses or spokes); `horses` (colour).
  Optional `shape` (enum): `octagonal` (faceted mace head, Bhima), `ladle` (vessel drawn as a sruva/sruk ladle),
  `wheel` (discus drawn as a plain spoked chariot wheel); `spokes` (int) for wheels.
- Prop id is `<owner_tag>_<short_name>` (snake_case). A prop shared by several characters is written once, by its first
  canonical owner, and the others list its id.
