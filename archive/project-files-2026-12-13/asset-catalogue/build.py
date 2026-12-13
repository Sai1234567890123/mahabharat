import json,base64,html,sys
sys.path.insert(0,'.')
from needs import SRC,PARVA
d=json.load(open("catalogue.json"));S=d["summary"];rows=d["rows"]
m=json.load(open("mining.json"))
e=html.escape
def img(p): return "data:image/jpeg;base64,"+base64.b64encode(open(p,"rb").read()).decode()
SRCNAME={k:v[0] for k,v in SRC.items()}
TYPE={"scan":"3D scan","surface":"Material","plant":"Plant","decal":"Decal","hdri":"HDRI sky","anim":"Anim clip","sound":"Sound","vdb":"Volume","lowpoly":"Low-poly","own":"We build","kit":"Pack"}
# bar chart per parva
bp=S["by_parva"];mx=max(bp.values())
bars=[];W=640;bh=20
for i,(k,v) in enumerate(bp.items()):
    y=i*(bh+6); w=int(v/mx*(W-230))
    bars.append(f'<text x="0" y="{y+15}" class="lbl">{e(k)}</text><rect x="170" y="{y}" width="{max(w,2)}" height="{bh}" rx="3" class="bar"/><text x="{176+w}" y="{y+15}" class="val">{v}</text>')
H=len(bp)*(bh+6)
chart=f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="Unique assets per parva">{"".join(bars)}</svg>'
# heat map: mentions per 10k words for selected terms
terms=["chariot/car","bow/arrow","elephant","horse/steed","forest","mountain/cave","river/water","hermitage/ashrama","palace","hall/sabha","sacrificial platform","lotus/lake flora","cow/bull","snake/naga","crown/ornaments","dice/board","cremation ground"]
short={"chariot/car":"Chariot","bow/arrow":"Bow, arrow","elephant":"Elephant","horse/steed":"Horse","forest":"Forest","mountain/cave":"Mountain","river/water":"River","hermitage/ashrama":"Hermitage","palace":"Palace","hall/sabha":"Hall","sacrificial platform":"Sacrifice","lotus/lake flora":"Lotus","cow/bull":"Cattle","snake/naga":"Serpent","crown/ornaments":"Crown, jewels","dice/board":"Dice","cremation ground":"Pyre"}
names=[f"{n}. {PARVA[n][0]}" for n in range(1,19)]
keys=sorted(m.keys())
rates=[[m[k]["c"][t]/m[k]["words"]*10000 for t in terms] for k in keys]
colmax=[max(r[j] for r in rates) or 1 for j in range(len(terms))]
hm='<table class="heat"><thead><tr><th></th>'+''.join(f'<th><span>{short[t]}</span></th>' for t in terms)+'</tr></thead><tbody>'
for i,k in enumerate(keys):
    hm+=f'<tr><th>{names[i]}</th>'+''.join(f'<td style="--a:{rates[i][j]/colmax[j]:.2f}" title="{m[k]["c"][terms[j]]} mentions">{m[k]["c"][terms[j]]}</td>' for j in range(len(terms)))+'</tr>'
hm+='</tbody></table>'
def table(rs,showpar):
    h='<div class="tw"><table class="cat"><thead><tr><th>Asset</th><th class="n">Count</th><th>Kind</th><th>Best free source</th>'+('<th>Parvas</th>' if showpar else '')+'</tr></thead><tbody>'
    for r in rs:
        own=r["src"]=="OWN"
        h+=f'<tr class="{"own" if own else ""}"><td>{e(r["item"])}'+(f'<div class="q">search: {e(r["search"])}</div>' if r["search"] and not own else '')+f'</td><td class="n">{r["count"] or "built"}</td><td>{TYPE[r["type"]]}</td><td><span class="chip s-{r["src"]}">{e(SRCNAME[r["src"]])}</span></td>'+(f'<td class="p">{e(r["parvas"])}</td>' if showpar else '')+'</tr>'
    return h+'</tbody></table></div>'
shared=[r for r in rows if r["scope"]=="shared"]
groups={}
for r in shared: groups.setdefault(r["group"],[]).append(r)
shared_html="".join(f'<h3>{e(g)} <small>{sum(x["count"] for x in rs):,}</small></h3>'+table(rs,True) for g,rs in groups.items())
parva_html=""
for n,(name,blurb,_) in PARVA.items():
    rs=[r for r in rows if r["scope"]==f"P{n:02d}"]
    parva_html+=f'<details{" open" if n in (1,6) else ""}><summary><b>{n}. {e(name)} Parva</b> <span>{e(blurb)}</span> <em>{sum(x["count"] for x in rs)}</em></summary>{table(rs,False)}</details>'
src_html='<div class="tw"><table class="cat"><thead><tr><th>Source</th><th>Licence and notes</th><th class="n">Items planned</th></tr></thead><tbody>'
for k,(nm,lic,url) in SRC.items():
    link=f'<a href="{url}" target="_blank" rel="noopener">{e(nm)}</a>' if url.strip() else e(nm)
    src_html+=f'<tr><td><span class="chip s-{k}">{link}</span></td><td>{e(lic)}</td><td class="n">{S["by_src"].get(k,0):,}</td></tr>'
src_html+='</tbody></table></div>'
def inr(x): return f"₹{x*85:,.0f}"
own_gb=S["gb_own"]
cost=[("A. What the series needs (recommended)",f"{S['free']:,} free + {S['own']:,} built",S["gb_mix"]+own_gb),
      ("A, everything at 4K",f"{S['free']:,} free + {S['own']:,} built",S["gb_hero"]+own_gb),
      ("B. Mirror all of Megascans at 2K","about 23,000",S["ms_mirror_lite"]),
      ("B. Mirror all of Megascans at 4K","about 23,000",S["ms_mirror_hero"])]
cost_html='<div class="tw"><table class="cat cost"><thead><tr><th>Option</th><th>Assets</th><th class="n">Size</th><th class="n">Standard, per month</th><th class="n">Nearline, per month</th><th class="n">Download all to PC once</th></tr></thead><tbody>'
for nm,a,g in cost:
    cost_html+=f'<tr><td>{nm}</td><td>{a}</td><td class="n">{g:,.0f} GB</td><td class="n">${g*0.023:,.2f}<div class="q">{inr(g*0.023)}</div></td><td class="n">${g*0.0115:,.2f}<div class="q">{inr(g*0.0115)}</div></td><td class="n">${g*0.12:,.0f}<div class="q">{inr(g*0.12)}</div></td></tr>'
cost_html+='</tbody></table></div>'
tpl=open("page.tpl.html").read()
out=(tpl.replace("{{CHART}}",chart).replace("{{HEAT}}",hm).replace("{{SHARED}}",shared_html).replace("{{PARVAS}}",parva_html)
 .replace("{{SOURCES}}",src_html).replace("{{COST}}",cost_html).replace("{{IMG_FOREST}}",img("prev_L_ForestRuins_L4_lumen_v2_frame60.jpg"))
 .replace("{{IMG_CHARIOT}}",img("prev_karna_chariot_v1.jpg")).replace("{{IMG_KIT}}",img("prev_kit_sheet_v1.jpg"))
 .replace("{{TOTAL}}",f"{S['total']:,}").replace("{{FREE}}",f"{S['free']:,}").replace("{{OWN}}",f"{S['own']:,}")
 .replace("{{GBA}}",f"{S['gb_mix']+own_gb:,.0f}").replace("{{COSTA}}",f"${(S['gb_mix']+own_gb)*0.023:,.0f}").replace("{{INRA}}",inr((S['gb_mix']+own_gb)*0.023)))
open("/home/user/cat/asset_catalogue.html","w").write(out)
print(len(out))
