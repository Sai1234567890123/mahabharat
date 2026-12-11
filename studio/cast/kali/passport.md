# @kali · passport v2 (storybook layer)

Kali, "that vilest of the celestials" (B03-vana.txt 6126), the spirit of strife and of the dark age, who arrives too late for Damayanti's swayamvara with his companion Dwapara, vows to ruin Nala, waits twelve years for a single fault, enters him through his unwashed feet, and is finally driven out by Karkotaka's venom and Damayanti's curse, vomiting poison, and hides in a Vibhitaka tree. He is **not** the goddess Kali (Kālī); the two must never be confused in look, name or sound. Storybook layer only (S4E12 sc06, sc08, sc12; 10 tagged shots).

Model matched: none yet. Ganguli gives no physical description; everything below is design except where cited.

## Descriptor (paste verbatim, never shorten)

Kali, a dark celestial spirit in the shape of a tall, very lean man, all long limbs and narrow shoulders, skin the dull grey-black of cold ash with no shine, a long narrow hollow-cheeked face with a sharp chin and a thin unsmiling mouth, deep-set eyes with ember-orange irises like coals under ash, long black hair that hangs loose and lifts at the ends into drifting smoke, a ragged knee-length wrap of soot-black cloth whose torn hem and loose end dissolve into curling smoke, no jewellery, bare feet that leave no print, the whole outline of his body softening into slow grey-black smoke at the edges while the face and hands stay sharp, no horns, no fangs, no claws, no tail, no wings, painted 3D storybook look: softer values, broad brush texture, warm paper-grain vignette, cool dusk light with a low ember glow from below, Vedic-era culture only.

## Signature items

- **Smoke edges.** His silhouette is a man's; its edges are always moving smoke (2D smoke on twos over the 3D body, per the bible's 2D-energy rule).
- **Ember eyes.** The only warm light on him, treated as fire FX (glow on fire is allowed; no glow on skin).
- **His shadow arrives first** (design): in E12-06-03 a thread of smoke slides out of the dusk and into Nala's shadow before he is seen.
- **Palette:** ash black `#1E1A1C`, ember `#E0592A` (eyes only), smoke grey `#4A4648`, poison vapour black-green `#24332A` (only when he leaves Nala, E12-12-05). No red skin, no purple, no gold.

## Tell

He never stands straight before the gods; he leans in, chin forward, and talks too fast (the vow, 6146-6150). When he is beaten he folds at once: kneels, joins his hands and trembles (7537-7539).

## Drift check

Human proportions and a human face: if he reads as a monster, a goblin, a Western devil or anything with horns, the shot fails. Not blue, not many-armed, no skull garland, no protruding tongue (that is iconography of the goddess Kālī and must never touch him). Invisible to everyone in the tale except the audience when he leaves Nala (7549-7550): other characters never look at him.

## Costume (by stage of story)

| Stage | Shots | Look |
|---|---|---|
| Too late for the swayamvara | E12-06-01, 06-02 | Main descriptor, with Dwapara (`@dvapara`, grey and blank) behind him. |
| Waiting and entering | E12-06-03, 06-04, 08-05 | Only smoke: a thread into Nala's shadow, a shape at his shoulder over the dice board, a smear at the edge of his shadow in the shed. No full figure. |
| Driven out | E12-12-05 | Main descriptor, gaunter, tearing out of Bahuka's chest as smoke and falling to his knees, black-green vapour pouring from his mouth (the venom, 7532-7533), then flowing into the felled Vibhitaka tree (7548). Vapour, never liquid. |

## Props

None. The bull-marked principal die "Vrisha" is Dwapara, not Kali (B03 6167-6169).

## Voice

Hindi VO casting note: male, ageless, a dry thin tenor-baritone with a hiss at the ends of words, fast and resentful; in the plea (7539-7547) it cracks into a frightened whisper. Never a booming demon voice, never pitched down by effect.

Pronunciation: Kali = KUH-lee (both vowels short, the "a" as in "cut"; this is the spirit of the age), never KAA-lee (the goddess Kālī). Dwapara = DWAA-puh-ruh. Vibhitaka = vi-BHEE-tuh-kuh.

## Rig spec

- Height 190 cm (design), very lean, long arms. Head-to-body 1:8 (elongated on purpose).
- Rigify human metarig; feet constrained 1 cm above ground (no prints, no dust).
- Face visemes A-H + X named as `../arjuna/model/rig/arjuna_hero_v1.visemes.json`; add `sneer_L/R`, `brow_lower`, `jaw_tremble` (for the plea).
- Smoke: an edge-dissolve shader (fresnel-driven alpha with noise) on body and cloth plus hand-drawn 2D smoke on twos; a `smoke_amount` driver 0-1 (1 = only smoke, used for the possession shots). Hair as card groom with smoke at the tips.

## Canon sources (Ganguli)

- Kali and Dwapara meet the gods returning from the swayamvara; Kali wanted Damayanti; "that vilest of the celestials, filled with wrath": B03-vana.txt 6115-6129.
- His vow to possess Nala; Dwapara to enter the dice: B03 6146-6150.
- Twelve years watching "for a hole"; Nala says his prayers without washing his feet; "Kali entered his person": B03 6155-6162; Dwapara becomes the die Vrisha: B03 6167-6169.
- Kali drags Nala away from Damayanti in the shed and back: B03 6395-6403.
- Karkotaka: the deceiver "shall dwell in thee tortured by my venom": B03 7012-7016.
- Kali comes out "incessantly vomiting from his mouth the virulent poison of Karkotaka"; frightened, trembling, joined hands; Damayanti's curse; enters the Vibhitaka tree; "invisible to others": B03 7531-7554; returns to his abode: B03 7558-7559.
- Nala's verdict: "it was Kali who did it all": B03 8026.
- Not in Ganguli (design choices): every part of his look.

## Canon warnings

- **Kali is not Kālī.** The demon of the dark age (masculine, short vowels) is a different being from the goddess Kālī. No shot, subtitle or sound cue may mix them (no tongue, no skull garland, no blue-black goddess imagery).
- **Kali with horns or as a red demon.** Calendar-art and TV give him horns or a red demon body; Ganguli gives no description at all. Keep him human-shaped (S4E12 episode.md, open question 3).

## Period rules

No Western demon iconography, no bat wings, no pitchfork, no armour. Smoke is drawn in the 2D energy style, not a photoreal fluid. Storybook grade always on.

## Status

v2 · text lock candidate (Claude, 2026-12-11); sheet and sai's lock pending
