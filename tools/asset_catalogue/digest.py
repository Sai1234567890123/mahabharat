#!/usr/bin/env python3
"""Turn saved research pages into short per-parva digests for reading.
Keeps only sentences that describe looks: objects, materials, clothes, weapons,
buildings, places, animals, colours, plus licence/price/size lines on 3D-store pages.
Usage: python3 digest.py PAGES_DIR OUT_DIR   (needs pdftotext for PDFs; skips them if absent)
"""
import csv, html, os, re, shutil, subprocess, sys
from html.parser import HTMLParser
from collections import defaultdict

LOOK = re.compile(r"\b(gold|golden|silver|copper|iron|bronze|brass|steel|gem|jewel|pearl|lapis|coral|ivory|sandal|silk|cotton|linen|wool|bark|deer-?skin|antelope|tiger-?skin|robe|garment|cloth|turban|crown|diadem|tiara|ear-?ring|necklace|bracelet|armlet|anklet|girdle|garland|armour|armor|mail|coat|helmet|shield|bow|arrow|quiver|sword|scimitar|mace|club|discus|lance|spear|javelin|axe|trident|noose|dart|banner|standard|flag|umbrella|parasol|fan|yak-?tail|chowrie|chariot|car|wheel|axle|yoke|horse|steed|elephant|camel|bull|cow|deer|dog|serpent|snake|naga|bird|crane|vulture|crow|peacock|swan|lotus|tree|forest|grove|creeper|banyan|sala|asoka|mango|river|lake|tank|ocean|sea|shore|island|mountain|peak|cave|snow|desert|sand|palace|mansion|hall|court|chamber|terrace|turret|tower|rampart|wall|gate|gateway|arch|moat|city|street|market|house|hut|hermitage|asrama|altar|fire|pyre|sacrifice|vessel|jar|pot|lamp|throne|seat|couch|bed|carpet|canopy|pillar|column|brick|stone|marble|wood|timber|bamboo|thatch|plaster|paint|colour|color|white|black|red|blue|green|yellow|tawny|dark|bright|blazing|smoke|cloud|rain|storm|blood|corpse|bones|skull|boat|ship|raft|drum|conch|cymbal|vina|flute|music|dance|apsara|gandharva|rakshasa|celestial|heaven|hell|excavat|archaeolog|period|century|BCE|pottery|PGW|terracotta|coin|sculpture|relief|painting|miniature|manuscript|folio)\b", re.I)
STORE = re.compile(r"\b(free|price|\$|€|₹|licen[cs]e|CC0|CC[- ]BY|royalty|download|file size|MB|GB|polygons|polys|tris|vertices|texture|4K|8K|rigged|animated|format|fbx|glb|obj|blend|uasset|nanite)\b", re.I)
STORE_HOSTS = ("sketchfab", "cgtrader", "turbosquid", "superhive", "renderhub", "cgmood", "itch.io", "artstation", "polyhaven", "ambientcg", "blendswap", "free3d", "coohom", "cubebrush", "80.lv", "cgchannel", "forums.unrealengine")
PER_PAGE, PER_PARVA = 2500, 700_000

class T(HTMLParser):
    def __init__(s): super().__init__(); s.out=[]; s.skip=0; s.title=""; s.int=False
    def handle_starttag(s,t,a):
        if t in ("script","style","nav","footer","header","noscript","svg","form"): s.skip+=1
        if t=="title": s.int=True
        if t in ("p","br","div","li","tr","h1","h2","h3","h4","td","section","article"): s.out.append("\n")
    def handle_endtag(s,t):
        if t in ("script","style","nav","footer","header","noscript","svg","form") and s.skip: s.skip-=1
        if t=="title": s.int=False
    def handle_data(s,d):
        if s.int: s.title+=d
        elif not s.skip: s.out.append(d)

def text_of(path):
    if path.endswith(".pdf"):
        if not shutil.which("pdftotext"): return "", ""
        try: return "", subprocess.run(["pdftotext","-l","60","-q",path,"-"],capture_output=True,timeout=60).stdout.decode("utf-8","replace")
        except Exception: return "", ""
    if path.endswith(".epub"): return "", ""
    raw=open(path,"rb").read().decode("utf-8","replace")
    if path.endswith((".txt",".json")): return "", raw
    p=T()
    try: p.feed(raw)
    except Exception: pass
    return html.unescape(p.title).strip(), html.unescape("".join(p.out))

def main():
    pages, out = sys.argv[1], sys.argv[2]; os.makedirs(out, exist_ok=True)
    rows=[r for r in csv.DictReader(open(os.path.join(pages,"manifest.csv"),encoding="utf-8")) if r["status"]=="200" and r["file"]]
    seen=set(); by=defaultdict(list)
    for r in rows:
        if r["url"] in seen: continue
        seen.add(r["url"]); by[r["parva"]].append(r)
    for parva in sorted(by):
        buf=[f"# {parva} digest\n\n{len(by[parva])} saved pages. Only look-related sentences are kept.\n"]; size=0
        for r in by[parva]:
            fp=os.path.join(pages,r["file"])
            if not os.path.exists(fp): continue
            title,txt=text_of(fp)
            store=any(h in r["url"] for h in STORE_HOSTS)
            rx=STORE if store else LOOK
            sents=re.split(r"(?<=[.!?;])\s+|\n+", re.sub(r"[ \t\r]+"," ",txt))
            keep=[]; n=0
            for s in sents:
                s=s.strip()
                if len(s)<25 or len(s)>600: continue
                hits=len(rx.findall(s))
                if hits>=(1 if store else 2):
                    keep.append(s); n+=len(s)
                    if n>PER_PAGE: break
            if not keep: continue
            block=f"\n## {title[:120] or r['url']}\n<{r['url']}>\n" + "\n".join("- "+k for k in keep) + "\n"
            if size+len(block)>PER_PARVA: buf.append("\n(digest cap reached)\n"); break
            buf.append(block); size+=len(block)
        open(os.path.join(out,f"{parva}_digest.md"),"w",encoding="utf-8").write("".join(buf))
        print(parva, len(by[parva]), "pages ->", size//1024, "KB", flush=True)

if __name__=="__main__": main()
