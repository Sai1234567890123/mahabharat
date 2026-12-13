import re,json,glob,os,collections
SRC="/mnt/project-files/mahabharat-research/source"
L={
"Architecture & sets":{"palace":r"palace","hall/sabha":r"\b(hall|sabha|assembly)\b","city/gate/wall":r"\b(city|gate|gates|rampart|ramparts|walls?|tower|towers|moat)\b","temple/shrine":r"\b(temple|shrine|altar|chaitya)\b","hermitage/ashrama":r"\b(hermitage|asylum|asrama|ashrama|retreat)\b","house/mansion":r"\b(mansion|abode|dwelling|house)\b","sacrificial platform":r"\b(sacrifice|sacrificial|yupa|stake)\b","camp/tent":r"\b(camp|tent|tents|pavilion)\b","ghat/steps/tank":r"\b(tank|lake|ghat|steps)\b","cremation ground":r"\b(funeral|pyre|cremat\w*)\b"},
"Landscape & flora":{"forest":r"\b(forest|woods?|jungle)\b","mountain/cave":r"\b(mountain|mountains|hill|hills|cave|peak|summit|himavat|himalaya\w*)\b","river/water":r"\b(river|stream|rivers|waters|ganga|ganges|yamuna|sarasvati|ocean|sea)\b","lotus/lake flora":r"\b(lotus|lotuses|lilies)\b","trees (banyan/asoka/sala)":r"\b(banyan|aswattha|asoka|sala|kadamba|palmyra|mango|tree|trees)\b","flowers/garlands":r"\b(flower|flowers|garland|garlands|wreath)\b","grass/kusa":r"\b(kusa|grass|darbha)\b","desert/plain":r"\b(plain|desert|field)\b"},
"Weapons & war":{"bow/arrow":r"\b(bow|bows|arrow|arrows|shaft|shafts|quiver)\b","chariot/car":r"\b(chariot|chariots|car|cars)\b","mace":r"\b(mace|maces|club)\b","sword/shield":r"\b(sword|swords|scimitar|shield|shields)\b","spear/dart/lance":r"\b(spear|spears|dart|darts|lance|lances|javelin)\b","discus":r"\b(discus|chakra)\b","armour/mail":r"\b(armour|armor|mail|coat|cuirass|helmet)\b","standard/banner":r"\b(standard|standards|banner|banners|flag|flags)\b","conch/drum":r"\b(conch|conchs|drum|drums|cymbal|trumpet)\b","axe":r"\b(axe|battle-axe)\b"},
"Creatures & mounts":{"horse/steed":r"\b(horse|horses|steed|steeds)\b","elephant":r"\b(elephant|elephants|tusker)\b","cow/bull":r"\b(cow|cows|kine|bull|bulls|calf)\b","deer":r"\b(deer|antelope)\b","snake/naga":r"\b(snake|snakes|serpent|serpents|naga|nagas)\b","birds (swan,peacock,crow)":r"\b(swan|swans|peacock|peacocks|crow|crows|vulture|vultures|jackal|jackals|bird|birds)\b","lion/tiger/boar":r"\b(lion|lions|tiger|tigers|boar|boars|bear|bears)\b","monkey/ape":r"\b(monkey|ape|apes)\b","fish/crocodile":r"\b(fish|crocodile|alligator|makara)\b","rakshasa/demon":r"\b(rakshasa|rakshasas|asura|asuras|danava|danavas|daitya)\b"},
"Props & costume":{"crown/ornaments":r"\b(crown|diadem|ornament\w*|bracelet\w*|ear-ring\w*|earring\w*|necklace|jewel\w*|gem\w*)\b","throne/seat":r"\b(throne|seat|seats)\b","dice/board":r"\b(dice|die)\b","pot/vessel/kamandalu":r"\b(pot|jar|vessel|kamandalu|water-pot|pitcher)\b","bark/deer-skin (ascetic)":r"\b(bark|deer-skin|deerskin|matted)\b","silk/cloth":r"\b(silk|silken|cloth|robes?|garments?|attire)\b","umbrella/chamara":r"\b(umbrella|chamara|yak-tail|fan|fans)\b","gold":r"\bgold\w*\b","lamp/fire/torch":r"\b(lamp|lamps|torch|torches|fire)\b","bed/couch":r"\b(bed|couch)\b"},
}
books=sorted(glob.glob(SRC+"/B*.txt"))
res={}
for b in books:
    t=open(b,encoding="utf-8",errors="ignore").read().lower()
    w=len(t.split())
    k=os.path.basename(b)[:-4]
    res[k]={"words":w,"c":{}}
    for cat,d in L.items():
        for name,rx in d.items():
            res[k]["c"][name]=len(re.findall(rx,t))
json.dump(res,open("mining.json","w"),indent=1)
names=[n for d in L.values() for n in d]
print("book words", *[n[:6] for n in names])
for k,v in res.items(): print(k,v["words"],*[v["c"][n] for n in names])
