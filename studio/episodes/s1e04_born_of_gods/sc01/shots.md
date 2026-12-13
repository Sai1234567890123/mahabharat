# Born of Gods: Durvasa's Boon (Scene 01): shot cards (75 s, 12 shots)

Source: Ganguli, Adi Parva (mahabharat-research/source/B01-adi.txt) lines 13314-13332. Aspect 16:9 with 2.39:1 letterbox; subject inside the 9:16 centre band for Shorts.

Location: King Kuntibhoja's house: open courtyard of sandstone pillars and carved screens around a guest pavilion, river terraces below, early morning World MTH (Mathura / Kuntibhoja's house: courtyard, roof terrace), UE level `/Game/Unbuilt/L_Mathura`.

Screen direction: Pritha is LEFT facing right as she serves; Durvasa sits RIGHT facing left, and the line between them is never crossed, even in the night shot at the window (she looks frame right, toward the east).

Rules: one action per shot; hook readable with the sound off in the first 3 s; no text in frame; no gore; no crowds in close shots; newborns only as cloth, light and water; the last shot holds its pose to the last frame.

Grade (S/A/B/C) sets how much hand work a shot gets; Route is 3d (built and animated) or ai (painted key frame driven by our own layout render, decision A); Canon gives the Ganguli lines and the verdict (see canon_check.md). Staging is the layout blockout: set, zone, pose (read by `_series_layout/blockout.py`).

- **I. The guest:** S01 to S05
- **II. The foresight:** S06 to S08
- **III. The mantra:** S09 to S12

| Shot | In | Dur | Grade | Beat | Characters | Camera | The one action | Sound | Route | Canon |
|---|---|---|---|---|---|---|---|---|---|---|
| S01 | 0:00 | 6 s | B | hook | @kunti | Extreme wide, 24mm, slow push-in over the river terraces | Dawn breaks over King Kuntibhoja's house on its river terraces; smoke from the guest fire rises straight. | River at dawn (FS-251655), early birds (FS-614404), one far bell held low. | ai | 13314-13321 canon |
| S02 | 0:06 | 6 s | B | setup | @kunti | Wide, 35mm, slow lateral track | @kunti crosses the open courtyard from frame left with a brass water vessel on her hip, toward the guest pavilion. | Bare feet on stone, cloth rustle, birds (FS-614404). | 3d | 13318-13321 canon |
| S03 | 0:12 | 5 s | B | setup | @durvasa | Medium, 50mm, locked | @durvasa sits bolt upright on a grass mat in the pavilion, both hands on his staff, and stares frame left. | Guest-fire crackle (FS-779877), a low breath. | 3d | 13321-13323 canon |
| S04 | 0:17 | 7 s | B | setup | @kunti, @durvasa | Two-shot, 50mm, locked, Pritha left, Durvasa right | @kunti kneels at frame left and pours water from the brass vessel over @durvasa's feet into a basin; he watches her, unmoving. | Water poured into a brass basin (FS-826884), cloth rustle. | 3d | 13321-13324 dramatised |
| S05 | 0:24 | 6 s | B | setup | @kunti, @durvasa | Over the shoulder, 85mm, locked, over Durvasa's shoulder onto Pritha | @kunti sets a leaf plate of fruit before @durvasa, bows, and waits under his stare without flinching. | Leaf plate on stone, fire low (FS-779877). | 3d | 13321-13324 dramatised |
| S06 | 0:30 | 6 s | A | reaction | @durvasa | Close-up, 85mm, slow push-in | @durvasa's hard stare softens; his jaw unclenches. | Low drone enters (FS-473854); one soft breath. | 3d | 13324 canon |
| S07 | 0:36 | 7 s | A | twist | @durvasa | Extreme close-up on the eyes, 100mm, locked | In @durvasa's half-closed eyes, for a moment, the future he foresees: a deer at a forest edge and a drawn bow. | The drone holds; wind in pines, very far (only in the vision). | 3d | 13324-13327 dramatised |
| S08 | 0:43 | 5 s | B | reaction | @kunti, @durvasa | Over the shoulder, 85mm, locked, over Pritha's shoulder onto Durvasa | @durvasa opens his eyes fully on @kunti; she waits, not knowing what he has seen. | Fire, the drone, silence between them. | 3d | 13324-13327 dramatised |
| S09 | 0:48 | 8 s | S | accident | @kunti, @durvasa | Locked symmetrical two-shot, 35mm, zero camera movement | @durvasa raises one hand and speaks the formula of invocation low; a thin gold thread of light passes from his words to @kunti's joined palms. | Fire hush (FS-779877), a chant bed very low (FS-553453), a single sustained tone. | 3d | 13327-13328 canon |
| S10 | 0:56 | 8 s | S | payoff | @durvasa | Close-up, 85mm, locked, symmetrical | @durvasa tells her what the mantra does. | His voice dry and close; the sustained tone under. | 3d | 13328-13330 canon |
| S11 | 1:04 | 6 s | A | accident | @kunti | Insert, 50mm, locked, at chest height | The gold thread sinks into @kunti's joined palms and is gone. | The tone resolves into fire crackle. | 3d | 13327-13330 dramatised |
| S12 | 1:10 | 5 s | B | transition | @kunti | Medium close-up, 85mm, locked | That night, alone at a lattice window, @kunti turns the words over in her mind and looks east, curious. | Night crickets (FS-594558), lamp flame (FS-680476). | 3d | 13330-13332 canon |

Total: 75 s.

## Frames and staging

- **S01 `kuntibhoja_house_dawn`** (establishing_wide, 24 mm, slow_push; MTH background; @kunti background): Painted dawn sky of cream and peach over a sandstone and timber house stepping down river terraces; mist on the river below; a thin line of guest-fire smoke rises straight from the pavilion at the centre of frame; a tiny figure of @kunti (Pritha, girl variant) at the courtyard edge, frame left of centre.
  - @vyasa: “There was amongst the Yadavas a chief named Sura. And he had a daughter called Pritha, who was unrivalled for beauty on earth.”
  - Route note: Establishing plate of house, terraces and river only: Wan 2.2 image-to-video driven from our UE layout render (depth + first frame). Pritha is a tiny 3D figure composited on top; no face on the AI plate.
- **S02 `pritha_crosses_courtyard`** (wide, 35 mm, track; MTH left; @kunti left): Wide on the sandstone courtyard: @kunti (Pritha, girl variant: coral-red silk sari with a fine gold border, one long plait bound with coral beads) walks left to right past carved screens, a brass water vessel on her hip; the guest pavilion's posts at frame right, the guest fire's smoke rising behind them.
  - @vyasa: “And Pritha in the house of her adoptive father was engaged in looking after the duties of hospitality to Brahmanas and other guests.”
- **S03 `the_terrible_guest`** (medium, 50 mm, locked; MTH right; @durvasa right (seated)): Medium of @durvasa at frame right of centre, seated on a grass mat: emaciated, ash-dusted, wild ash-grey matted locks, long ragged beard, torn bark-cloth rags, the long knotted vilwa staff upright in both hands; red-rimmed eyes hard and unblinking toward frame left; the guest fire low beside him.
- **S04 `pritha_washes_his_feet`** (two_shot, 50 mm, locked; MTH two_shot; @kunti left (kneeling), @durvasa right (seated)): Two-shot in profile: @kunti kneeling at frame left facing right, eyes lowered, pouring a thin stream of water over the sage's cracked bare feet into a brass basin; @durvasa seated at frame right facing left, staring down at her. Both inside the centre band.
- **S05 `she_waits_without_flinching`** (over_the_shoulder, 85 mm, locked; MTH left; @kunti left (kneeling), @durvasa right): Over @durvasa's ash-grey shoulder and matted locks (soft, frame right foreground) onto @kunti at frame left of centre, kneeling, setting down a leaf plate of fruit; she bows, then raises her eyes calmly to his.
- **S06 `the_stare_softens`** (close_up, 85 mm, slow_push; MTH right; @durvasa right): Close-up of @durvasa facing frame left, firelight from below, cool blue fill behind; the deep lines of his brow ease; his eyes half-close.
- **S07 `durvasa_foresees`** (extreme_close_up, 100 mm, locked; MTH right; @durvasa right): Extreme close-up across @durvasa's eyes, centred; in the wet of his eyes a faint painted 2D reflection of a stag at the edge of a Himalayan glade and a bow drawn back. No arrow flies, nothing is struck.
- **S08 `he_looks_on_her`** (over_the_shoulder, 85 mm, locked; MTH right; @kunti left, @durvasa right): Over @kunti's shoulder and coral-beaded plait (soft, frame left foreground) onto @durvasa at frame right of centre; his face now grave and kind, looking straight at her.
- **S09 `the_mantra_given`** (two_shot, 35 mm, locked; MTH two_shot; @kunti left (seated), @durvasa right (seated)): Strictly symmetrical sacred frame: @durvasa seated at centre-right, @kunti kneeling at centre-left with joined palms, the guest fire exactly between them at the centre line, a calm gold glow; the pavilion posts frame both sides.
- **S10 `what_the_mantra_does`** (close_up, 85 mm, locked; MTH right; @durvasa right): Close-up of @durvasa centred, facing frame left a few degrees, firelight on his face, the gold thread fading in the air before him.
  - @durvasa: “Those celestials that thou shall summon by this Mantra shall certainly approach thee and give thee children.”
- **S11 `thread_in_her_palms`** (insert, 50 mm, locked; MTH left; @kunti left): Medium insert at chest height: @kunti's joined palms at the centre of frame, the coral silk and gold border of her sari behind; the last of the gold thread reaches her fingertips. Hands mid-frame, not a close pick-up.
- **S12 `pritha_curious`** (close_up, 85 mm, locked; MTH left; @kunti left): Medium close-up of @kunti at a carved lattice window at night, a clay lamp beside her, moonlight through the lattice on her face; she faces frame right toward the east, where the sky is still dark; her lips shape words without sound.
