"""Build the style reference sheet data (data.json, docs.json) from studio/refs/library.
Usage: python build_ref_sheet.py LIB_DIR OUT_DIR [--frames DIR_OF_CON_PNGS]
Concept frames (our own renders) are resized to 960px JPGs in OUT/frames/.
Third-party reel frames are never read here."""
import csv, json, sys, pathlib, argparse
ap=argparse.ArgumentParser();ap.add_argument("lib");ap.add_argument("out");ap.add_argument("--frames")
a=ap.parse_args();L=pathlib.Path(a.lib);O=pathlib.Path(a.out);O.mkdir(parents=True,exist_ok=True)
rd=lambda f:list(csv.DictReader(open(L/f,encoding="utf-8-sig")))
refs={r["reference_id"]:r for r in rd("01_references.csv")}
cards={r["reference_id"]:r for r in rd("02_analysis_cards.csv")}
mx=rd("07_deep_style_matrix.csv");con=rd("03_concepts.csv")
cmap={r["concept_id"]:r for r in rd("08_concept_to_real_asset_map.csv")}
fidx={r["concept_id"]:r for r in rd("09_ue5_concept_frames_index.csv")}
by_ref={}
for c in con:
    for rid in [x.strip() for x in c["source_reference_ids"].replace(";",",").split(",") if x.strip()]:
        by_ref.setdefault(rid,[]).append(c["concept_id"])
reels=[]
for m in mx:
    rid=m["reference_id"];r=refs.get(rid,{});c=cards.get(rid,{})
    reels.append(dict(id=rid,sc=m["shortcode"],url=m["instagram_url"],cr=r.get("creator_username",""),sub=r.get("subject",""),
      cat=r.get("primary_category",""),tags=r.get("secondary_tags",""),u=int(m["demo_usefulness_1_to_5"] or 0),tt=m["triage_tag"],
      ac=m["art_style_cluster"],an=m["animation_cluster"],ast=m["art_style"],anst=m["animation_style"],
      b1=m["start_beats"],b2=m["middle_beats"],b3=m["end_beats"],shot=m["shot_scale"],ang=m["camera_angle"],mv=m["camera_movement"],
      li=m["lighting"],pal=m["palette"],atm=m["atmosphere"],vfx=m["vfx_elements"],emo=m["emotional_effect"],
      bl=m["blender_tasks"],ue=m["unreal_tasks"],app=m["mahabharata_application"],
      act=c.get("visible_action",""),comp=c.get("composition",""),uses=c.get("three_original_scene_uses",""),
      dif=c.get("difficulty_1_to_5",""),reu=c.get("reusability_1_to_5",""),fea=c.get("feasibility_1_to_5",""),
      caut=c.get("originality_cautions","") or r.get("rights_notes",""),idea=r.get("mahabharata_scene_idea",""),con=by_ref.get(rid,[])))
pending=[dict(id=k,url=v["instagram_url"],cr=v["creator_username"],sub=v["subject"],st=v["analysis_status"],tt=v.get("tag",""),note=v.get("rights_notes",""))
         for k,v in refs.items() if v["analysis_status"]!="ANALYSED"]
fr_dir=pathlib.Path(a.frames) if a.frames else None
if fr_dir:
    from PIL import Image
    (O/"frames").mkdir(exist_ok=True)
have=set(p.stem for p in (O/"frames").glob("CON-*.jpg")) if (O/"frames").exists() else set()
concepts=[]
for c in con:
    cid=c["concept_id"];m=cmap.get(cid,{});f=fidx.get(cid,{})
    if fr_dir and cid not in have:
        src=fr_dir/f.get("frame_file",cid+".png")
        if src.exists():
            im=Image.open(src).convert("RGB");im.thumbnail((960,960));im.save(O/"frames"/f"{cid}.jpg",quality=80,optimize=True);have.add(cid)
    concepts.append(dict(id=cid,refs=c["source_reference_ids"],t=c["concept_title"],ep=c["episode"],scn=c["scene"],d=c["original_shot_description"],
      why=c["story_purpose"],cam=c["camera_plan"],anim=c["animation_requirements"],li=c["lighting_plan"],vfx=c["vfx_requirements"],
      need=c["required_assets"],orig=c["originality_review"],ap=c["approval_status"],ac=m.get("art_style_cluster",""),an=m.get("animation_cluster",""),
      u=m.get("demo_usefulness",""),world=m.get("matched_ue5_world",""),mesh=m.get("matched_ue5_real_meshes",""),nia=m.get("matched_ue5_niagara_vfx",""),
      blend=m.get("matched_blender_local_assets",""),ready=m.get("readiness_status",""),gap=m.get("remaining_gap_or_next_action",""),
      dist=f.get("ue5_district",""),hero=f.get("hero_focus",""),placed=f.get("ue5_assets_placed",""),img=cid in have))
shots=rd("04_shots.csv");assets=rd("05_assets.csv");tags=rd("06_tag_dictionary.csv")
json.dump(dict(reels=reels,pending=pending,concepts=concepts,shots=shots,assets=assets,tags=tags),open(O/"data.json","w",encoding="utf-8"),ensure_ascii=False,separators=(",",":"))
docs=[]
order=["MASTER_STYLE_BIBLE_AND_DEMO_PLAN.md","README_START_HERE.md","ARCANE_AND_PRODUCTION_GATES.md","ASSET_AND_FAB_MATRIX.md","TRIAGE_229_AND_TOP20.md","ANALYSIS_CARD_TEMPLATE.md","DUAL_BROWSER_WORKFLOW.md"]
names=order+sorted(p.name for p in L.glob("STAGE2_*.md"))+sorted(p.name for p in L.glob("REF-*_analysis.md"))
for n in names:
    if (L/n).exists(): docs.append(dict(n=n,t=(L/n).read_text(encoding="utf-8")))
json.dump(docs,open(O/"docs.json","w",encoding="utf-8"),ensure_ascii=False,separators=(",",":"))
print(len(reels),"reels",len(pending),"pending",len(concepts),"concepts",sum(c["img"] for c in concepts),"frames",len(docs),"docs")
# script copies for opening the page straight from disk (file:// cannot fetch json)
(O/"data.js").write_text("window.DATA="+(O/"data.json").read_text(encoding="utf-8")+";",encoding="utf-8")
(O/"docs.js").write_text("window.DOCS="+(O/"docs.json").read_text(encoding="utf-8")+";",encoding="utf-8")
