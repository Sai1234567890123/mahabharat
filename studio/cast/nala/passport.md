# @nala · passport v2 (storybook layer)

Nala, son of Virasena, king of the Nishadhas, master of horses, lover of dice, the man who lost everything at dice, left his sleeping wife in the forest with half her cloth, served as a charioteer in a changed body, and was found again by her. He exists only inside Brihadashwa's tale to Yudhishthira (B03-vana.txt 5716-8135), so he lives in the **storybook layer** of S4E12: NSD world palette (swan gold `#F2D27A`, rose sandstone `#D79A82`, forest `#2E5A3A`, night `#0E2347`), softer values, broader brush, warm paper-grain vignette. He never appears in a frame-layer shot. Episodes: S4E12 (sc02-sc08, sc10, sc14, sc15). His changed form after Karkotaka's bite is `@nala_bahuka` (separate passport, same skeleton; summary under Form variants below).

Model matched: none yet (no `model/` folder for @nala on 2026-12-11).

## Descriptor (paste verbatim, never shorten)

Nala, king of the Nishadhas in his late twenties, a tall lean horseman with broad straight shoulders, long arms and a narrow waist, warm golden-brown skin, a handsome open oval face, clean-shaven, a straight nose, wide-set dark brown eyes with a steady truthful gaze, long wavy black hair tied up high in a horseman's knot bound with a thin gold band and one small white swan feather, small gold ear studs shaped like swans, an ivory-cream silk dhoti with a broad cerulean-blue border, a long cerulean uttariya over one shoulder that trails behind him when he walks, a gold collar of linked swan plaques, gold armlets, a leather wrist guard on the left forearm, barefoot, painted 3D storybook look: softer values, broad brush texture on skin and cloth, warm paper-grain vignette, swan-gold and rose-sandstone light, Vedic-era material culture only.

## Signature items

- **The swan:** a white swan feather in the knot and swan plaques on the collar (design, from the golden swan he catches and frees, B03 5756-5768).
- **The trailing cerulean uttariya:** it is the cloth that tells his story. In the dice and exile beats it is gone, then he has only one plain cloth, then half of Damayanti's.
- **Horse hands:** he runs a palm down a horse's neck before he does anything else with it (his whole tale turns on horse-lore, 5719-5720, 7410-7432).
- **Palette:** ivory cream `#F1E8D4`, cerulean `#4F8FC0`, swan gold `#F2D27A` (collar and band only). No deep navy (Arjuna), no periwinkle (Krishna's skin), no saffron (Damayanti's pale saffron and Karna's hot saffron stay hers and his).

## Tell

He keeps his word even when it costs him: he looks straight at the person he is reporting to and does not soften the message (the gods' errand, B03 5901-6001). Possessed by Kali, the tell breaks: his eyes stay on the dice board and never come up (6173-6190).

## Drift check

Clean-shaven (Bahuka is the weathered one, Pushkara is the kohl-eyed one); high knot with one swan feather; cerulean and ivory, never blue skin or navy; golden-brown skin, never lightened, never darkened for the exile beats (dust and shadow do that work). No crown larger than the thin band: the five Nalas on the dais (E12-05-03) must be identical, so the look must be simple enough to copy five times.

## Costume (by stage of story)

| Stage | Shots | Look |
|---|---|---|
| King of Nishadha | S4E12 sc02-sc06 | Main descriptor. At the swayamvara (sc05) the same look plus a fresh white garland (the gods' garlands stay fresh, his wilts, 6057-6062). |
| Possessed, at dice | sc06 | Same costume, hair a little loose, the swan feather gone; Kali's smoke reads only in his shadow (6160-6162). |
| One cloth | sc07 | Ornaments taken off on the board's cloth (6266-6267); "attired in a single piece of cloth, his body uncovered" (6267-6268): a plain undyed knee-length cloth, bare chest, hair unbound. The birds carry that cloth off (6284-6296). |
| Half her cloth | sc07-sc08 | "wrapped in half a garment" (6347-6348), the half cut from Damayanti's pale saffron cloth with the sword he finds (6379-6382). Gaunt, dusty. |
| Bahuka | sc10-sc14 | See `@nala_bahuka`. |
| Restored | sc14-sc15 | He puts on Karkotaka's celestial cloth and "regained his native form" (7906): main descriptor, with the celestial cloth as an off-white uttariya carrying a faint moving light in its weave (FX on cloth, never on skin). Returns in "a single car white in hue" (7983-7984). |

## Props and weapons (canon names)

- **Horses and reins:** he chooses lean Sindhu horses by their curls and marks (7410-7422); reins, a plain charioteer's goad (pratoda; design shape: bamboo shaft with a small iron point).
- **Dice:** the bull-marked principal die, which is Dwapara in disguise, called Vrisha (6167-6169). The die belongs to the dice pavilion set, not to him.
- **The sword in the shed:** "a handsome sword lying" by the shed, unsheathed (6379-6381). Plain leaf-shaped iron blade, no hilt jewels; never a hand close-up, always a moon-line silhouette (E12-08-03).
- **Karkotaka's two celestial cloths** (7035-7036); he wears one at 7906.
- **Bow:** Ganguli calls him "the foremost of bowmen" (5726) but he never uses a bow in the tale; none on screen.

## Voice

Hindi VO casting note: male, late twenties to thirties, warm baritone, clear and unhurried, the voice of someone people trust; in the possessed beats it goes flat and quick; as Bahuka (same actor) it drops and roughens, but the reading of his nightly verse keeps Nala's warmth so the audience hears him inside the other body.

Pronunciation: Nala = NUH-luh (short a's, like "null-uh"); Naishadha = nai-SHUH-dhuh; Nishadha = ni-SHUH-dhuh; Virasena = VEE-ruh-SAY-nuh; Vidarbha = vi-DUR-bhuh; Kundina = KOON-di-nuh.

## Rig spec

- Height 182 cm (design; Arjuna reference ~180 cm; Nala is "strong and handsome", 5719). Build lean horseman, long arms, broad shoulders. Head-to-body 1:7.5.
- Rigify human metarig; shared skeleton with `@nala_bahuka` (Bahuka is a morph and arm-length change on the same rig, so the transformation in E12-10-03/04 and E12-14-04 can be a blend, not a cut).
- Extra bones: `knot` (1 bone + swan feather jiggle), `uttariya` chain (8 bones), `collar` (rigid).
- Face shape keys for Rhubarb visemes A-H + X with the same names as `../arjuna/model/rig/arjuna_hero_v1.visemes.json`; add `brow_inner_up`, `jaw_set`, `lids_lower`, `tear_line` (wet-line material blend).
- Cloth sim: dhoti and uttariya; the single cloth and the half cloth as separate cloth assets. Hair: two grooms (knot, unbound to the shoulders).
- Five-Nalas shot (E12-05-03): four god-duplicates are the same rig with `no_shadow`, `no_blink` and `no_sweat` overrides (feet 2 cm off the floor), see `../indra`, `../agni`, `../yama`, `../varuna` tags for the reveal colours.

## Form variants

### Bahuka (S4E12 sc10-sc14), short form

Same skeleton, forearms 12% shorter, a weathered plain older face, Nala's own eyes; undyed hemp cloth and a faded cerulean rag. Full descriptor in `../nala_bahuka/passport.md` (paste that one for Bahuka shots).

## Canon sources (Ganguli)

- Son of Virasena, "strong, and handsome, and well-versed in (the knowledge of) horses", "fond of dice", "foremost of bowmen": B03-vana.txt 5718-5726.
- "In beauty he was like Kandarpa himself in his embodied form": B03 5752-5754; "equal unto the Aswins in beauty": B03 5780-5782; his form like the god of love: B03 5864.
- "possessed of the complexion of gold" (Damayanti speaking of Nala, called also Punyastoka): B03 6611-6613; she also calls him "possessed of large eyes, and a hue resembling the full moon" (B03 6685-6686). Both are praise formulas; we read them as warm golden-brown skin with a luminous key, not as pale skin (design).
- Gods' signs vs the human signs (sweat, blinking, dust, shadow, fading garland): B03 6055-6062.
- Kali enters through the unwashed feet: B03 6155-6162; the die Vrisha: B03 6167-6169.
- Ornaments off, a single cloth, his body uncovered: B03 6266-6270; birds take the cloth: B03 6284-6296.
- Half a garment; the sword; the half cloth: B03 6347-6348, 6374-6382.
- Karkotaka's bite at the tenth step; "I have deprived thee of thy beauty"; two celestial cloths: B03 7007-7012, 7033-7036.
- Choosing the horses by their marks: B03 7410-7422; the car rises to the sky: B03 7431-7436.
- He wears the pure garment and regains his native form: B03 7905-7906.
- A single white car, sixteen elephants, fifty horses, six hundred infantry: B03 7983-7986; "his eyes were red in anger", then forgiveness: B03 8014-8040.
- Not in Ganguli (design choices): his face, beardlessness, hair knot, swan feather and swan jewellery, cerulean and ivory palette, height.

## Canon warnings

- **"Nala abandoned her under a tree with the cloth on a branch."** The world-concept plate says so; Ganguli has them asleep on the ground of a shed and the cloth cut with a sword he finds there (B03 6340-6382). Use the shed.
- **"Nala was turned dark/ugly as a curse."** Ganguli: the bite is Karkotaka's *help*, so that people will not recognise him (B03 7011-7013), and the venom torments Kali, not Nala (7013-7016). Bahuka is not a punishment, and his skin is not darkened.
- **Bahuka the cook.** Popular tellings make him a cook only; Ganguli makes him superintendent of the stables who also cooks (B03 7047-7058). Keep both.

## Period rules

Vedic-era: unstitched dhoti and uttariya, gold and leather, bare feet; no stitched kurta, no turban for the king, no stirrups or saddles on his horses (car horses only), no Western crown. Storybook grade always on; never placed in a frame-layer (Kamyaka) shot.

## Status

v2 · text lock candidate (Claude, 2026-12-11); sheet and sai's lock pending
