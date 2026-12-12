"""Nano Banana 3 asset batch 2 (A101-A200): 100 more isolated asset images for TRELLIS.2, same rules as batch 1.

    python3 nb3_assets2.py OUT_DIR      # writes ASSETS_BATCH2.md and assets_batch2.json
Batch 1 (A001-A086, 76 assets) is in nb3_pack.py. Ids here never reuse batch 1 ids.
"""
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from nb3_pack import asset_prompt  # noqa: E402

ASSETS2 = [
    # weapons and armour
    ("A101", "Bhima's iron gada", "massive dark iron war mace, a ribbed spherical head with bronze studs, thick iron-bound shaft, worn leather grip, about 1.3 m"),
    ("A102", "Pinaka-style great bow", "ancient heavy bow of dark ash wood with silver crescent-moon fittings and blue-grey sinew string, about 2 m"),
    ("A103", "Short hunting bow", "simple bamboo hunting bow bound with cord and a plain gut string, about 1.2 m"),
    ("A104", "Bundle of plain arrows", "loose bundle of twelve plain bamboo arrows with iron points and grey feathers, tied with jute twine"),
    ("A105", "War spear", "long ash-wood infantry spear with a broad leaf-shaped iron head and a bronze butt cap, about 2.4 m"),
    ("A106", "Tomara javelin", "light throwing javelin with a barbed iron head and red wool tassel, about 1.5 m"),
    ("A107", "Battle axe parashu", "long-handled battle axe with a crescent iron blade engraved with flames, brass collar, about 1.2 m"),
    ("A108", "Katar push dagger", "H-hilted push dagger with a triangular ribbed blade and gold-chased side bars"),
    ("A109", "Chakram throwing ring", "flat sharpened steel throwing ring with engraved lotus band, 25 cm across"),
    ("A110", "Pandava helmet", "rounded bronze war helmet with a spike finial, cheek guards and a mail aventail"),
    ("A111", "Kaurava helmet", "tall dark iron helmet with a crested ridge, red plume holder and nose guard"),
    ("A112", "Arm bracers pair", "pair of hammered bronze archer's bracers with sun-ray chasing and leather laces"),
    ("A113", "Kavacha golden armour", "radiant gold breastplate armour fused with sun-disc motifs, articulated shoulder plates, on an invisible form"),
    ("A114", "Leather lamellar armour", "infantry lamellar coat of laced leather plates dyed ochre, knee length, on an invisible form"),
    ("A115", "Tall body shield", "tall rectangular wooden shield covered in rawhide with an iron boss and painted lion face"),
    ("A116", "Weapon rack", "teak weapon rack holding three spears, two swords and a gada, brass finials"),
    ("A117", "Archery target", "straw-bale archery target on a wooden tripod with a painted bird-eye ring"),
    ("A118", "Wooden fish target", "carved wooden fish target hung from a revolving wheel on a pole, for the swayamvara archery test"),
    # chariots, carts, boats
    ("A119", "Krishna's chariot", "two-wheeled royal war chariot with a gold-and-white canopy, Garuda finial and blue-enamelled body, no horses"),
    ("A120", "Simple battle chariot", "plain two-wheeled wooden battle chariot with leather sides and iron-rimmed wheels, no horses"),
    ("A121", "Ox cart", "village ox cart with two solid wooden wheels, curved bamboo hood and rope lashings, no animals"),
    ("A122", "Supply wagon", "four-wheeled army supply wagon loaded with sacks, clay jars and spare arrows, no animals"),
    ("A123", "River boat", "long wooden river boat with a carved prow, woven reed canopy and two oars"),
    ("A124", "Royal barge", "ornate royal barge with a peacock-head prow, gilded pavilion and silk drapes"),
    ("A125", "Chariot yoke and harness", "wooden chariot yoke with brass bells and leather harness straps laid out"),
    ("A126", "Elephant howdah", "carved wooden howdah with a gold canopy and railings, for an elephant's back, shown alone"),
    # animals and beings
    ("A127", "Chariot horse white", "white war horse in bronze bridle and red-and-gold caparison, standing, side three-quarter view"),
    ("A128", "Royal elephant", "tall Indian elephant wearing a gold head plate, bells and red velvet caparison, standing"),
    ("A129", "Hanuman flag monkey", "monkey figure seated in a heroic pose, carved bronze, as the finial for a war banner"),
    ("A130", "Bull Nandi", "seated bull with a hump, garland and brass bell, carved grey stone"),
    ("A131", "Cobra", "raised Indian cobra with spread hood, realistic scales"),
    ("A132", "Tiger", "Bengal tiger standing, realistic fur"),
    ("A133", "Crow", "Indian house crow perched, realistic feathers"),
    ("A134", "Parrot", "green rose-ringed parakeet perched on a short branch"),
    ("A135", "Swan", "white swan with folded wings, floating pose"),
    ("A136", "Vulture", "white-backed vulture standing with half-open wings"),
    ("A137", "Goat", "black village goat standing"),
    ("A138", "Wild boar", "bristled wild boar standing"),
    # palace interior and furniture
    ("A139", "Carved low bed", "teak palace bed with carved lotus legs, silk mattress and bolsters"),
    ("A140", "Bolster cushions set", "three round silk bolster cushions in crimson, saffron and indigo with gold borders"),
    ("A141", "Low seating platform", "low carved wooden diwan with a cotton mattress and brocade cover"),
    ("A142", "Hanging oil lamp", "brass chain lamp with five wick spouts and a peacock finial, hanging"),
    ("A143", "Standing lamp deepastambha", "tall brass standing lamp with tiered wick trays, about 1.5 m"),
    ("A144", "Incense burner", "bronze dhuni incense burner on three lion feet with a pierced lid"),
    ("A145", "Royal fly whisk chamara", "white yak-tail fly whisk with a gold handle"),
    ("A146", "Royal parasol chhatra", "large white silk ceremonial parasol with gold fringe on a carved pole"),
    ("A147", "Brass water pot lota", "round brass lota water pot with a narrow neck"),
    ("A148", "Clay pot set", "set of three unglazed terracotta water pots of different sizes"),
    ("A149", "Jewellery box", "small carved sandalwood box with brass hinges, lid open, gold necklace inside"),
    ("A150", "Mirror on stand", "polished bronze hand mirror on a carved wooden stand"),
    ("A151", "Palm-leaf manuscript", "bundle of palm-leaf manuscript pages between carved wooden covers, tied with cord"),
    ("A152", "Writing desk", "low wooden writing desk with an ink pot and stylus, for a scribe seated on the floor"),
    ("A153", "Royal food platter", "large brass thali with small bowls of rice, fruit and sweets"),
    ("A154", "Wine and water jugs", "pair of tall silver-chased brass jugs with spouts"),
    # music and ritual
    ("A155", "Veena", "long-necked veena with two gourd resonators and carved peacock head"),
    ("A156", "Bansuri flute", "bamboo transverse flute with six holes and a gold band, with a peacock feather tied on"),
    ("A157", "Mridanga drum", "double-headed clay barrel drum with leather straps"),
    ("A158", "Bronze bell", "large temple bronze bell with a Nandi top handle"),
    ("A159", "Conch with stand", "white spiral conch on a small gold stand"),
    ("A160", "Puja plate", "brass puja plate with a lamp, flowers, kumkum and rice"),
    ("A161", "Yajna ladle and vessels", "set of wooden sacrificial ladles and a copper ghee vessel"),
    ("A162", "Flower garland", "long marigold and jasmine garland, laid in a loop"),
    ("A163", "Kamandalu", "ascetic's water vessel with a spout and handle, polished coconut wood"),
    ("A164", "Sage's staff", "knotted wooden staff with a brass tip and prayer beads looped on it"),
    ("A165", "Prayer beads", "rudraksha prayer bead strand with a tassel"),
    # architecture modules
    ("A166", "Carved wall panel", "sandstone wall panel 2 m wide with a frieze of dancers and elephants, flat back"),
    ("A167", "Jali screen", "pierced sandstone jali window screen with a geometric lotus lattice, 1.5 m"),
    ("A168", "Palace door", "tall double teak door with brass studs, lion knockers and carved frame"),
    ("A169", "Chhatri pavilion", "small domed stone pavilion on four pillars, Rajput-style without Mughal elements, plain dome"),
    ("A170", "Temple bell arch", "stone arch frame hung with three bronze bells"),
    ("A171", "Palace fountain", "stepped stone lotus fountain basin, dry, about 2 m across"),
    ("A172", "Courtyard tulsi planter", "square raised stone planter with carved sides and a basil plant"),
    ("A173", "Wooden palisade section", "section of sharpened log palisade wall with lashings, 4 m long"),
    ("A174", "Watchtower", "wooden army watchtower on four poles with a thatched roof and ladder"),
    ("A175", "Well with pulley", "round stone village well with a wooden pulley frame and rope bucket"),
    ("A176", "Market stall", "wooden village market stall with a cloth awning and baskets of spices"),
    ("A177", "Thatched cowshed", "open thatched cowshed on bamboo posts with a feeding trough"),
    ("A178", "Rock-cut cave entrance", "rock-cut cave shrine entrance with two pillars and a carved lintel, set in a rock face block"),
    ("A179", "Dwaraka sea gate", "massive white stone sea gate with blue-glazed tiles and conch carvings, arched"),
    ("A180", "Lighthouse beacon tower", "stone harbour beacon tower with a fire basket on top"),
    # nature
    ("A181", "Coconut palm", "tall coconut palm with a curved trunk and full crown"),
    ("A182", "Mango tree", "dense mango tree with dark green leaves and hanging fruit"),
    ("A183", "Ashoka tree", "slender ashoka tree with drooping leaves and orange flower clusters"),
    ("A184", "Deodar cedar", "tall Himalayan deodar cedar with layered branches, light snow"),
    ("A185", "Dead battlefield tree", "bare dead tree with broken branches and scorched bark"),
    ("A186", "Lotus flowers cluster", "cluster of pink lotus flowers and pads, floating"),
    ("A187", "Reed bed", "dense clump of river reeds and tall grass"),
    ("A188", "Flowering creeper", "climbing jasmine creeper on a small trellis"),
    ("A189", "Himalayan rock outcrop", "jagged grey rock outcrop with snow patches"),
    ("A190", "River stones", "set of smooth river stones and pebbles of several sizes"),
    # battlefield and camp
    ("A191", "Broken bow and arrows", "snapped great bow with scattered broken arrows, as a ground prop"),
    ("A192", "Fallen banner", "torn war banner on a broken pole, lying on the ground"),
    ("A193", "Abandoned helmet and armour pile", "pile of dented helmets, bracers and armour plates"),
    ("A194", "Camp fire pit", "stone-ringed camp fire pit with logs and embers"),
    ("A195", "Army cooking pot", "huge iron cooking cauldron on a stone hearth"),
    ("A196", "Command table", "wooden war table with a cloth map, bronze markers and an oil lamp"),
    ("A197", "Arrow-stuck shield", "round shield pierced by five arrows, standing upright"),
    ("A198", "Bed of arrows", "low platform made of hundreds of upright arrows, empty, as the hero's arrow bed"),
    ("A199", "Signal drum tower", "tall wooden frame holding a giant kettle drum with beaters"),
    ("A200", "Water skins and sacks", "set of leather water skins and grain sacks for an army camp"),
]


def main(out):
    out = pathlib.Path(out)
    out.mkdir(parents=True, exist_ok=True)
    assets = [dict(id=a[0], name=a[1], prompt=asset_prompt(a)) for a in ASSETS2]
    (out / "assets_batch2.json").write_text(json.dumps(assets, indent=1), encoding="utf-8")
    md = ["# TRELLIS.2 asset prompts, batch 2 (Nano Banana 3)", "",
          "100 assets, A101-A200. Same rules as batch 1: one object, transparent background, 1:1 16K.",
          "Save each image as its id, e.g. A101.png.", ""]
    for a in assets:
        md += [f"## {a['id']} {a['name']}", "", a["prompt"], ""]
    (out / "ASSETS_BATCH2.md").write_text("\n".join(md), encoding="utf-8")
    print(len(assets), "assets ->", out)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else pathlib.Path(__file__).resolve().parent / "nb3")
