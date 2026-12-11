# @ganga · passport v2 (text lock candidate)

Ganga, the river goddess, "daughter of Jahnu" and "daughter of Himavat", who takes a human form to bear the eight Vasus to Shantanu. S1E02 (bride and mother; returns Devavrata grown). Cameo: S5E18 (she sends the sages as swans to the fallen Bhishma; shown as river light and swans, not as a figure unless sai asks).

## Descriptor (paste verbatim, never shorten)

Ganga, the river goddess in human form, a tall celestial woman of ageless youth, smooth fair warm-ivory skin, a calm oval face with large dark eyes, a faint private smile and pearly teeth, very long black hair falling loose to the backs of her knees in slow, heavy waves like moving water, threaded with fine strings of river pearls, a small gold-and-pearl ornament at the parting, pearl ear drops, a many-strand necklace of pearls with a gold clasp, thin gold bangles and anklets, a draped sari of fine translucent white silk woven with pale aquamarine threads that catch the light like lotus filaments, a long pale aquamarine silk veil-scarf trailing from her shoulders behind her like a current, bare feet; painted 3D animated-series character, crisp silhouette, soft painted shading, warm gold key light and cool blue shadow; her divinity shows only in the water and light around her, never as a glow on her skin.

## Signature items

- **The trailing aquamarine scarf and knee-length loose hair.** The longest flowing silhouette in the cast; both move like a current even when she stands still (sim, see Rig spec).
- **Pearls.** No gold crown. Pearls and fine gold only.
- **Colour accent:** pearl white and pale aquamarine. Distinct from Krishna's blue skin and crimson-gold, from Arjuna's deep blue, and from Pandu's deep teal.
- **Palette:** pearl `#F4F1EA`, pale aquamarine `#A8DCD4`, soft gold `#E3C46A`. No saturated blue, no crimson.

## Tell

She smiles when others would weep: she throws the newborns in "smilingly" (B01 12003-12004). She never hurries and never raises her voice.

## Drift check

Loose hair to the knees, white-and-aquamarine silk, pearls, no crown, no glow on skin. A crown, a tied-up hairstyle, saturated blue cloth, a fish-tail or a crocodile mount means a failed shot.

## Costume (by age and stage of story)

| Stage | Episode | Look |
|---|---|---|
| Celestial bride on the Ganga bank | S1E02 | main descriptor; "decked with celestial ornaments, and attired in garments of fine texture that resembled in splendour the filaments of the lotus" (B01 11949-11951). |
| Mother at the river | S1E02 | same; a cloth bundle in her arms, wading to the knees. |
| Goddess returning Devavrata | S1E02 | see Age variants: "fine robes of white", ornaments (B01 12238-12241). |
| Swans for Bhishma | S5E18 | not a figure: river light, the Manasa swans (B06 16851-16855). |

## Props and weapons (canon names)

- None. No weapon, no vehicle in Ganguli's Adi Parva text. The crocodile (makara) mount of temple art is not in these chapters; leave it out unless sai asks (would be **added**).

## Voice

Hindi VO casting note: a woman's mezzo-soprano that sounds ageless, 30s in timbre, soft and very even, with a slight distance, as if heard across water; no breathiness, no echo effect baked in (reverb is a mix decision). Pace slow; her revelation speech (B01 12010-12025) is calm, not tragic. Pronunciation: Ganga = "GUN-gaa"; Jahnavi (daughter of Jahnu) = "JAAH-nuh-vee"; Bhagirathi = "BHAA-gee-ruh-thee"; Vasu = "VUH-soo".

## Rig spec

- Height 178 cm (taller than Shantanu's shoulders by design: she is a celestial). Build: long and slender, long neck, long arms. Head-to-body ratio 1:8 (the most elongated figure in the cast).
- Rigify human metarig (female proportions) with face rig; Rhubarb lip-sync shape keys `mouth_A` to `mouth_H` and `mouth_X`, plus `blink_L/R`, `brow_up/down_L/R`, `jaw_open`, `smile_soft`.
- Hair: knee-length curve groom split into 6 to 8 sim clumps with water-like drag (high damping, slow return), pearl strings as rigid instances on guide curves. Cloth sim: translucent silk sari (very light, low stiffness) and the trailing scarf with a constant soft force field so it streams even indoors. Wet variant: a shader parameter for darker, clinging cloth when she wades.
- FX: water sheets and rising droplets for the goddess variant are FX meshes or 2D, never emission on her skin (bible: glow only on energy, sun and fire).

## Age variants

### Goddess Ganga returning Devavrata (S1E02), descriptor (paste verbatim)

Ganga as the goddess rising from her river, a tall celestial woman of ageless youth standing waist-deep in clear moving water, smooth fair warm-ivory skin, a calm oval face with large dark eyes and a faint smile, very long black hair falling loose and streaming with water, threaded with river pearls, a gold-and-pearl ornament at the parting, pearl ear drops, a many-strand pearl necklace, gold armlets and bangles, fine robes of white silk with a pale aquamarine sheen that cling and drip, a pale aquamarine veil-scarf floating on the water behind her, one arm resting around the shoulders of a tall young man at her side; painted 3D animated-series character, crisp silhouette, soft painted shading, warm gold key light and cool blue shadow; light and spray move around her, never a glow on her skin.

## Canon sources

Ganguli translation, `mahabharat-research/source/`:

- B01-adi.txt 11900-11924: as a maiden she sits on Pratipa's right thigh and is promised to his son.
- B01-adi.txt 11938: "that fair-complexioned one" (Pratipa to Shantanu).
- B01-adi.txt 11946-11951: on the Ganga bank, "a lovely maiden of blazing beauty ... of faultless and pearly teeth and decked with celestial ornaments, and attired in garments of fine texture that resembled in splendour the filaments of the lotus".
- B01-adi.txt 11975-11986: her condition: he must never interfere or speak unkindly.
- B01-adi.txt 11988-11996: "assuming a human form of superior complexion and endued with celestial beauty"; music and dance.
- B01-adi.txt 11998-12025: throws seven newborns into the river "smilingly"; at the eighth reveals "I am Ganga, the daughter of Jahnu" (12012); the Vasus and the curse; names the child Gangadatta (12025).
- B01-adi.txt 12236-12256: returns the grown son, "assuming a beautiful form", "bedecked with ornaments and attired in fine robes of white" (12238-12241).
- B05-udyoga.txt 22068: "my mother Bhagirathi" stands on the field at Bhishma's fight with Parashurama.
- B06-bhishma.txt 16851-16855: "Ganga, the daughter of Himavat, sent unto him the great Rishis in swanlike form".
- Design choices (not in Ganguli): skin tone exact shade, hair length, pearls, colours, height, the trailing scarf.

## Canon warnings (TV and folk myths kept out)

- **The makara mount.** Common in temple images and TV; not in these Ganguli chapters. Not canon here.
- **Eight sons, seven drowned.** Ganguli says "eight children" were born (B01 11997-11998) but the eighth is saved (12003-12007): seven go into the river. Keep the count at seven on screen.
- **No child in the water.** We never show an infant submerging: the river closes over a cloth bundle at the edge of frame (bible gore rule; child safety).

## Period rules

Vedic-era: draped unstitched silk, pearls and gold, bare feet. No stitched blouse with puffed sleeves, no tiara, no Western mermaid or fantasy-water-spirit imagery. Divine moments use water, light and sound, never skin glow.

## Status

v2 · text lock candidate (Claude, 2026-12-11); sheet and sai's lock pending
