"""3-minute Mahabharat trailer storyboard v1 (source of truth).
python storyboard.py  -> storyboard.json + storyboard.md

Structure: Baahubali "The Eternal War" three-beat shape (trailer-analysis/01-shot-analysis.md) with
serial-trailer character beats (sutradhaar narration, iconic one-shot character moments).
src: "new" = NB3 concept frame to generate, "A##" = existing ep01 NB3 keyframe, "card"/"yantra"/"impact"/"black"
= built in the edit, "vid:<file>" = existing render clip.
Ritual rhyme (EW rule 8): Krishna's conch opens, returns at the conch roll, closes on his flute.
"""
import json, os

H = os.path.dirname(os.path.abspath(__file__))
SHOTS = []
def s(dur, act, src, shot, chars="", cam="", sound="", vo="", tags=""):
    SHOTS.append(dict(dur=dur, act=act, src=src, shot=shot, chars=chars, cam=cam, sound=sound, vo=vo, tags=tags))

A0, A1, A2, A3, A4, A5, A6, A7 = ("0 Cold open", "1 The bloodline", "2 The dice", "3 The warning",
                                  "4 The war begins", "5 The war", "6 The fall of the sun", "7 Title and button")
# ---- Act 0: cold open (mystery)
s(3.0, A0, "yantra", "Black. A gold line-art Sri Yantra draws itself on, then folds into a single point of light.", "", "Locked, centered", "One long Panchajanya conch from silence", "", "sacred-geometry transition")
s(4.0, A0, "new", "Pre-dawn Kurukshetra, extreme wide: two armies as endless lines of torches on a dark plain, a single chariot with a monkey banner tiny at the centre, first blue light on the horizon. Place card in the edit: KURUKSHETRA.", "", "Static extreme wide, figures under 5% of frame", "Wind, far horses, conch tail", "", "scale, place card")
s(3.5, A0, "new", "Extreme close-up: Krishna's lips and fingers on the white Panchajanya conch, dawn rim light catching the conch's spiral and his peacock feather.", "krishna", "Macro, slow push", "Conch swells", "Whenever dharma declines... I come.", "hero ECU, ritual rhyme")
s(0.25, A0, "impact", "Negative flash of the conch close-up.", "", "", "Sub boom", "", "negative flash")
s(2.75, A0, "new", "Medium close-up: Krishna lowers the conch and looks straight into the lens, calm, the battlefield blurred behind.", "krishna", "Locked, shallow depth", "Silence, one heartbeat", "", "serial sutradhaar look")
# ---- Act 1: the bloodline (serial character intros, slow push-ins)
s(3.0, A1, "new", "Painted world: Hastinapur stacked on terraces above the Ganga at golden hour, gopurams and banners, far layers fading into pastel haze, a tiny figure on a ghat below.", "", "Slow crane down", "Tanpura drone, river", "A house divided...", "painted world, scale")
s(3.0, A1, "new", "Young Devavrata (Bhishma) on the riverbank raises his right hand to the sky taking his vow; flowers fall from a clear sky around him.", "bhishma", "Low angle, slow push", "Choir breath", "", "iconic vow")
s(2.5, A1, "new", "Gandhari ties a silk blindfold over her eyes beside the blind king Dhritarashtra on the throne, lamplight.", "gandhari,dhritarashtra", "Two-shot, slow push", "Silk whisper", "", "serial character beat")
s(2.5, A1, "new", "Dawn river: young Kunti, alone, lets a reed basket drift away; inside it the sunlight catches a tiny gold earring and breastplate glint (the infant is not shown in detail).", "kunti", "Wide, locked", "Water, a single bell", "", "Karna's birth, easter egg")
s(2.5, A1, "new", "Drona's test: extreme close-up of young Arjuna's eye along an arrow shaft, a wooden bird on a far branch in focus.", "arjuna,drona", "ECU, rack focus", "Breath held", "", "bird's-eye test")
s(3.0, A1, "new", "The tournament arena: Karna in gold armour and earrings raises his bow to the sun, the crowd behind him hushed, sunlight flaring around him.", "karna", "Low angle hero shot", "Crowd hush, sun swell", "", "Rangabhoomi, Surya halo")
s(2.5, A1, "new", "Duryodhana places a crown on Karna's head in the arena, both lit by the sun, friendship sealed.", "duryodhana,karna", "Medium two-shot", "Drum", "", "bond")
s(2.5, A1, "new", "In the royal stands Kunti grips the rail, eyes wet, recognising the earrings of the son she gave away.", "kunti", "Close-up, slow push", "Heartbeat", "", "serial emotional beat")
s(3.0, A1, "new", "Draupadi rises out of the roaring yajna fire, calm and fierce, flames parting around her dark skin and red silk.", "draupadi", "Locked symmetrical, slow push", "Fire roar, choir", "", "ritual rhyme: fire")
s(3.5, A1, "new", "The swayamvara: Arjuna looks down into a bowl of oil at the reflection of a spinning fish target above, bowstring drawn to his cheek.", "arjuna", "Top-down into the reflection, then up", "Wheel creak, string", "", "iconic feat")
# ---- Act 2: the dice
s(2.5, A2, "new", "The Maya Sabha of Indraprastha: crystal floors and water pools so clear they look like stone; Duryodhana stumbles into a pool, the hall echoes.", "duryodhana", "Wide, slow dolly", "Splash, distant laughter", "", "Maya Sabha illusion")
s(2.0, A2, "new", "Extreme close-up: ivory dice tumbling in slow motion over a gold-and-maroon game cloth, Shakuni's ringed fingers in the foreground.", "shakuni", "Macro, speed ramp", "Dice clatter slowed", "", "dice easter egg")
s(2.0, A2, "new", "Yudhishthira by lamplight, sweat on his brow, staring at the board as he loses everything.", "yudhishthira", "Close-up, locked", "Low drone", "", "")
s(2.0, A2, "new", "Shakuni's slow smile in the shadows of the gaming hall.", "shakuni", "Close-up, slow push", "Single dice click", "", "villain beat")
s(2.5, A2, "new", "The great sabha, symmetrical wide: Draupadi stands alone at the centre of the hall; the elders on their thrones with heads bowed.", "draupadi,bhishma,drona,dhritarashtra", "Locked symmetrical wide", "Silence", "", "sacred symmetry")
s(3.0, A2, "new", "Draupadi with eyes closed and palms joined in prayer; an endless sari of golden light streams and spirals around her, filling the hall.", "draupadi", "Slow orbit", "Choir rises", "", "divine grace, no disrobing shown")
s(2.0, A2, "new", "Bhima roars his vow, mace raised, fire behind him.", "bhima", "Low angle, push", "Roar, drum", "", "oath")
s(0.5, A2, "impact", "Red-and-black impact frame of Bhima's silhouette.", "", "", "Hit", "", "impact frame")
s(3.0, A2, "new", "Draupadi with her hair unbound, firelight on her face, eyes on the camera: she will not tie it again.", "draupadi", "Close-up, locked", "Fire", "", "vow")
s(3.0, A2, "new", "Exile: the five Pandavas and Draupadi walk into a vast forest, tiny under colossal trees, light shafts.", "yudhishthira,bhima,arjuna,nakula,sahadeva,draupadi", "Extreme wide, slow track", "Forest", "", "scale")
s(3.0, A2, "new", "Arjuna in deep penance on a Himalayan peak, standing on one leg in snow, lightning gathering in the clouds above him.", "arjuna", "Wide, slow push up", "Thunder roll", "", "power build")
# ---- Act 3: the warning
s(3.0, A3, "new", "Krishna walks into the Hastinapur sabha as the envoy of peace; the whole court rises.", "krishna,bhishma,duryodhana", "Symmetrical wide, slow push", "Footsteps, choir", "", "embassy")
s(2.0, A3, "new", "Duryodhana, close-up, refuses: not even the land on a needle's point.", "duryodhana", "Close-up", "Silence", "", "refusal")
s(3.0, A3, "new", "Krishna's divine form blazes inside the sabha: many arms, a thousand suns of light; courtiers shield their eyes, the blind king sees for a moment.", "krishna,dhritarashtra", "Locked frontal, slow push", "Light roar", "", "Vishvarupa warning")
s(3.0, A3, "new", "Sunset riverbank: Krishna tells Karna the truth of his birth; a single tear on Karna's face, the sun behind him.", "krishna,karna", "Over-the-shoulder, slow push", "Drone", "", "Karna's secret")
s(2.5, A3, "new", "Karna, gold light peeling from his body, holds out his golden armour and earrings in both hands to a disguised brahmin (Indra).", "karna", "Low angle, locked", "Choir", "", "Kavacha-Kundala gift, no gore")
s(2.5, A3, "new", "Kunti and Karna face each other at the river at dawn; she reaches for his hand.", "kunti,karna", "Two-shot, locked", "Water", "", "serial emotional beat")
# ---- Act 4: the war begins
s(4.0, A4, "new", "Kurukshetra, colossal extreme wide in daylight: two armies of chariots, elephants and banners face each other across the plain; dust in layers.", "", "Slow crane up", "Drums begin", "Eighteen armies. Eighteen days. One field.", "scale")
s(1.2, A4, "new", "Bhishma on his chariot blows his conch, roaring like a lion.", "bhishma", "Low angle", "Conch", "", "conch roll")
s(1.0, A4, "new", "Krishna blows Panchajanya on the chariot.", "krishna", "Medium close-up", "Conch", "", "ritual rhyme")
s(1.0, A4, "new", "Arjuna blows Devadatta.", "arjuna", "Medium close-up", "Conch", "", "conch roll")
s(1.0, A4, "new", "Bhima blows the great conch Paundra.", "bhima", "Medium close-up", "Conch", "", "conch roll")
s(1.0, A4, "new", "Yudhishthira blows Anantavijaya.", "yudhishthira", "Medium close-up", "Conch", "", "conch roll")
s(1.0, A4, "new", "Nakula and Sahadeva blow Sughosha and Manipushpaka side by side.", "nakula,sahadeva", "Two-shot", "Conch chord", "", "conch roll")
s(2.8, A4, "new", "Arjuna's hands tremble; Gandiva slips from his fingers onto the chariot floor.", "arjuna", "Insert, slow motion", "Bow thud, silence", "", "doubt")
s(3.0, A4, "new", "Krishna turns on the chariot to face Arjuna; behind them both armies are frozen mid-charge, dust hanging in the air.", "krishna,arjuna", "Locked symmetrical", "Time stops: no sound", "", "Gita, time-stop")
s(6.0, A4, "new", "The cosmic form: a colossal Krishna fills the sky, galaxies and suns inside him, many arms with conch, chakra, mace and lotus; far below, the tiny chariot and a kneeling Arjuna.", "krishna,arjuna", "Locked frontal, slow push", "Choir, sub bass", "I am Time, the destroyer of worlds.", "Vishvarupa, sacred geometry")
s(1.0, A4, "impact", "Whiteout.", "", "", "Thunder", "", "whiteout transition")
# ---- Act 5: the war (fast montage, impact frames)
s(2.0, A5, "A05", "Chariot charge at wheel height, white horses surging.", "krishna,arjuna", "Low tracking", "Hooves, drums", "", "reuse")
s(1.5, A5, "A08", "Overhead: arrows blot out the sun.", "", "Top-down", "Arrow roar", "", "reuse")
s(1.5, A5, "new", "Bhishma raining arrows from his chariot; Shikhandi stands in front of Arjuna's chariot, and Bhishma lowers his bow.", "bhishma,shikhandi,arjuna", "Medium wide", "Drums", "", "Bhishma's fall setup")
s(2.5, A5, "new", "Dusk: Bhishma lies on a bed of arrows above the ground, silhouette against an orange sky, eyes open.", "bhishma", "Locked wide", "Wind, choir", "", "Sharashayya easter egg")
s(1.5, A5, "new", "Overhead: the Chakravyuha, a spiral of chariots closing like a lotus around one small chariot.", "abhimanyu", "Top-down, slow rotate", "Drums", "", "Chakravyuha")
s(1.5, A5, "new", "Abhimanyu, armour broken, lifts a chariot wheel as a shield, surrounded by warriors.", "abhimanyu", "Low angle hero", "Roar", "", "last stand")
s(0.5, A5, "impact", "White impact frame.", "", "", "Hit", "", "impact frame")
s(1.5, A5, "new", "Night battle: Ghatotkacha, a giant, roars under a blood-red sky lit by thousands of torches.", "ghatotkacha", "Extreme low angle", "Roar", "", "night battle")
s(1.2, A5, "new", "Karna hurls the Vasavi Shakti spear; it blazes like a falling star.", "karna", "Medium, whip pan", "Shriek", "", "Vasavi Shakti")
s(0.5, A5, "impact", "Gold impact frame.", "", "", "Hit", "", "impact frame")
s(1.5, A5, "new", "Drona sits down on his chariot, lays down his bow, eyes closed, in a column of light.", "drona", "Locked medium", "Silence beat", "", "Drona's end, no gore")
s(1.2, A5, "new", "Night: Ashwatthama's forehead gem glows in torchlight, eyes full of rage.", "ashvatthama", "Extreme close-up", "Low drone", "", "Mani easter egg")
s(1.0, A5, "new", "Bhima and Duryodhana's maces clash at the lake shore, sparks bursting.", "bhima,duryodhana", "Medium, push", "Metal crash", "", "mace duel")
s(0.8, A5, "A01", "Blue lightning arrowhead meets gold sun-fire arrowhead.", "", "ECU", "Crack", "", "reuse")
s(0.6, A5, "A06", "Karna's seven-arrow fan.", "karna", "", "Whistles", "", "reuse")
s(0.6, A5, "A12", "Snake arrow splits the sky.", "", "", "Shriek", "", "reuse")
s(0.5, A5, "A11", "Meteors fall from a red sky.", "karna", "", "Thunder", "", "reuse")
s(0.5, A5, "A14", "Arjuna's crown is struck off.", "arjuna", "", "Ring", "", "reuse")
s(0.5, A5, "A07", "Arrows split arrows.", "arjuna", "", "Clicks", "", "reuse")
s(2.5, A5, "vid:A16_draft_v2.mp4", "THE SILENCE: Karna's wheel sinks into the earth, slow motion.", "karna", "Low wide", "Total silence, one heartbeat", "", "silence drop")
s(2.0, A5, "A09", "Silence: Arjuna's eyes.", "arjuna", "ECU", "Silence", "", "silence drop")
# ---- Act 6: the fall of the sun
s(2.5, A6, "A17", "Karna raises his palm: wait.", "karna,arjuna,krishna", "OTS", "Karna: Partha, wait.", "", "reuse")
s(3.5, A6, "A19", "Arjuna draws the Anjalika; rings of lightning ripple from Gandiva.", "arjuna", "Push", "Rising tone", "", "reuse")
s(0.3, A6, "impact", "2-frame white and gold impact.", "", "", "Thunder crack", "", "impact frame")
s(3.2, A6, "A20", "Karna's silhouette as the sun goes dark.", "karna", "Locked wide", "Nothing", "", "reuse")
s(3.5, A6, "A21", "A column of light rises and enters the sun.", "", "Crane up", "Low choir", "", "reuse")
s(4.0, A6, "new", "Dusk on the battlefield: Kunti kneels and cradles Karna's head in her lap, his face peaceful, golden light on both (no wound shown).", "kunti,karna", "Locked medium, slow push", "Choir, wind", "", "serial tragedy beat")
s(3.5, A6, "new", "Night: Gandhari lifts her blindfold and looks over a field of a thousand lamps on the empty battlefield.", "gandhari", "Close-up then reveal", "Silence", "", "aftermath")
s(3.5, A6, "new", "Dawn: Krishna alone on the empty field, flute in hand, a faint sad smile, the sun rising behind him.", "krishna", "Wide, locked", "Bansuri", "Dharma always returns.", "ritual rhyme closes")
# ---- Act 7: title and button
s(0.5, A7, "black", "Black on a drum hit.", "", "", "Drum", "", "")
s(3.5, A7, "new", "Button close-up: Arjuna draws the string to his cheek, a burning arrow flaring past his face, eyes locked on the lens.", "arjuna", "Static, slow push", "String creak, fire", "", "Eternal War button")
s(0.3, A7, "impact", "White flash.", "", "", "Hit", "", "impact frame")
s(7.0, A7, "card:MAHABHARATA", "Title: MAHABHARATA, gold with embers over the Sri Yantra.", "", "", "Full choir, final drum", "", "title")
s(5.0, A7, "card:THE SERIES|COMING SOON", "Card.", "", "", "Flute tail", "", "")
s(7.8, A7, "card:SUBSCRIBE", "End card.", "", "", "Hard stop", "", "")

t = 0.0
for i, x in enumerate(SHOTS):
    x["id"] = f"TR{i+1:03d}"; x["t0"] = round(t, 3); t += x["dur"]; x["t1"] = round(t, 3)
TOTAL = round(t, 3)

if __name__ == "__main__":
    json.dump({"title": "Mahabharat 3-minute trailer v1", "duration": TOTAL, "fps": 24, "shots": SHOTS},
              open(os.path.join(H, "storyboard.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    with open(os.path.join(H, "storyboard.md"), "w", encoding="utf-8") as f:
        f.write(f"# Mahabharat 3-minute trailer: storyboard v1\n\nTotal {TOTAL:.1f} s, {len(SHOTS)} shots, "
                f"{sum(1 for x in SHOTS if x['src']=='new')} new concept frames.\n\n")
        f.write("| Shot | In | Dur | Act | Frame | What we see | Characters | Camera | Sound / VO | Tags |\n|---|---|---|---|---|---|---|---|---|---|\n")
        for x in SHOTS:
            m, sec = divmod(x["t0"], 60)
            snd = x["sound"] + (f'; VO: "{x["vo"]}"' if x["vo"] else "")
            f.write(f"| {x['id']} | {int(m)}:{sec:04.1f} | {x['dur']} | {x['act']} | {x['src']} | {x['shot']} | {x['chars']} | {x['cam']} | {snd} | {x['tags']} |\n")
    print(len(SHOTS), "shots", TOTAL, "s")
