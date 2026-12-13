import json,sys
sys.path.insert(0,'.')
from needs import *
rows=[]
for g,item,c,t,s,q,p in SHARED: rows.append(dict(scope="shared",group=g,item=item,count=c,type=t,src=s,search=q,parvas=p))
for n,(name,blurb,items) in PARVA.items():
    for item,c,t,s in items: rows.append(dict(scope=f"P{n:02d}",group=f"{n}. {name}",item=item,count=c,type=t,src=s,search="",parvas=str(n)))
def gb(rows,hero_frac):
    tot=0
    for r in rows:
        lo,hi=SIZE[r["type"]]
        tot+=r["count"]*(lo*(1-hero_frac)+hi*hero_frac)
    return tot/1024
free=[r for r in rows if r["src"]!="OWN"]
own=[r for r in rows if r["src"]=="OWN"]
out=dict(total=sum(r["count"] for r in rows),free=sum(r["count"] for r in free),own=sum(r["count"] for r in own),
  by_src={},by_parva={},
  gb_lite=gb(free,0),gb_mix=gb(free,0.2),gb_hero=gb(free,1),gb_own=gb(own,0.5))
for r in rows:
    out["by_src"][r["src"]]=out["by_src"].get(r["src"],0)+r["count"]
for n,(name,_,items) in PARVA.items(): out["by_parva"][f"{n}. {name}"]=sum(c for _,c,_,_ in items)
# whole Megascans mirror: 8000 3D/plants, 11000 surfaces, ~4000 decals/other
ms_lite=(8000*70+11000*25+4000*10)/1024; ms_hero=(8000*230+11000*90+4000*35)/1024
out["ms_mirror_lite"]=ms_lite; out["ms_mirror_hero"]=ms_hero
json.dump(dict(rows=rows,summary=out),open("catalogue.json","w"),indent=1)
print(json.dumps(out,indent=1))
P={"std":0.020,"std_tokyo":0.023,"near":0.010,"cold":0.004}
for k in ["gb_lite","gb_mix","gb_hero","ms_mirror_lite","ms_mirror_hero"]:
    g=out[k]; print(k, round(g), {p:round(g*v,1) for p,v in P.items()}, "egress-all-to-PC $",round(g*0.12))
