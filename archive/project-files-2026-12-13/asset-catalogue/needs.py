# Asset needs catalogue for the whole Mahabharata, all 18 parvas.
# count = unique assets to collect (not instances); src = best free source code.
SRC={
"MS":("Quixel Megascans on Fab","Free since 5 Nov 2026 (whole library, 23,000+). Fab Standard License: commercial and film use OK, AI use allowed, no attribution, no redistribution of the raw files.","https://www.fab.com/sellers/Quixel"),
"MP":("Megaplants (Epic)","Free procedural vegetation for UE 5.7+. Too heavy for the laptop; cloud VM only.","https://www.fab.com/search?q=megaplants"),
"FAB":("Fab free listings and Epic samples","Permanently free items (Paragon, City Sample, Game Animation Sample, Megascans starter) under Fab Standard. Check each listing's licence box.","https://www.fab.com/search?is_free=1"),
"FABLT":("Fab limited-time free","New batch every two weeks (Tuesday to Tuesday). Claim before the end date; claimed items stay in your Fab library. Current batch ends 1 Dec 2026, 8:29 PM IST.","https://www.fab.com/limited-time-free"),
"PH":("Poly Haven","CC0. About 520 models, 850 textures, 990 HDRIs. Public API, easy to script straight to cloud.","https://polyhaven.com"),
"ACG":("ambientCG","CC0. About 1,500+ PBR materials. Public API.","https://ambientcg.com"),
"BK":("BlenderKit (free tier)","Free tier is royalty-free or CC0, about 45,000 free items. Blender add-on.","https://www.blenderkit.com"),
"SI":("Smithsonian Open Access 3D","CC0 on marked items, 2,000+ museum scans: Indian bronzes, vessels, conch shells, jewellery for reference.","https://3d.si.edu"),
"SK":("Sketchfab (CC0 / CC-BY filter)","Per-model licence: CC0 needs nothing, CC-BY needs a credit line. Many Indian heritage scans (temples, ratha carvings).","https://sketchfab.com/search?features=downloadable&licenses=7c23a1ba438d4306920229c12afcb5f9&licenses=322a749bcfa841b29dff1e8a1bb74b0b&type=models"),
"QK":("Quaternius / Kenney / KayKit","CC0 low-poly packs. Only for blockout and far crowds, not hero shots.","https://quaternius.com"),
"MX":("Mixamo (Adobe)","Free with an Adobe login, royalty-free in films. Rig-and-motion library.","https://www.mixamo.com"),
"FS":("Freesound CC0 + Sonniss GDC bundles","Freesound CC0 filter; Sonniss GDC bundles are royalty-free for commercial use.","https://freesound.org"),
"JG":("JangaFX free VDBs","Free smoke, fire and explosion volumes (VDB).","https://jangafx.com/software/embergen/download/free-vdb-animations"),
"OWN":("Build ourselves","No free asset fits canon. Concept art then TRELLIS/Blender (our existing pipeline)."," "),
}
# type -> (MB at 2K "lite", MB at 4K "hero")  (est. download size per unique asset)
SIZE={"scan":(60,220),"surface":(25,90),"plant":(80,250),"decal":(10,35),"hdri":(70,250),"anim":(1,1),"sound":(5,5),"vdb":(200,200),"lowpoly":(2,2),"own":(150,400),"kit":(300,900)}
# Shared library: used by many parvas
SHARED=[
# group, item, count, type, src, search, parvas
("Terrain & ground","Dust, dry earth, trampled grass, chariot-rut ground surfaces",60,"surface","MS","dry ground, cracked earth, trampled grass","6-9,1,3,5"),
("Terrain & ground","Riverbank mud, sand, pebbles, wet stone",40,"surface","MS","riverbed, wet sand, mud","1,3,9,12,13"),
("Terrain & ground","Forest floor, leaf litter, moss, roots",45,"surface","MS","forest floor, leaves, moss","1,3,4,15"),
("Terrain & ground","Himalayan rock, snow, scree, cliff faces",60,"scan","MS","cliff, granite, snow, scree","3,17,18"),
("Rocks","Boulders, rock formations, river stones",180,"scan","MS","boulder, rock formation, Indian rock","all"),
("Flora","Banyan / ficus, peepal, mango, sal, neem-like broadleaf trees",60,"plant","MS","ficus, tropical tree, broadleaf","all"),
("Flora","Palms (palmyra for Bhishma's standard), bamboo, plantain",30,"plant","MS","palm, bamboo, banana","1,3,6"),
("Flora","Lotus, lilies, reeds, kusa grass, ferns, shrubs",120,"plant","MS","water lily, reeds, grass, fern, shrub","all"),
("Flora","Flowers and garland flowers (marigold, jasmine, ashoka)",60,"plant","MS","flower, marigold, jasmine","1,2,5,12,13"),
("Flora","Hero trees and giant forests (cloud only)",40,"plant","MP","megaplants broadleaf","1,3,8"),
("Architecture","Sandstone, marble, laterite blocks, carved plinths, steps",220,"scan","MS","stone stairs, carved stone, temple ruin, sandstone wall","1,2,3,5,12,13,14"),
("Architecture","Marble, sandstone, gold-leaf, malachite, plaster, painted stucco",140,"surface","ACG","marble, sandstone, gold, plaster","1,2,5,14,15"),
("Architecture","Wooden beams, thatch, mud walls, bamboo huts (hermitages, villages)",90,"scan","MS","thatch roof, wooden hut, mud wall","1,3,4,12,15"),
("Architecture","Ancient Indian heritage scans for reference and kitbash",80,"scan","SK","Indian temple, Hampi, Konark wheel, stepwell","1,2,5,14"),
("Props","Clay pots, water jars, kamandalu, brass vessels, baskets",120,"scan","MS","clay pot, jar, basket, brass","all"),
("Props","Wooden furniture: low thrones, stools, beds, chests, lamps",90,"scan","PH","wooden chest, stool, oil lamp","1,2,4,5,12"),
("Props","Fire altars, sacrificial ladles, firewood, kusa mats",40,"scan","MS","firewood, campfire, burnt logs","1,2,12,13,14"),
("Props","Cloth, rugs, cushions, banners (fabric surfaces)",80,"surface","ACG","fabric, silk, carpet","all"),
("Props","Museum scans: bronzes, ornaments, conch shells, vessels (reference)",60,"scan","SI","India, conch, bronze, ornament","all"),
("War","Kit chariot parts, wheels, harness, poles, yokes",0,"own","OWN","(built: chariot_v1)","4-9"),
("War","Weapons: bows, arrows, quivers, maces, swords, shields, spears, discus",60,"own","OWN","(our designs; Megascans metals for surfaces)","1,3,4,5-10"),
("War","Metal surfaces: bronze, gold, iron, rusted iron, leather",60,"surface","MS","bronze, gold, leather, rusted metal","4-10"),
("War","Battle debris: broken wheels, shafts, scattered arrows, burnt wood",50,"scan","MS","debris, broken wood, burnt wood","6-11"),
("Creatures","Horse, elephant, deer, cow, bull, dog, monkey, snake, birds (base meshes)",40,"lowpoly","QK","animal pack","all"),
("Creatures","Hero animals rigged (horse, elephant): build on our rigs",4,"own","OWN","(Karna's 4 horses exist)","4-9"),
("Characters","Crowd body bases and clothing variations",60,"own","OWN","(MetaHuman bases + our costumes)","all"),
("Animation","Mocap clips: walk, run, fight, fall, sit, bow, pray, mourn",900,"anim","MX","Mixamo + Game Animation Sample","all"),
("Animation","Game Animation Sample (Epic), locomotion set",1,"kit","FAB","Game Animation Sample","all"),
("Sky & light","HDRI skies: dawn, dusk, overcast, night, storm, desert sun",120,"hdri","PH","HDRI sunrise, overcast, night","all"),
("FX","Smoke, dust, fire, explosion volumes",30,"vdb","JG","free VDB","1,3,6-10,16"),
("FX","Niagara fire, embers, dust, rain packs",15,"kit","FAB","free Niagara fire","1,6-10"),
("FX","Decals: blood, scorch, footprints, wheel ruts, leaves, cracks",120,"decal","MS","decal blood, scorch, footprint","6-11,16"),
("Audio","Battle, horses, elephants, conches, drums, forest, river, fire, crowds",1500,"sound","FS","CC0 battle, horse, conch","all"),
]
# Per-parva sets/props unique to that book. (item, count, type, src)
PARVA={
1:("Adi","Origins: Vyasa and Ganesha, Shantanu and Ganga, births, the tournament, house of lac, swayamvara, Khandava",[
 ("Vyasa's cave hermitage on a river (Ganesha scene)",25,"scan","MS"),("Naimisha forest sacrifice ground",15,"scan","MS"),
 ("Ganga riverbank and Shantanu's hunting forest",20,"plant","MS"),("Hastinapura palace (white marble) kit, exists in part",40,"own","OWN"),
 ("Tournament arena, stands, targets, the wooden bird",20,"own","OWN"),("Varanavata house of lac, tunnel, fire",25,"scan","MS"),
 ("Hidimba's and Vaka's forests, cave",20,"scan","MS"),("Drupada's swayamvara hall, revolving fish target, bow",25,"own","OWN"),
 ("Khandava forest burning (trees, fire, smoke)",30,"plant","MP"),("Snakes, nagas, Garuda for Astika frame",8,"own","OWN")]),
2:("Sabha","The Hall of Illusions and the dice game",[
 ("Maya Sabha: green malachite pillars, crystal water floor, gold capitals",45,"own","OWN"),("Water-mirror pool and illusion floors",15,"surface","ACG"),
 ("Dice hall: dice, board, cushions, courtiers' seats",20,"own","OWN"),("Rajasuya sacrifice ground, gifts, tribute props",30,"scan","MS"),
 ("Jarasandha's wrestling ground (Girivraja hills)",15,"scan","MS"),("Indraprastha city kit (exists in part)",30,"own","OWN")]),
3:("Vana","Twelve years of exile, Kirata, Nala, Savitri, Hanuman, Yaksha",[
 ("Kamyaka and Dvaita forests, forest huts",40,"plant","MS"),("Himalayan peaks, Gandhamadana, Badari hermitage",40,"scan","MS"),
 ("Saugandhika lotus lake",15,"plant","MS"),("Kirata hunter's mountain, boar",10,"scan","MS"),
 ("Nala-Damayanti: Vidarbha palace, swans, forest, chariot race",35,"scan","MS"),("Savitri: forest at dusk, Yama's noose, buffalo",15,"own","OWN"),
 ("Yaksha's lake and crane",10,"plant","MS"),("Tirtha pilgrimage river ghats",30,"scan","MS"),("Indra's heaven (Amaravati) for Arjuna's visit",25,"own","OWN")]),
4:("Virata","The year in disguise",[
 ("Virata's palace, kitchen (Bhima), dance hall (Kichaka)",40,"scan","MS"),("Shami tree with hidden weapons, cremation-ground feel",10,"plant","MS"),
 ("Cattle herds and pasture (cattle raid)",15,"lowpoly","QK"),("Uttara's chariot, Brihannala costume",8,"own","OWN")]),
5:("Udyoga","Embassies and preparations",[
 ("Dhritarashtra's court and assembly for Krishna's embassy",30,"own","OWN"),("Vishvarupa effect elements",10,"own","OWN"),
 ("Upaplavya camp, army mustering, war camp tents",40,"scan","MS"),("Riverside where Kunti meets Karna",15,"scan","MS")]),
6:("Bhishma","The Gita, ten days of war, the arrow bed",[
 ("Kurukshetra plain kit (exists: kurukshetra/)",30,"own","OWN"),("Army formations (instanced crowds), standards, umbrellas",40,"own","OWN"),
 ("Bhishma's bed of arrows, Arjuna's arrow-spring",10,"own","OWN"),("Conches (6 named)",6,"own","OWN")]),
7:("Drona","Chakravyuha, Jayadratha, night battle, Drona's death",[
 ("Chakravyuha formation layout",10,"own","OWN"),("Night battle torches, lamps on elephants",20,"kit","FAB"),
 ("Ghatotkacha (rakshasa) and his chariot",6,"own","OWN"),("Sunset sky set for Jayadratha",10,"hdri","PH")]),
8:("Karna","Duhshasana, Arjuna vs Karna (teaser built)",[
 ("Karna's chariot, Shalya, horses (exists)",0,"own","OWN"),("Sinking wheel mud, Karna's fall",10,"surface","MS"),
 ("Elephant-rope standard, Hanuman standard (exist)",0,"own","OWN")]),
9:("Shalya","Last day, the mace duel, Dvaipayana lake",[
 ("Dvaipayana lake, Duryodhana hiding in the water",20,"scan","MS"),("Samantapanchaka duel ground, Sarasvati tirthas",25,"scan","MS"),
 ("Maces (Bhima's and Duryodhana's)",2,"own","OWN")]),
10:("Sauptika","The night raid",[
 ("Pandava camp at night, tents, sleeping warriors",30,"scan","MS"),("Banyan tree with owl and crows (Ashvatthama's omen)",8,"plant","MS"),
 ("Fire, smoke, Shiva-gate figure",10,"own","OWN"),("Brahmashira weapon FX",5,"own","OWN")]),
11:("Stri","Women on the battlefield, Gandhari's curse",[
 ("Field of the dead: bodies, vultures, jackals, broken arms",60,"scan","MS"),("Funeral pyres on the Ganga",20,"scan","MS"),
 ("Mourning costumes (white)",10,"own","OWN")]),
12:("Shanti","Bhishma's teachings on the arrow bed",[
 ("Arrow-bed camp by the Oghavati river, sages gathered",20,"scan","MS"),("Story vignettes as painted cards (didactic tales)",40,"own","OWN"),
 ("Yudhishthira's coronation, Hastinapura re-entry",20,"own","OWN")]),
13:("Anushasana","More teachings, Bhishma's death",[
 ("Cow-gift and charity props (cows, gold, sesame)",20,"scan","MS"),("Story vignettes as painted cards",40,"own","OWN"),
 ("Bhishma's departure, Ganga's lament",10,"scan","MS")]),
14:("Aswamedhika","The horse sacrifice",[
 ("Sacrificial horse, its wandering route, Manipura city (Babhruvahana)",30,"own","OWN"),("Ashvamedha altar, yupa posts, gold treasure from the Himalaya",30,"scan","MS"),
 ("Anugita: Krishna and Arjuna in the Maya hall",10,"own","OWN")]),
15:("Asramavasika","Dhritarashtra, Gandhari, Kunti retire to the forest",[
 ("Forest hermitage, the fire that kills them",30,"plant","MS"),("Vyasa raises the dead warriors from the Ganga (night)",15,"own","OWN")]),
16:("Mausala","Destruction of the Yadavas",[
 ("Dwaraka city kit (exists in part)",30,"own","OWN"),("Prabhasa shore, eraka reeds that become clubs",20,"plant","MS"),
 ("Krishna under the tree, the hunter Jara",8,"own","OWN"),("Dwaraka sinking into the sea (water FX)",15,"kit","FAB")]),
17:("Mahaprasthanika","The great journey north",[
 ("Snow Himalaya trail, the dog",30,"scan","MS"),("Mount Meru approach",10,"own","OWN")]),
18:("Svargarohana","Heaven and hell",[
 ("Indra's heaven (reuse Vana set) and the illusory hell",25,"own","OWN"),("Celestial river, divine chariot",10,"own","OWN")]),
}
