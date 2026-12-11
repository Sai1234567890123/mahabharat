# Canon warnings: myths the series must not show as canon

Status: **draft register (Claude, 2026-12-11)**. **sai sign-off pending**; nothing in this file is approved yet.

One list of the popular TV, film, calendar-art, folk and later-text versions that viewers expect, checked against our
only canon source, Ganguli's translation in `mahabharat-research/source/Bxx-*.txt`. Each row says what Ganguli actually
has, with line numbers in that file (`B01 12371-12375` means `B01-adi.txt`, lines 12371 to 12375), and where the myth
would get into our work.

## How to use this file

- **Before writing or reviewing a shot, a prompt, a subtitle or a passport,** search this file for the character or
  event. If a row matches, the myth stays out of the frame, the dialogue and the VO, unless the "Status" column records
  a logged decision to stage it as `dramatised`, `changed` or `added`.
- **Line numbers** come from the episode canon checks, the passports and the lead's notes. The lead's numbers were
  re-read with `sed -n` for this file. If a citation looks off, re-read it with `sed -n 'START,ENDp'` on the Bxx file
  before changing anything.
- **Verdicts in the source checks** keep their usual meaning: **canon** (as Ganguli has it), **dramatised** (staged
  more fully than the text, nothing contradicted), **added** (ours, not in Ganguli), **changed** (contradicts the text
  on purpose, and logged).
- **Status column:** **Kept out** = our specs already avoid it. **Fix owed** = a spec, plate or prompt still carries it
  and someone must change that file. **Open** = waits for sai. **Logged staging** = we knowingly show something other
  than Ganguli and the episode's canon check says so.
- **Not in Ganguli** means a search of our corpus found nothing; it does not prove the story is absent from every
  manuscript. Our rule is still: not in Ganguli, not canon for us.
- **Gore rule:** rows state only the fact; the bible's no-gore rule decides staging.
- **Sources merged:** every `studio/episodes/*/canon_check.md` (incl. `s1e01_the_scribe/sc02` and `sc03`, and
  `ep01_arjuna_vs_karna`), the canon-warning sections of `studio/cast/*/passport.md`,
  `studio/cast/canon_notes_2026-11-20.md`, and the lead's notes. None of those files was edited.
- The last section, **Corrections to repo data**, lists errors in our own files (not myths).

---

## Season 1: Adi Parva (S1E01-S1E05)

| Myth | What Ganguli says | Lines | Where it matters | Status in our specs |
|---|---|---|---|---|
| Ganesha breaks his tusk to keep writing. | Ganesha writes for Vyasa on his own condition; no tusk is broken. | B01 461-483 | S1E01 scene 04; `ganesha` passport | Shown on purpose, always labelled **added** (S1E01 canon check); never present it as Ganguli. |
| "Ganesha as scribe is not in the Mahabharata" (viewers who know the critical edition). | The Ganesha passage is in the vulgate Ganguli translated. | B01 461-483 | S1E01 scenes 03-05 | Canon for us; answer from Ganguli. |
| Dushmanta's ring, Durvasa's curse and the king's true forgetting. | Kalidasa's play. Ganguli's king remembers and denies her on purpose so heaven will prove her. | B01 9080, 9297-9300, 9313-9317 | S1E01 sc03 V21-V33; `dushmanta`, `shakuntala`, `durvasa` passports | Kept out (no ring on any finger). |
| The fisherman finds the lost ring in a fish. | Kalidasa only; no ring exists in Ganguli. | (absent) | S1E01 sc03 | Kept out. |
| The boy Bharata opens a lion's jaws to count its teeth. | Kalidasa, Act VII. He binds lions, tigers and elephants to trees and rides them. | B01 9048-9051 | S1E01 sc03 V17; `bharata_boy` passport | Kept out (removed from the first draft). |
| The king chases a deer into the hermitage and ascetics stop his shot. | Kalidasa, Act I. The hunt ends before he crosses the desert; he enters the asylum on foot. | B01 8607-8611, 8686-8697 | S1E01 sc02 H04-H08 | Kept out. |
| Shakuntala's friends Anasuya and Priyamvada, and the bee. | Kalidasa. She is alone and answers his call from Kanwa's abode. | B01 8756-8764 | S1E01 sc02 H10 | Kept out. |
| Kanwa is away on pilgrimage (Somatirtha). | He has gone to fetch fruit and is due back at once. | B01 8771-8773 | S1E01 sc02 H11 | Kept out. |
| The king spies on the maiden from hiding. | He calls out "What ho, who is here?" and is received as a guest. | B01 8755-8767 | S1E01 sc02 H09-H10 | Kept out. |
| Menaka's seduction of Viswamitra as a love scene. | Two sentences from invitation to daughter; the wind "robbed her of her garments". | B01 8879-8880, 8888-8892 | S1E01 sc03 V03-V05; `menaka` passport | Logged staging: chaste, painted, **dramatised**. |
| Shakuntala's tearful farewell with her friends and the deer that will not let her go. | Kalidasa, Act IV. Kanwa's disciples escort her and go back. | B01 9058-9070 | S1E01 sc03 V19-V21 | Kept out. |
| Bhishma vows to serve and protect the throne of Hastinapura for life. | Two vows only: the throne for Satyavati's son, then lifelong celibacy. His later service is care, not oath. | B01 12371-12375, 12391-12398 | S1E02; `bhishma`, `devavrata` passports | Kept out. |
| The fisher chief is named Dasharaj (Dashraj). | Never named: "the chief of the fishermen". | B01 12275, 12280-12281, 12345-12346 | S1E02; `devavrata`, `satyavati` passports | Kept out. |
| Satyavati herself demands the throne for her sons. | Her father sets the condition; she speaks one line, about ferrying travellers. | B01 12292-12298, 12350-12365 | S1E02; `satyavati`, `shantanu` passports | Kept out. |
| The vow is spoken on the Ganga bank before Ganga. | In the fisher chief's court, before the assembled elder chiefs. | B01 12345-12348, 12393-12396 | S1E02; `bhishma`, `devavrata` passports | Kept out. |
| Death at will granted by Ganga, the gods or Parashurama. | Santanu grants it in court after the vow; Bhishma recalls it on the bed of arrows. | B01 12417-12420; B06 16724-16726 | S1E02, S5E18 | Kept out. |
| Devavrata builds a dam (wall) of arrows across the Ganga. | He "checked the flow of the river" with a celestial weapon; no dam described. | B01 12222-12224 | S1E02 | Logged staging: light-bound barrier, **dramatised**. |
| Ganga takes him to heaven where Parashurama, Brihaspati and Shukra teach him in person. | Ganga says what he learned (Vasishtha, the lore of Usanas and Brihaspati, Rama's weapons); no heavenly schooling shown. | B01 12246-12253 | S1E02 | Kept out. |
| Bhishma is the Vasu Prabhasa. | The Vasu who stole the cow and must stay on earth is Dyu. | B01 12075, 12091, 12121-12126 | S1E02; `vasishtha` passport | Kept out. |
| Santanu falls for "Matsyagandha", the girl who smells of fish. | A sweet scent from an unknown direction draws him; the fish smell was before Parashara's boon. | B01 12269-12273, 7476 | S1E02; `satyavati` passport | Kept out. |
| Thunder, lightning and earthquake as the vow is spoken. | Flowers rain and voices cry "This one is Bhishma". | B01 12404-12406 | S1E02 | Kept out (flowers and sky choir). |
| Ganga rides her makara. | Not in these chapters; she takes human form and rises from the water. | B01 11885-11887, 12237-12241 | S1E02; `ganga` passport | Kept out. |
| Ganga's drowning of the sons was only a dream (softened retellings). | She throws seven newborns into the river and Santanu stays silent. | B01 12000-12003 | S1E02; `shantanu`, `ganga` passports | Canon; staged as a cloth bundle at the frame edge, no child in the water. |
| Kashi did not invite Hastinapura, so Bhishma came to avenge the insult. | Bhishma heard of the self-choice and went at his mother's command; no insult. | B01 12475-12480 | S1E03 | Kept out. |
| Amba's beloved is Shalya of Madra (from the spelling "Salya"). | "The king of Saubha", "the ruler of the Salwas"; tagged `@salwa`, never `@shalya`. | B01 12597; B05 20685, 20726 | S1E03; `amba` passport | Kept out. |
| Amba garlanded Salwa at the self-choice. | She had chosen him "at heart"; the ceremony never reached the choosing. | B01 12596-12599 | S1E03; `amba` passport | Kept out. |
| Amba demands in Hastinapura that Bhishma marry her. | In the Adi Parva she only asks to be released and is let go. | B01 12594-12605 | S1E03 | Kept out. |
| Amba's garland of ever-fresh lotuses (Kartikeya's gift) on Drupada's gate. | No garland; Shiva promises she will slay Bhishma, then she enters a pyre. | B05 22248-22274 | S1E03, S5E18; `amba`, `shikhandi` passports | Kept out. |
| Vyasa curses Ambika and Ambalika for their fear. | He states consequences ("shall be blind", "shall be pale"); no curse. | B01 13020-13021, 13035-13038 | S1E03; `ambalika` passport | Kept out. |
| Vyasa at the niyoga is a serene white-bearded sage. | "Dark visage, his matted locks of copper hue, blazing eyes, his grim beard." | B01 13010-13013 | S1E03 shots; `vyasa` passport (age variant) | Kept out (see Corrections). |
| Ambalika sends the maid. | Ambika, the eldest, sends her maid in her own ornaments. | B01 13050-13056 | S1E03; `ambika`, `ambalika` passports | Kept out. |
| Mandavya pierced a dragonfly or locust with a thorn. | "A little insect ... on a blade of grass". | B01 13161-13162 | S1E03 | Kept out. |
| Vichitravirya is sickly all his life. | He falls ill with phthisis in the prime of youth, after years of marriage. | B01 12618 | S1E03; `vichitravirya` passport | Kept out. |
| Parashara and Satyavati staged as a seduction. | A dialogue, her conditions, and a fog. | B01 7478-7518 | S1E03 E03-10-02; `parashara`, `satyavati` passports | Kept out (fog only, **dramatised**). |
| Gandhari binds her eyes in anger or protest, or tears her veil into a blindfold before the Kuru court. | In Gandhara, on hearing the news, "from love and respect for her future husband". | B01 13286-13293 | S1E04; `gandhari` passport | Kept out. |
| Shakuni's family imprisoned and starved by the Kurus, and his revenge vow at the wedding. | Suvala consents; Shakuni gives his sister away, is honoured and goes home. No prison, no vow. | B01 13286-13297 | S1E04, S3E10; `shakuni`, `gandhari` passports | Kept out. |
| Kunti sets Karna afloat alone on the Ganga at Hastinapura. | With her nurse, at night, in a waxed wicker box on the river Aswa; it drifts via Charmanwati and Yamuna to the Ganga and Champa. | B03 32317-32322, 32358-32368 | S1E04; `kunti`, `adhiratha` passports | Kept out. |
| Adhiratha finds the basket. | Radha sees it and has it brought in; Adhiratha opens it. | B03 32385-32392 | S1E04; `radha_suta` passport | Kept out. |
| Karna's conception as a seduction or touch; Surya's seven-horse car lands at Kunti's room. | Surya appears in person by yoga and enters her "by virtue of Yoga power", not in the flesh. | B03 32150-32152, 32294-32297 | S1E04; `surya` passport | Kept out. |
| Surya gives Karna the armour later as a gift. | Karna is born wearing the mail and ear-rings. | B01 13359-13360 | S1E04; `surya`, `kunti` passports | Kept out. |
| Durvasa tests or tricks Kunti. | He gives the mantra foreseeing Pandu's coming distress. | B01 13324-13327 | S1E04; `durvasa` passport | Kept out. |
| Vidura or the Brahmanas tell Dhritarashtra to kill baby Duryodhana. | They tell him to abandon the child. | B01 13680-13688 | S1E04 | Kept out. |
| Gandhari's hundred sons are born from the pots in one moment. | Duryodhana first; the rest and a daughter "within a month". | B01 13657-13658, 13690-13692 | S1E04 | Kept out. |
| Pandu is pale from illness. | Pale because his mother paled at Vyasa's face; "blazing with beauty". | B01 13030-13044 | S1E04; `pandu` passport | Kept out. |
| Pandu shoots an ordinary deer couple. | The sage Kindama and his mate in deer form. | B01 13835-13839, 13902 | S1E04; `pandu` passport | Kept out. |
| Madri as the seductress blamed for Pandu's death. | She resisted and he forced her. | B01 14727-14731, 14756-14758 | S1E04; `madri`, `pandu` passports | Kept out (act never shown). |
| Sahadeva eats a piece of Pandu's body and gains knowledge of the future. | Not in Ganguli; the rishis bring both bodies to Hastinapura, where they are burned. | B01 14810, 14856-14861, 14931 | S1E04 | Kept out. |
| Sahadeva the astrologer who reads the future (or names Duryodhana's battle date). | Not in Ganguli by our search; his gifts are wisdom, eloquence and cattle-lore. | B03 28441-28447; B04 207-217 | `sahadeva` passport (palm-leaf bundle is **added**, sai to choose) | Kept out; no horoscopes. |
| Arjuna sees "only the eye of the bird" (often a parrot). | An artificial bird, a vulture; Arjuna sees only its head and shoots the head off. | B01 15860, 15909-15914 | S1E05; `drona` passport | Kept out (carved wooden vulture, the head). |
| The bird test is part of the public tournament. | A private test after training, before the crocodile and the tournament. | B01 15857-15916 | S1E05 | Kept out. |
| Drona refuses Karna as a pupil, so Karna goes to Parashurama. | Karna is listed among Drona's pupils. | B01 15706-15709 | S1E05 sc04, sc08 | Kept out. |
| Ekalavya's stone idol or shrine of Drona. | "A clay-image of Drona", worshipped and practised before. | B01 15761-15763 | S1E05; `ekalavya`, `drona` passports | Kept out (unfired clay, forest clearing). |
| Ekalavya's arrows sealed the dog's mouth without hurting it. | Seven arrows into its mouth; "pierced". | B01 15781-15783 | S1E05 E05-06-02; `ekalavya` passport | Kept out (silhouette; we do not claim it was unhurt). |
| Ekalavya bitter or weeping at the thumb. | He gives it "with a cheerful face and an unafflicted heart". | B01 15827-15830 | S1E05 E05-07-03 | Kept out (cut away, no wound). |
| Arjuna or Drona killed Ekalavya. | Krishna says "he was slain by me". | B07 24209-24213 | `ekalavya` passport | Not staged. |
| Drona lifts the ball from the well with a chain of arrows. | A chain of charmed grass blades; the ring comes up on an arrow. | B01 15543-15547, 15558-15560 | S1E05 | Kept out. |
| Drupada's guards throw Drona out. | Words only: Drupada's speech. | B01 15455-15475 | S1E05; `drupada` passport | Kept out. |
| Boy Drupada promised "half my kingdom". | He promised the kingdom and all his wealth; the half is Drona's later settlement. | B01 15588-15591, 16486-16491 | S1E05; `drupada` passport | Kept out. |
| Drona himself asks Karna's caste; "sutaputra" from Drona or the crowd. | Kripa asks his lineage by duel rules; the charioteer's-son insult is Bhima's. | B01 16213-16220, 16267-16272 | S1E05; `kripa` passport | Kept out. |
| Karna and Arjuna fight a duel at the tournament. | No duel: lineage question, crowning, Adhiratha, sunset. | B01 16213-16243, 16301-16304 | S1E05 | Kept out. |
| Adhiratha forbids Karna to fight, with speeches. | The bow put down, covered feet and an embrace; then Bhima's insult. | B01 16259-16264 | S1E05; `adhiratha` passport | Kept out. |
| Drupada is tied and dragged behind a chariot to Drona. | Arjuna seizes him on his own car; the princes offer him to Drona. | B01 16453-16458, 16474-16476 | S1E05 | Kept out. |
| Drona takes all of Drupada's kingdom. | Drona keeps the north of the Bhagirathi, returns the south and asks friendship. | B01 16486-16491, 16503-16509 | S1E05; `drupada` passport | Kept out. |
| Only Arjuna attacks Panchala. | The Kauravas with Karna attack first and are routed; then the Pandavas. | B01 16334-16380 | S1E05 | Kept out. |
| Kripa born of a pot or river reeds. | Born of "a clump of heath". | B01 15288-15290 | `kripa` passport | Kept out. |
| Kripi with long hair. | "Short hair". | B01 15599 | `kripi` passport | Kept out. |

## Season 2: Adi Parva (S2E06-S2E08)

| Myth | What Ganguli says | Lines | Where it matters | Status in our specs |
|---|---|---|---|---|
| Purochana sets the lac house on fire and the Pandavas barely escape his torch. | Bhima sets fire where Purochana sleeps, then the door, then all round, and they enter the tunnel. | B01 17443-17449 | S2E06; `purochana` passport | Kept out. |
| Bhima digs the tunnel himself overnight. | A skilled miner sent by Vidura digs it; the brothers hunt by day as cover. | B01 17373-17406 | S2E06 | Kept out. |
| Vidura warns Yudhishthira openly, by letter, or with a pun on "lac". | Vidura speaks in the Mlechchha tongue, understood only by Yudhishthira. | B01 17226-17232, 17264-17267 | S2E06 | Kept out. |
| Karna had no part in the lac-house plot. | Shakuni, Duryodhana, Duhshasana and Karna plot together. | B01 16902-16903, 17015-17016 | S2E06 | Kept out. |
| Shakuni alone designs the lac house. | Duryodhana gives Purochana the plan, materials and orders himself. | B01 17129-17164 | S2E06 | Kept out. |
| Dhritarashtra is an innocent old man in the plot. | He wavers but agrees; his councillors praise Varanavata on his instruction. | B01 17020-17030, 17082-17088 | S2E06 | Kept out (doubt and tears shown too). |
| The Pandavas lure the Nishada woman and her five sons to die in their place. | They come "as though impelled by fate", in search of food, and lie down drunk. | B01 17437-17442 | S2E06 | Kept out. |
| A single boatman rows them across in a dinghy. | A boat with "engines and flags", built by trusted artificers. | B01 17491-17494 | S2E06 | Kept out (large timber boat, nothing mechanical). |
| Bhima kills Hidimba or Vaka with his mace. | Bare-handed; Vaka after a fight with uprooted trees. | B01 18002-18024, 18736-18752 | S2E06 sc15; `hidimba` passport | Kept out. |
| Ghatotkacha is born a baby and grows up over years. | He becomes a youth within the hour of his birth. | B01 18129-18132 | S2E06; `ghatotkacha` passport | Kept out. |
| Hidimbi takes Bhima away for good, or he abandons a pregnant wife. | Days with her, back by nightfall, until a son is born; she leaves by her own choice. | B01 18092-18104, 18144-18146 | S2E06; `hidimbi` passport | Kept out. |
| Hidimbi as the goddess Hidimba of Manali. | Later regional tradition; in Ganguli a forest Rakshasi. | (absent) | `hidimbi` passport | Kept out. |
| The swayamvara target is a revolving fish, shot by looking at its reflection in water or oil. | A mark above a machine in the sky, shot through the machine's opening; it falls to the ground. | B01 20641-20644, 20707-20709, 20908-20910 | S2E07 | Kept out; see Corrections (PLAN-040). |
| Karna is humiliated at length: Draupadi's taunting speech, "sutaputra" with contempt, the crowd laughing, Karna barred. | One line: "I will not select a Suta for my lord." Karna laughs in vexation, looks at the Sun and throws the bow aside. | B01 20837-20839 | S2E07; `draupadi` passport | Kept out. |
| Draupadi never refuses Karna (critical-edition reading). | The one line is in Ganguli, our source. | B01 20837-20839 | S2E07; `draupadi` passport | Canon; keep the one line. |
| Karna fails to string the bow, or misses by a hair. | He strings it quickly and sets the arrows; he never shoots. | B01 20832-20837 | S2E07 | Kept out. |
| Kunti says "share it equally" while looking at them. | "Enjoy ye all (what ye have obtained)", without seeing them; "Oh, what have I said?" | B01 21140-21142 | S2E07 | Kept out. |
| Draupadi angrily refuses five husbands, or is forced in a scene. | She looks at them all; Drupada and Dhrishtadyumna object; Vyasa settles it privately. | B01 21176-21178, 21528-21597, 21633-21638 | S2E07 | Kept out. |
| Krishna fights the kings or uses his discus at the swayamvara. | He watches, names the Pandavas, and ends the brawl with words. | B01 21099-21103 | S2E07 | Kept out. |
| Arjuna defeats Karna in a decisive duel at Kampilya. | An even fight; Karna withdraws thinking "Brahma energy" invincible. | B01 21039-21070 | S2E07 | Kept out. |
| Draupadi's past life named Nalayani or Indrasena. | An unnamed Rishi's daughter. | B01 19177-19194, 21804-21814 | S2E07 | Kept out (not named). |
| Drupada's sacrifice was to get Draupadi. | He sought a son to slay Drona; the daughter rose too, unasked. | B01 19066-19092 | `drupada` passport | Kept out. |
| Draupadi's sandals at the door signal that a husband is with her. | No sandals; the weapons happen to be where Yudhishthira sits with her, and Arjuna chooses to go in. | B01 23069-23073, 23085-23086 | S2E08 | Kept out. |
| The rule is a rotation: one year with each husband. | Only: a brother who sees another with her goes to the forest for twelve years. | B01 23020-23023 | S2E08 | Kept out. |
| Arjuna wins Subhadra disguised as an ascetic lodged by Balarama. | He comes openly as Krishna's guest; Krishna proposes carrying her off. | B01 23469-23497, 23545-23574 | S2E08 | Kept out. |
| Subhadra drives the chariot in the abduction. | Arjuna "forcibly took her into his car" and drove. | B01 23600-23604 | S2E08; `subhadra` passport | Kept out (Arjuna at the reins). |
| Balarama had promised Subhadra to Duryodhana. | Not in these chapters; his anger is the insult to Vrishni hospitality. | B01 23628-23653 | S2E08; `balarama`, `subhadra` passports | Kept out. |
| Chitrangada as a warrior princess raised as a man (Tagore's "Chitra"). | Arjuna sees her in her father's palace; the only condition is that her son carries on the line. | B01 23289-23311 | S2E08 | Kept out. |
| Indraprastha built by Viswakarman or by Maya. | Built by the Pandavas with Krishna, on ground chosen with Vyasa. | B01 22559-22586 | S2E08 | Kept out. |
| Indraprastha built on the burnt Khandava forest. | The city comes first; the forest burns years later on a summer outing. | B01 22556-22586, 23903-23988 | S2E08; `BIBLE.md` line 52 | Kept out in S2E08; **fix owed** in the bible (see Corrections). |
| Krishna receives the Sudarshana at Khandava (or from Parashurama). | Agni gives an unnamed "discus with an iron pole attached to a hole in the centre". | B01 24250-24259 | S2E08; `agni` passport | Kept out (not named on screen). |
| Hanuman sits on Arjuna's banner from Khandava onward, or because of a wager with Arjuna at Rameshwaram. | The Khandava car's banner is "a celestial ape"; Hanuman promises the flagstaff to Bhima in the Vana Parva. | B01 24235-24237; B03 16310-16316 | S2E08, S4E13; `hanuman` passport | Kept out (banner ape is not `@hanuman`). |
| Takshaka escapes Khandava and so later kills Parikshit. | Takshaka was away at Kurukshetra; Parikshit's death comes from Sringin's curse. | B01 24365-24366, 24507-24509, 5458-5462 | S2E08 | Kept out. |
| Krishna and Arjuna (or Agni) let the animals flee to safety. | The text says the reverse. | B01 24297-24303, 24527-24529 | S2E08; `agni` passport | Kept out; neither outcome shown. |
| The Khandava fire burns one night. | "Five and ten days". | B01 24572, 25081-25082 | S2E08 | Kept out. |
| Indra is a jealous coward who hides from the fire. | He fights with all the gods, is "exceedingly gratified" by Arjuna, and gives boons. | B01 24420-24520, 24449-24450 | S2E08; `indra` passport | Kept out. |
| Varuna gives Arjuna the conch Devadatta at Khandava. | Khandava gifts are bow, quivers and car; Devadatta comes later, from Maya's lake. | B01 24214-24237; B02 248-249 | S2E08 E08-12; `varuna` passport | Kept out. |
| Agni with two heads and seven tongues, riding a ram. | A tall Brahmana with one face; the seven flames ring the forest. | B01 23946-23951, 24278 | S2E08; `agni` passport | Kept out. |

## Season 3: Sabha Parva (S3E09-S3E10)

| Myth | What Ganguli says | Lines | Where it matters | Status in our specs |
|---|---|---|---|---|
| Draupadi taunts Duryodhana in Maya's hall: "the son of a blind man is blind". | No such words anywhere in Ganguli. The narrator has Bhima, Arjuna, the twins and the servants laugh; only Duryodhana's later complaint says Draupadi and other women joined the laughter, wordless. | B02 4585-4593, 5004-5005 | S3E09, S3E10 flashback, S2E07; `draupadi`, `maya`, `duryodhana` passports | Kept out; any Draupadi laughter plays as Duryodhana's claim in his voice. |
| Maya's hall appears by magic overnight. | Fourteen months of work with materials from lake Vindu. | B02 271-279, 316-317 | S3E09 sc02 | Kept out (time-lapse reads as months). |
| Bhima and Jarasandha fight with maces. | "With their bare arms as their only weapons". | B02 2502-2503, 2517 | S3E09 | Kept out. |
| Krishna signals Bhima by tearing a blade of grass, and Jarasandha's halves rejoin until then. | No signal and no rejoining: Bhima whirls him a hundred times and breaks him across his knee, once. | B02 2564-2568, 2587-2594 | S3E09 E09-08-03; `jarasandha` passport | Kept out (shadows on a wall). |
| The fight lasts twenty-seven or twenty-eight days. | From the first lunar day of Kartika to the thirteenth; he tires on the night of the fourteenth. | B02 2558-2562 | S3E09 | Kept out. |
| Krishna counts Shishupala's insults aloud to a hundred. | The boon is to pardon a hundred; at the end only "That number ... hath become full". | B02 4183-4184, 4363-4364 | S3E09; `shishupala` passport | Kept out (no count, no text in frame). |
| The discus cuts Krishna's finger, Draupadi binds it with her sari, and the endless cloth is his repayment. | No wound at Shishupala's death; the cloth comes in answer to her prayer, "owing to the protection of Dharma". | B02 4357-4376, 6674-6694 | S3E09 sc13, S3E10; `shishupala`, `draupadi` passports | Kept out. |
| Shishupala's grievance told as the full Rukmini elopement. | Only Krishna's line that Shishupala desired Rukmini and did not get her, and the reply. | B02 4338-4340, 4347-4351 | S3E09 | Kept out. |
| Shakuni's dice are carved from his father's bones and obey him. | No bones, no magic: "an adept at dice", playing by "foul means". | B02 4723-4728, 4745-4749, 5574-5575, 6111, 6123 | S3E10; `shakuni` passport | Kept out (dice never glow). |
| Shakuni limps. | Not in Ganguli by our search. | (absent) | `shakuni` passport | Kept out. |
| Yudhishthira plays out of greed. | His vow never to refuse a challenge, and the old king's command. | B02 5589-5590, 5722-5723, 7373-7377 | S3E10 | Kept out. |
| Krishna appears in the hall, or sends the sari from his hand or discus. | Krishna is moved, leaves his seat and "arrived there on foot"; Dharma, "remaining unseen", covers her. Nobody in the hall sees Krishna. | B02 6685-6694 | S3E10; `draupadi` passport | Kept out ("arrived on foot" left unstaged, **open** for sai). |
| Draupadi holds her sari to the last, then raises both arms to Krishna. | She cries out "covering her face". | B02 6683-6684 | S3E10 | Kept out (hands over her face). |
| Draupadi vows to leave her hair unbound until she washes it in Duhshasana's blood. | Not in the Sabha Parva. She leaves with dishevelled hair as a sign read by Vidura; the blood vow is Bhima's. | B02 7708-7710, 7820, 7853-7858; Bhima 6705-6711 | S3E10, S5E16; `draupadi` passport | Kept out; loose exile hair is **dramatised**, no vow. |
| Duryodhana orders Draupadi to sit on his thigh. | He bares his left thigh and shows it to her, wordless. | B02 6998-7001 | S3E10 | Kept out. |
| Karna calls Draupadi a prostitute. | He calls her "an unchaste woman" for having many husbands. Keep his words; do not make them worse. | B02 6657-6662, 6966-6970 | S3E10 | Kept out. |

## Season 4: Vana and Virata Parvas (S4E11-S4E15)

| Myth | What Ganguli says | Lines | Where it matters | Status in our specs |
|---|---|---|---|---|
| Krishna blesses Arjuna at the door before the penance. | "Krishna" here is Draupadi (Krishnaa); Vasudeva is not at Kamyaka. | B03 4057, 4088 | S4E11 sc03 | Kept out (no Krishna cast). |
| Arjuna does his penance standing on one leg. | Arms raised, leaning on nothing, on the tips of his toes. | B03 4222-4224 | S4E11 E11-06-03 | Kept out in shots; **fix owed** in NB3 world prompt W1. |
| Indra sends Apsaras and Gandharvas to break the penance (Bharavi). | No temptation: Indra tests him himself and approves; only the Rishis go to Shiva. | B03 4105-4147, 4226-4235 | S4E11; `indra` passport | Kept out (Apsaras only far off in Amaravati). |
| Duryodhana sent the demon Muka. | Muka comes in boar form on his own; no sender named. | B03 4268-4269 | S4E11 | Kept out. |
| One arrow (Shiva's or Arjuna's) hit the boar first. | Both "fell at the same instant of time". | B03 4282-4283 | S4E11 E11-08-04; `kirata_shiva` passport | Kept out. |
| Arjuna wins against Shiva, or they fight to a draw. | Arjuna is beaten senseless and "looked like one that was dead". | B03 4386-4392 | S4E11 sc11; `kirata_shiva`, `shiva` passports | Kept out. |
| Arjuna wounds or marks Shiva. | The god "stood unwounded, immovable like a hill"; the sword breaks on his crown. | B03 4334-4335, 4369-4370 | S4E11; `kirata_shiva` passport | Kept out. |
| Arjuna worships a sand or clay linga. | "A clay image of that deity". | B03 4396 | S4E11 E11-12-02 | Kept out (small seated clay figure; **open** question 4). |
| Parvati (Uma) speaks, pleads, stops the fight or reveals the Kirata. | Present as a Kirata woman and at the reveal, silent. | B03 4260-4261, 4418-4419, 4535 | S4E11; `uma` passport | Kept out. |
| Indra hands Arjuna the thunderbolt on the mountain. | On the mountain Indra only promises; the weapons are given in Amaravati. | B03 4660-4663, 4890 onward | S4E11 | Kept out (no vajra handover). |
| The swan carries a letter or portrait between Nala and Damayanti. | The swan speaks in human speech; she answers in words. | B03 5782-5793 | S4E12 | Kept out. |
| Shani (Saturn) caused Nala's misfortune. | Kali, helped by Dvapara who enters the dice. | B03 6146-6149, 6167-6169 | S4E12; `kali` passport | Kept out. |
| The messenger swans steal Nala's cloth. | The golden birds that take it are the dice themselves. | B03 6281-6290 | S4E12 | Kept out. |
| Saraswati or a herald describes each suitor at Damayanti's self-choice. | Sriharsha's Naishadhiya. Damayanti prays by her truth and the gods show their marks. | B03 6040-6062 | S4E12 | Kept out. |
| Nala tears the sari by hand and leaves her under a tree with the cloth on a branch. | A travellers' shed, a sword lying near it, and she keeps her half. | B03 6340-6388 | S4E12; `nala`, `damayanti` passports | Kept out in shots; **fix owed** in the NSD world plate W5. |
| Damayanti washes feet as a maid in Chedi. | She refuses exactly that; she is Sunanda's Sairindhri. | B03 6956-6957, 6972-6975 | S4E12 | Kept out. |
| Damayanti burns the hunter to ashes. | Her curse fells him "like a tree consumed by fire" (a simile). | B03 6489-6491 | S4E12 | Logged staging: ash drift is **dramatised**. |
| Karkotaka's bite is a curse that turns Nala dark or ugly. | The bite is help and disguise; the venom torments Kali. No colour named. | B03 7008-7020 | S4E12; `nala`, `karkotaka` passports | Kept out (skin unchanged). |
| Bahuka is a dwarf or hunchback. | "Unsightly" with "short arms". | B03 7326-7327 | S4E12; `nala_bahuka` passport | Kept out (full height, **open** question 2). |
| Bahuka is only a cook. | Superintendent of Rituparna's horses who also cooks. | B03 7047-7058 | S4E12; `nala`, `nala_bahuka` passports | Kept out. |
| King Bhima of Vidarbha arranges the second self-choice. | Damayanti's own ruse, with her mother, hidden from her father. | B03 7348-7375 | S4E12 | Kept out. |
| Cooked fish come back to life and so Damayanti knows Nala. | She tastes meat he cooked and knows him. | B03 7793-7803 | S4E12 | Kept out. |
| The story's moral is Shani worship or a vrata. | Reciting it frees one from Kali. | B03 7545-7547, 8083-8086 | S4E12 | Kept out. |
| Pushkara is Nala's evil cousin. | Nala's brother. | B03 7988, 8032 | `pushkara` passport | Kept out. |
| The children are "Indrasen and Indrasena". | Both are called Indrasena; the split is a later spelling. | B03 6105-6106, 6243-6244 | S4E12 | Kept out (not named). |
| Krishna arranges the Bhima-Hanuman meeting to cure Bhima's pride. | Hanuman acts on his own, knowing Bhima as his brother; Krishna is not in these chapters. | B03 15816-15824 | S4E13 | Kept out. |
| Bhima tries the tail with his mace, or in one great heave. | Left hand first, then both arms, sweat and strain; no mace. | B03 15932-15939 | S4E13; `hanuman` passport | Kept out. |
| Hanuman gives Bhima three hairs (Purushamriga tale). | The gift is the embrace and the banner promise. | B03 16276-16282, 16310-16316 | S4E13; `hanuman` passport | Kept out. |
| The flower is a Brahma Kamal, or Draupadi wants it from vanity. | A Saugandhika lotus brought by the wind, for Yudhishthira and the hermitage. | B03 15227-15241, 16411-16412 | S4E13 | Kept out. |
| Bhima fights Kubera, or Kubera curses him. | The Krodhavasha guards fight; Kubera smiles and lets him take the lotuses. | B03 16440-16486 | S4E13; `kubera` passport | Kept out. |
| Duryodhana sends Jayadratha to carry off Draupadi. | Jayadratha is passing through toward Salwa to marry and sees her by chance. | B03 28004-28009 | S4E13 | Kept out. |
| Jayadratha comes disguised as a holy man. | In royal dress with princes and an army; Kotika walks up openly. | B03 28005-28006, 28029-28031 | S4E13 | Kept out. |
| Draupadi faints, helpless, when seized. | She pushes him down "like a tree severed from its roots", then bows to Dhaumya before mounting. | B03 28257-28262 | S4E13 | Kept out. |
| Draupadi shaves, or orders the shaving of, Jayadratha's head, with a sword or razor. | Bhima does it on his own with a crescent-shaped arrow, leaving five tufts; Draupadi asks for his release. | B03 28638-28640, 28658-28661 | S4E13 | Kept out. |
| Shiva's boon lets Jayadratha stop all five Pandavas, or defeat Arjuna. | "This cannot be": only the four, once, Arjuna excepted as Nara. | B03 28683-28690, 28806-28808 | S4E13, S6E19; `shiva`, `jayadratha` passports | Kept out. |
| Savitri follows Yama into the underworld (Yamaloka). | Yama goes south through the forest; she follows on foot and Satyavan wakes in the same forest. | B03 31268, 31416-31423 | S4E14; `savitri` passport | Kept out. |
| Satyavan dies of a snakebite or a fall. | A headache while splitting wood; he lies down with his head in her lap. | B03 31222-31233 | S4E14; `satyavan`, `savitri` passports | Kept out. |
| Savitri sits under a banyan (Vat Savitri). | A Sala tree at the asylum and a Palasa grove; no banyan in the Savitri chapters. | B03 31068, 31525 | S4E14 | Kept out. |
| Savitri tricks Yama into a boon that forces his hand. | Yama, pleased, offers "some incomparable boon" with no exception. | B03 31382-31397 | S4E14 | Kept out. |
| Savitri wins three boons. | Five. | B03 31630 | S4E14 | Kept out. |
| Indra comes unrecognised and Karna gives without knowing. | Surya warns him in a dream; Karna says he recognises Indra and bargains for the dart. | B03 31729-31737, 32478-32479, 32497-32500 | S4E14 | Kept out. |
| Karna learns here that Kunti is his mother. | Surya keeps the secret from him. | B03 31829-31831 | S4E14 | Kept out. |
| Karna is scarred after giving the mail. | Indra promises his body will not be unsightly. Ganguli does show the cut. | B03 32520-32524, 32535-32541 | S4E14 E14-12-05 | Logged staging: mail lifts off as light, **changed**. |
| The Yaksha's lake is poisoned. | Yudhishthira checks and rules out poison. | B03 32660-32663, 32821-32824 | S4E14 | Kept out. |
| Only Nakula and Sahadeva die at the lake. | All four younger brothers fall. | B03 32656-32730 | S4E14; `yaksha` passport | Kept out. |
| Yudhishthira picks Nakula as the least useful brother. | So that Madri too has a living son. | B03 33134-33138 | S4E14 | Kept out. |
| Draupadi is at the lake. | Only the five brothers go; she stays at Dwaitavana. | B03 32584-32610 | S4E14 | Kept out. |
| Arjuna climbs the Shami tree to hide the weapons. | Nakula climbs and ties them; prince Uttara later brings them down. | B04 481-484, 3591-3597 | S4E15 | Kept out. |
| The weapons are guarded by snakes or wrapped as a magic corpse. | A real corpse is hung so the stench keeps people away. | B04 484-491 | S4E15 | Kept out. |
| The weapons came down on Vijayadashami (origin of the Shami puja). | No festival or date; only Bhishma's count of the years. | B04 3591-3602, 4359-4368 | S4E15 | Kept out. |
| Arjuna is a eunuch "for this year" by Urvashi's curse, explained in Virata. | The curse is in the Vana Parva; in Virata he calls it a vow at his elder brother's behest. | B03 5116-5123; B04 3836-3841 | S4E15 | Kept out (not explained on screen). |
| Bhima waits for Kichaka dressed as a woman in Draupadi's sari. | He sits "disguising himself" and lies on the bed in the dark; no woman's dress. | B04 2053-2054, 2062-2063 | S4E15; `kichaka` passport | Kept out (Bhima in his own clothes). |
| Bhima kills Kichaka with his mace, or Kichaka is a demon. | Bare-handed; Kichaka is a man, a Suta, Virata's commander. | B04 1161-1167, 2089-2142 | S4E15; `kichaka` passport | Kept out. |
| Krishna answers Draupadi's prayer against Kichaka. | She prays to Surya, who sends an invisible Rakshasa. | B04 1353-1357, 1398-1402 | S4E15 | Kept out. |
| The hundred "Upakichakas". | "A hundred and five" Suta kinsmen; the word does not occur. | B04 2269-2274 | S4E15 | Kept out. |
| Draupadi demands the killing from Yudhishthira, or he plans it. | She goes to Bhima alone at night; they plan it in secret. | B04 1517-1528, 1960-1970, 2043-2047 | S4E15 | Kept out. |
| Arjuna (Brihannala) and princess Uttara in love, or he marries her. | She trusted him "as her father"; he takes her as daughter-in-law for Abhimanyu. | B04 6296-6314 | S4E15; `uttara` passport | Kept out. |
| Prince Uttara stays a coward and a joke. | He drives well through the rout and brings the robes. | B04 3557 onward, 4850-4855, 5672-5675 | S4E15; `uttara_kumara` passport | Kept out. |
| Karna holds Arjuna to a draw at the cattle raid. | Karna flees twice, wounded. | B04 4559-4562, 4618-4621, 5241-5246 | S4E15 | Kept out. |
| Arjuna takes the Kurus' clothes himself, Bhishma's included. | Uttara takes them; Bhishma is not stupefied and shoots as they leave. | B04 5666-5682 | S4E15 | Kept out. |
| The Pandavas were found out before the year ended. | Bhishma counts the years: the pledge "exactly fulfilled". | B04 4364-4368 | S4E15 | Kept out. |
| A fish on the Matsya banner. | Virata's standard is gold "resembling the sun or the moon". | B04 2780-2781 | `virata` passport | Kept out (fish on jewellery only). |

## Season 5: Udyoga and Bhishma Parvas (S5E16-S5E18)

| Myth | What Ganguli says | Lines | Where it matters | Status in our specs |
|---|---|---|---|---|
| Krishna refuses Duryodhana's feast first, then goes to Vidura. | Order: the blind king, Vidura's house, Kunti, Duryodhana's palace, then back to Vidura's to eat. | B05 11602-11662, 11958, 12043-12065 | S5E16 | Kept out. |
| Vidura's wife feeds Krishna banana peels and throws away the fruit. | No wife and no bananas: Kunti serves "clean and savoury food"; Krishna first feeds Brahmanas. | B05 12057-12065 | S5E16; `vidura` passport | Kept out. |
| Krishna asks "just five villages" in the hall, and the needle answers that. | The five villages are Yudhishthira's earlier offer through Sanjaya; in the hall Krishna asks for their share. | B05 4328-4330, 12449-12451, 15318-15320 | S5E16 | Kept out (subtitles say "peace", "share"). |
| Duryodhana's men rush Krishna with ropes or chains in the hall. | The seizing is only planned; Satyaki uncovers it; Krishna gives them leave to try. | B05 15669-15730 | S5E16 | Kept out. |
| Vidura breaks his bow in the assembly so he cannot fight. | No bow is broken in B05; he rebukes Duryodhana and leaves with Krishna. | B05 15766-15796, 15895-15897 | S5E16; `vidura` passport | Kept out. |
| Dhritarashtra is given sight for a moment in the court. | Divine sight goes to Drona, Bhishma, Vidura, Sanjaya and the rishis; the kings shut their eyes; Dhritarashtra is not named. | B05 15847-15852 | S5E16 E16-12-04; `dhritarashtra` passport | Kept out (clouded eyes unchanged). |
| The embassy's universal form is the Gita's form (mouths of fire). | Thumb-sized gods, Brahma on the forehead, Rudra on the breast, Arjuna and Balarama from his arms. | B05 15832-15844 | S5E16 L_Vishvarupa set; S5E17 | Kept out (two separate sets). |
| Draupadi shows Krishna her hair loose for thirteen years. | She takes her tresses "though gathered into a braid" in her left hand. | B05 10939-10942 | S5E16; `draupadi` passport | Kept out. |
| Kunti makes Karna promise to loose the Naga weapon only once. | No weapon named: he will not slay four brothers and will fight Arjuna alone. | B05 17461-17468 | S5E16 | Kept out. |
| Karna asks Kunti to call him "son" once, or to keep the secret till he dies. | He rebukes her, grants the pledge, says "Be it so" and they part; the secret is asked of Krishna, for Yudhishthira's sake. | B05 16927-16936, 17427-17482 | S5E16 | Kept out. |
| Kunti meets Karna at the river by chance. | She resolves to go and waits behind him through his prayers. | B05 17314-17330 | S5E16 | Kept out. |
| Time freezes during the Gita: armies frozen, arrows in the air. | No freeze and no stated duration; the missiles had "just commenced"; after it the armies shout and the gods arrive. | B06 3491-3493, 5822-5831 | S5E17 | Kept out (wind, dust and banners keep moving). |
| Hanuman sits on the banner listening to the Gita. | Only "the ape-bannered son of Pandu" and "the one gigantic ape on Arjuna's car"; Hanuman's promise is to roar in battle. Sanjaya hears by Vyasa's favour. | B06 2963-2964, 3491-3492, 5782-5783; B03 16313-16316 | S5E17 | Kept out. |
| Barbarika watches the war (or the Gita) from a hill, his head on a pole. | Not in Ganguli: `grep -i barbarik` finds nothing in `mahabharat-research/source/`. | (absent) | S5E17, S6E20; `ghatotkacha` passport | Kept out. |
| Sanjaya narrates live from a balcony from the first day, or on a magic screen. | He returns from the field after Bhishma's fall and tells the first ten days then; he knows by Vyasa's boon. | B06 885-904, 2287-2299 | S5E17 sc02; `sanjaya` passport | Kept out. |
| Dhritarashtra gets divine sight for the war, or sees the universal form. | He refuses sight; Sanjaya gets the vision. | B06 883-904 | S5E17 | Kept out. |
| Krishna blows his conch first to start the war. | Bhishma's conch is first; the Pandava conches answer. | B06 3475-3482 | S5E17 | Kept out. |
| Krishna smiles as he begins the teaching. | No smile at the start; he smiles later at the brothers. | B06 3635-3636, 5874-5875 | S5E17 | Kept out (no added smile beat). |
| "Gita saar" poster lines ("whatever happened, happened for the good ..."). | Not in the Gita. | B06 3643-3646, 3674-3680 | S5E17 subtitles | Kept out. |
| Everyone sees the cosmos replace the battlefield. | Only Arjuna sees it, with sight Krishna gives; Sanjaya by Vyasa's boon. | B06 4834-4835, 4967-4970 | S5E17 | Kept out. |
| Krishna charges Bhishma lifting a chariot wheel. | Day 3: the discus Sudarsana. Day 9: bare arms and whip. No wheel. | B06 8609-8621, 14786-14787 | S5E18 | Kept out. |
| Krishna takes Draupadi to Bhishma's tent at night for the "never widowed" blessing. | The five brothers and Krishna go unarmed; Draupadi is not there. | B06 14989-14996 | S5E18 | Kept out. |
| Krishna devises the Shikhandi plan. | Bhishma names it; Arjuna adopts it. | B06 15054-15068, 15114-15120 | S5E18 | Kept out. |
| Shikhandi's arrows bring Bhishma down. | "These are not Sikhandin's": the arrows are Arjuna's. | B06 16777-16790 | S5E18; `shikhandi` passport | Kept out. |
| Shikhandi as a eunuch or a figure of fun. | Born a daughter, raised as a son, given manhood by the Yaksha's exchange. | B05 22331-22344, 22631-22641 | `shikhandi` passport | Kept out (no jokes). |
| Arjuna shoots the whole bed of arrows. | The shafts already in his body hold him up; Arjuna gives the three-arrow pillow. | B06 16829-16831, 16840, 17064-17067 | S5E18 | Kept out. |
| Ganga rises, or appears, to give Bhishma water. | The Parjanya weapon brings a jet of cool water; Ganga only sends the swans. | B06 16850-16853, 17204-17209 | S5E18 | Kept out. |
| Bhishma lies with his head to the south (or north). | "With his head to the east". | B06 16833 | S5E18 | Kept out. |
| Karna first learns from Bhishma that he is Kunti's son. | "I know this": Krishna and Kunti had told him. | B06 17356; B05 16891-16894 | S5E18 sc15 | Kept out. |

## Season 6: Drona, Karna and Shalya Parvas (S6E19-S6E22)

| Myth | What Ganguli says | Lines | Where it matters | Status in our specs |
|---|---|---|---|---|
| Abhimanyu learned to enter the Chakravyuha in the womb while Subhadra slept. | No womb learning: "I have been taught by my father"; Arjuna "did not teach him how to come out". | B07 5420-5422, 8803-8804; B01 23812-23814 | S6E19; `abhimanyu`, `subhadra` passports | Kept out. |
| The Chakravyuha has seven rings, each with one named guard. | "The great circular array" with positions, not seven rings. | B07 5328-5353 | S6E19 | Our ring layout is design, not canon. |
| Karna cuts Abhimanyu's bow "from behind". | On Drona's advice, "as the latter was shooting with great activity"; nothing about behind. | B07 6699-6707 | S6E19 | Kept out (staged in profile). |
| Seven (or all) warriors stab him together. | Six car-warriors strip him of car and weapons; Duhshasana's son strikes with a mace as he rises. | B07 6710-6712, 6800-6804, 9003-9005 | S6E19 E19-12-04; `abhimanyu` passport | Kept out (bloodless). |
| Jayadratha killed Abhimanyu or kicked his body. | Jayadratha held the Pandavas at the gate by the boon. | B07 6140-6146, 6179-6185, 9028-9029 | S6E19; `jayadratha` passport | Kept out. |
| Abhimanyu was killed after sunset, after the day's conch. | The fighting goes on; dusk comes after his death. | B07 5235-5236, 6894-6904 | S6E19 | Kept out. |
| Krishna hides the sun with his discus (or an eclipse). | By Yoga he "created that darkness", an illusion withdrawn after; the real sunset comes later. | B07 18830-18839, 18972-18976, 19326-19328 | S6E20; `jayadratha` passport | Kept out. |
| Vriddhakshatra, startled, throws or drops his son's head. | It lands unseen on his lap at prayer and falls when he stands up after. | B07 18958-18966 | S6E20 E20-03-05; `jayadratha` passport | Kept out (no head in frame). |
| Ghatotkacha grows huge on Krishna's instruction. | Krishna sends him against Karna; he grows while fleeing the dart and falls on the host. | B07 23053-23058, 24009-24011, 24024-24027 | S6E20 E20-10-01 | Kept out. |
| Karna weeps over Ghatotkacha. | He is worshipped by the Kurus and mounts Duryodhana's car; no added line. | B07 24031-24034, 24086-24128 | S6E20 | Kept out. |
| Ghatotkacha as a comic or cute giant. | Terrible and noble: copper face, green hair tied upwards, gold diadem, eight-wheeled car. | B07 23268-23303 | S6E20; `ghatotkacha` passport | Kept out. |
| Krishna's conch (or drums) drowns the word "elephant". | Yudhishthira says "Aswatthaman" distinctly and adds "elephant" indistinctly; no conch. | B07 25582-25584, 26092-26094 | S6E20; `drona` passport | Kept out. |
| The line "Ashvatthama hatah, naro va kunjaro va". | Not in Ganguli: he says Ashvatthama is dead and adds only the word "elephant". | B07 25582-25584 | S6E20 subtitles | Kept out ("Ashvatthama is dead." plus "(the elephant)"). |
| Bhima kills a Kaurava war elephant. | Indravarman's elephant of the Malavas, "of his own army". | B07 25491-25493, 25572-25573 | S6E20 | Kept out (Malava colours). |
| Drona lays down his arms only because Yudhishthira spoke. | The Rishis, Bhima's first lie, Yudhishthira's word and Bhima's rebuke together. | B07 25528-25553, 25581-25591, 25833-25853 | S6E20 | Kept out. |
| Dhrishtadyumna beheads Drona alive in meditation. | Drona had already gone to heaven in yoga; the sword falls on "the lifeless Drona"; Arjuna cried out against it. | B07 25869-25893, 25899-25903 | S6E20; `drona`, `dhrishtadyumna` passports | Kept out (death is the light). |
| Draupadi comes to the field and washes her hair in Duhshasana's blood (or Bhima carries it to her). | Not in B08, B09 or B11: she is not on the field; Bhima speaks to Krishna and Arjuna; in Stri he says only his hands were smeared. | B08 10471-10472, 10529, 10535-10541; B11 1052-1057 | S6E21, S7E24; `draupadi`, `duhshasana` passports | Kept out. |
| Shalya says aim at the chest, not the neck, and Karna refuses. | Shalya says this arrow will not take the head and asks for another; "Karna never aimeth an arrow twice." | B08 11683-11688 | S6E21 | Kept out. |
| Karna's arrows push Arjuna's car back and Krishna cries "Bravo, Karna!". | No such exchange; Krishna presses the car down only against the serpent arrow. | B08 11695-11699, 11797-11799, 11913 | S6E21 | Kept out. |
| The dying Karna gives Krishna (as a Brahmin) his gold tooth. | Karna dies at once; his generosity is told as an epitaph. | B08 12114-12120, 12506-12511 | S6E21 | Kept out. |
| Bhudevi (the Earth) curses Karna over spilt ghee or milk. | Two curses only: Rama's and the Brahmin's over the homa calf; the wheel sinks by the Brahmin's curse. | B08 4918-4935, 5028-5051, 11880-11881 | S6E21 | Kept out. |
| Parashurama curses Karna because he hates Kshatriyas. | The curse is for the lie about his birth to get the weapon. | B12 299-315 | `parashurama` passport | Kept out. |
| The insect that bites Karna's thigh is a bee or Alarka. | Indra in the form of a worm. | B08 4921-4923 | S6E21 | Kept out (small dark worm, unnamed). |
| Shalya's taunting is a folk addition. | Canon: Yudhishthira asks him to damp Karna's spirits and he agrees. | B05 2922-2926; B08 4097-4098 | S6E21 | Canon; pact not stated on screen. |
| Arjuna kills Karna while he prays, or unarmed from behind. | Karna fights on after his plea and wounds Arjuna, then jumps down for the wheel; Krishna says to strike before he remounts. | B08 12036-12057 | S6E21, EP01 | Kept out. |
| Kunti weeps over Karna's body on day 17 and reveals him. | On day 17 Duryodhana weeps; Kunti tells her sons at the water rites after the war. | B08 12174-12176, 12452-12453; B11 2084-2097 | S6E21, S7E24 | Kept out. |
| Gandhari unbinds her eyes and makes naked Duryodhana iron-hard; Krishna shames him into covering his thighs. | No gaze, no iron body, no meeting (B09 and B11 searched). Her one glance from within the cloth hurts Yudhishthira's toe. The thighs: Bhima's vow, Maitreya's curse, Duryodhana's skill. | B09 7733-7748, 7981; B03 1148-1149; B11 1087-1092 | S6E22, S7E24; `gandhari` passport | Kept out. |
| Krishna slaps his own thigh as the signal. | Arjuna strikes his own left thigh, after Krishna's words. | B09 7773 | S6E22 | Kept out. |
| The thigh blow is a sudden foul with no warning. | Krishna's words and Arjuna's signal come first; the vow and the curse came years before. | B09 7733-7773; B03 1148-1149 | S6E22 | Kept out. |
| Duryodhana freezes the lake, breathes through a reed, or uses a water-stopping mantra. | By illusion he charms the waters and makes a space within; the surface is "solidified". | B09 3758-3760, 4035-4037, 4325-4326 | S6E22 | Kept out. |
| Yudhishthira slaps Bhima or drags him off Duryodhana. | He speaks ("Cease now ...") and weeps. | B09 7896-7903, 7912-7933 | S6E22 sc12-03 | Kept out (one hand on the arm is **dramatised**). |
| Bhima crushes Duryodhana's head or stamps on the thighs. | He touches the head with his left foot; the Somakas disapprove and Yudhishthira stops him. | B09 7872, 7889-7898 | S6E22 | Kept out. |
| Balarama strikes, curses or swears to kill Bhima. | Krishna holds him; he calls Bhima "a crooked warrior" and leaves for Dwaraka. | B09 7962-7967, 8006-8019 | S6E22; `balarama` passport | Kept out. |
| Duryodhana dies on the field at the end of the duel. | He lives through the night and installs Ashvatthama; he dies in B10. | B09 8665-8758 | S6E22, S7E23 | Kept out. |
| Balarama's mace "Saunanda" and pestle "Sunanda". | Puranic names; Ganguli's Balarama owns the plough. | B09 4570 | `balarama` passport | Kept out (no mace named). |

## Season 7: Sauptika and Stri Parvas (S7E23-S7E24)

| Myth | What Ganguli says | Lines | Where it matters | Status in our specs |
|---|---|---|---|---|
| The Pandavas are out of the camp that night by chance. | Krishna had them stay out "as an initiatory act of blessedness" on the Oghavati bank. | B09 8366-8375; B10 1302-1307 | S7E23 sc11 | Kept out. |
| The owl and the crows are Ashvatthama's dream. | He sees it awake, on a real banyan. | B10 115-135 | S7E23 | Kept out. |
| Kripa refuses to take part, or all three kill the sleepers inside. | Kripa objects, then he and Kritavarma hold the gate, give quarter to none and set fires while Ashvatthama goes in. | B10 534-549, 933, 1153-1174 | S7E23; `kritavarma` passport | Kept out. |
| Dhrishtadyumna dies by a sword. | Ashvatthama refuses him a weapon death and kills him without one. | B10 953-976 | S7E23; `dhrishtadyumna` passport | Kept out (silhouette only). |
| Ashvatthama kills Draupadi's sons thinking they are the Pandavas and brings their heads to a horrified Duryodhana. | They attack him knowing who he is; he tells Duryodhana in words, Duryodhana is pleased and dies content; no heads brought. | B10 1030-1033, 1451-1472 | S7E23 | Kept out. |
| Krishna or Arjuna gouges the gem from Ashvatthama's forehead, leaving an unhealing wound. | He hands it over himself: "Here is this gem. Here is myself." The curse is wandering, disease and stench; no forehead wound. | B10 2018-2025, 2074-2080, 2113-2114 | S7E23; `ashvatthama` passport | Kept out (forehead placement is design; Ganguli says "on his head"). |
| Ashvatthama is immortal (chiranjivi), still wandering today; the gem makes him immortal. | Krishna's curse is for 3,000 years; the gem only frees from fear of weapons, disease, hunger and the like. | B10 2018-2022, 2074 | S7E23; `ashvatthama` passport | Kept out (no modern epilogue). |
| Ashvatthama is dragged before Draupadi, who pleads for his life. | Draupadi never sees him; she sits in praya and the gem is brought to her; Bhima says they freed him as a Brahmana and their preceptor's son. | B10 2113-2120, 2149-2158 | S7E23 | Kept out. |
| Krishna enters Uttara's womb with his discus to shield Parikshit. | Krishna says the foetus will die and he will revive it; no discus in the womb. | B10 2069-2071, 2089-2091 | S7E23 | Kept out. |
| Krishna argues Gandhari out of her first curse. | Vyasa restrains her before she speaks to Yudhishthira. | B11 961-988 | S7E24 | Kept out. |
| Dhritarashtra crushes the real Bhima, who is saved at the last moment. | The real Bhima is pulled away first; he crushes the iron statue Krishna had ready. | B11 867-875 | S7E24; `dhritarashtra` passport | Kept out. |
| Gandhari lifts her blindfold to see the field. | She sees "with her spiritual eye" by Vyasa's boon; the band stays on. | B11 1142-1150 | S7E24 | Kept out. |
| The hunter's arrow is named in Gandhari's curse. | "Perish by disgusting means in the wilderness"; the hunter belongs to the Mausala Parva. | B11 1923-1924, 1936-1937 | S7E24 | Kept out. |
| Krishna blesses Gandhari or answers "Tathastu". | A faint smile and "thou hast aided me in the accomplishment of that task". | B11 1930-1937 | S7E24 | Kept out. |
| Duryodhana's wife is named Bhanumati. | Named only as "the mother of Lakshmana"; Ganguli's Bhanumatis are other women. | B11 1328-1329; B01 11595; B03 23936 | S7E24 | Kept out (not named). |
| Dhritarashtra as a weak, frail blind king. | The strongest man of his generation. | B01 13240; B11 874-875 | `dhritarashtra` passport | Kept out. |

## Gods, sages and iconography (all seasons)

| Myth | What Ganguli says | Lines | Where it matters | Status in our specs |
|---|---|---|---|---|
| Kubera as a pot-bellied, deformed dwarf. | "Of agreeable person", "possessed of great beauty", body like pure gold. | B02 1097; B03 4561-4564, 17321-17322 | S4E13; `kubera` passport | Kept out (handsome). |
| Kubera with a mongoose spitting jewels. | Not in Ganguli. | (absent) | `kubera` passport | Kept out. |
| Yama rides a (black) buffalo or wears horns. | He comes "on his car"; to Savitri a large darkish figure in red with diadem and noose; no mount. | B03 4570, 31236-31241; B01 14415-14416 | S4E14, S1E04; `yama` passport | Kept out; **fix owed** in `PLAN-054`, which lists a buffalo (per S4E14 canon check). |
| Yama as a fanged or horned death-demon. | "Of great beauty"; dreadful only in Savitri's frightened sight. | B03 4566, 31240-31241 | S4E14; `yama` passport | Kept out. |
| Blue-skinned Shiva. | Only his throat is blue; his body is smeared with ash. | B03 4424; B13 2131-2132 | S4E11, S4E13; `shiva` passport | Kept out (ash-pale, blue throat). |
| Uma as many-armed Durga on a lion. | A Kirata woman, Shiva's silent companion. | B03 4260-4262, 4418-4419 | S4E11; `uma` passport | Kept out. |
| The Ashvins as horse-headed gods. | Young, "surpassingly beautiful", with burnished ear-rings. | B03 13180-13183 | S1E04; `ashvins` passport | Kept out. |
| Nakula and Sahadeva's divine fathers look different. | One summons of "the twin Aswins", who are a matched pair. | B01 14646-14648; B03 13182-13183 | `ashvins` passport | Kept out. |
| Markandeya as a white-bearded old man (or the Puranic boy at the linga). | Many thousand years old, no signs of age, looks twenty-five. | B03 19517-19523 | S4E14; `markandeya` passport | Kept out. |
| Indra's body covered in a thousand eyes. | "Thousand-eyed" is a title; a handsome god whose two eyes "expanded with delight". | B03 4124, 4132, 4857, 4865-4866 | S4E11; `indra` passport | Kept out. |
| Hanuman with crown, mace and golden-yellow fur. | Coppery, red-eared, asoka-red mane, old and drowsy; no crown or weapon. | B03 15838-15850, 15927-15928 | S4E13; `hanuman` passport | Kept out. |
| Varuna rides a makara. | He comes with aquatic creatures, Rivers and Nagas, not mounted. | B03 4556-4560 | S4E11; `varuna` passport | Kept out. |
| Vayu as a cloud with puffed cheeks or a winged figure. | He comes in person "riding upon a deer". | B01 14438-14440 | S1E04; `vayu` passport | Kept out. |
| Kali (of the dice) mixed with the goddess Kālī, or drawn horned or as a red demon. | A different being; Ganguli gives no description. | (no description) | S4E12; `kali` passport | Kept out (human-shaped, **open** question 3). |
| Karkotaka as a many-headed serpent. | No head count given. | (no count) | S4E12; `karkotaka` passport | Kept out (one hood). |
| The Yaksha with horns or a skull crown. | Unusual eyes, huge size, fire-or-sun splendour; it is Dharma. | B03 32861-32863, 33171-33172 | S4E14; `yaksha` passport | Kept out. |
| Matali's horses have wings, or Indra rides down with him. | Golden, wind-swift horses; Matali comes alone with the car. | B03 4701, 4707-4713 | S4E11; `matali` passport | Kept out. |
| Narada chants "Narayana, Narayana", carries a fretted two-gourd veena, plays a clown. | No chant here; a tortoise-shell vina, gold staff and pot, matted locks, "attired in golden rays"; a grave provoker of quarrels. | B09 7284-7290; B02 434-435 | S2E08, S3E09; `narada` passport | Kept out (see Corrections on S2E08). |
| Maya drawn with horns, fangs or dark-blue skin. | Ganguli gives him no such body. | (no description) | S3E09; `maya` passport | Kept out. |
| Balarama drawn blue like Krishna. | Balarama is fair; Krishna is dark. | B09 7966-7968 | `balarama` passport | Kept out. |
| Radha, Karna's foster mother, confused with Krishna's Radha of Vrindavan. | Krishna's Radha is not a character in Ganguli's Mahabharata; this Radha is Adhiratha's wife. | B03 32384-32390 | S1E04; `radha_suta` passport | Kept out ("Radha, the charioteer's wife"). |

---

## Corrections to repo data (not myths)

Errors found in our own files while checking. **None of these files was edited**; each needs its owner to fix it.

| File | What it says now | What Ganguli (or our data) says | Lines |
|---|---|---|---|
| `mahabharat-research/BIBLE.md` line 52 | "Indraprastha: the Pandavas' city, built from the Khandava forest after it is burned." | Indraprastha is built first at Khandavaprastha; the forest burns years later on a summer outing. | B01 22556-22586, 23903 onward |
| `mahabharat-research/db/chapters.csv`, row `B01C190`, summary | "Krishna greets him with a garland" | That "Krishna" is Draupadi (Ganguli's "Krishnaa"): she brings Arjuna a white robe and a garland. Vasudeva only watches. | B01 20923-20926 |
| `studio/refs/asset-catalogue/master_register/master_register.csv`, `PLAN-040` | "Drupada's swayamvara hall, revolving fish target, bow" | No fish: a mark above a machine raised in the sky, shot through its opening. | B01 20641-20644, 20707-20709, 20908-20910 |
| `studio/series_plan.md`, S4E14 row | Chapters "B03C291-B03C301; B03C310-B03C312" | By `chapters.csv`: Savitri B03C291-B03C297; Karna's armour B03C298-B03C300 plus the end of B03C307 and B03C308; the Yaksha B03C309-B03C312. B03C301-B03C307 are Kunti's back-story (used in S1E04). | S4E14 canon check; `chapters.csv` |
| `studio/series_plan.md`, S5E18 row | Chapters "B06C120-B06C124" | The episode also stages B06C013 (cold open), B06C059 (day 3 discus, B06 8603-8621), B06C107-B06C108 (day 9 and the night visit) and B06C116-B06C119; the fall itself is in B06C120 (16651-16941). | S5E18 canon check; `chapters.csv` |
| `mahabharat-research/db/chapters.csv`, row `B06C124` | `end_line` 24587 | `B06-bhishma.txt` has 24586 lines (`awk 'END{print NR}'`), so the end line is one past the parva. | B06 file length |
| `studio/episodes/s1e03_three_princesses_three_sons/episode.md` line 78 and `canon_check.md` line 67 | Vyasa's niyoga age variant is "owed" | `studio/cast/vyasa/passport.md` now has it (age variant, about forty, copper locks, grim beard), and S1E03 `shots.json` already draws copper locks. The "owed" notes are stale. | B01 13010-13013 |
| `studio/cast/bhima/passport.md` and `s6e22_the_mace/canon_check.md` line 107 | Mace "dark steel with gold bands" | Ganguli gives eight sides of steel "adorned with gold" (B05), but in the Vana Parva "entirely of Saikya iron and embossed with gold" and "inlaid with golden plates". The S4E13 canon check (line 104) already asks for the gold inlay on the exile mace; the gold-plated look should carry through. | B05 8022-8023; B03 16450, 28476-28477 |
| `studio/episodes/s2e08_khandava/canon_check.md` line 105 | Narada "a sage in white with a veena (design choice; Ganguli gives no look here)" | Ganguli does describe him, at Balarama's pilgrimage: matted locks, "attired in golden rays", gold staff and water pot, a tortoise-shell vina. The `narada` passport already uses this. | B09 7284-7290 |
| `studio/cast/yudhishthira/passport.md` lines 34 and 71 | Cites only the chariot touching the earth (B07 25584-25586) for "his half-truth" | The half-truth line itself is B07 25582-25584 ("distinctly said that Aswatthaman was dead, adding indistinctly the world elephant"). Cite both: the line, then the chariot. | B07 25582-25586 |

## Sign-off (sai)

- [ ] The register as a whole, and its status column.
- [ ] The open items it points to (each lives in its episode's `canon_check.md` or `episode.md`).
- [ ] Which owner fixes each item under Corrections.
