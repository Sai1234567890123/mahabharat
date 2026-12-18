"""Split negatives out of our frame prompts (study 047: a negative prompt is a direction subtracted at sampling
time; written inside the positive prompt it is just more conditioning text).

  python prompt_split.py <frame_prompts.md> <out_dir>
Reads ``` blocks under '## Sxx' headings. Writes <out_dir>/prompt_pack_047.json and prompt_pack_047.md.
Plain Python 3, no installs. Does not edit the source file."""
import json, os, re, sys

# affirmative replacements: what we WANT instead of what we don't (bible: painted 3D, gold key, blue shadow)
AFFIRM = {
    "flat cartoon": "fully modelled painted forms",
    "cel shading": "soft painted value transitions",
    "vector look": "visible brushwork",
    "plastic 3d look": "matte pigment surfaces with canvas texture",
    "real actor likeness": "original character faces",
    "extra characters": "only the named characters in frame",
    "text": "", "logos": "", "watermarks": "", "captions": "",
    "paper books": "palm-leaf bundles and birch bark",
    "carved stone temples": "thatch, timber and earth structures",
}
NEG_RE = re.compile(r"(?:^|(?<=[.,]))\s*(no [^.,]+)", re.I)

def split_block(text):
    negs, keep = [], []
    for sentence in re.split(r"(?<=\.)\s+", text):
        found = [m.group(1).strip() for m in NEG_RE.finditer(sentence)]
        # a sentence made only of "no ..." clauses (plus an aspect ratio) is dropped from the positive prompt
        rest = NEG_RE.sub("", sentence).strip(" ,.")
        if found:
            negs += [f[3:].strip().lower() for f in found]
            if rest:                                   # e.g. the trailing "16:9" survives
                keep.append(rest + ".")
        else:
            keep.append(sentence)
    affirm = [AFFIRM[n] for n in negs if AFFIRM.get(n)]
    pos = " ".join(keep).strip()
    if affirm:
        pos += " " + ", ".join(dict.fromkeys(affirm)).capitalize() + "."
    return pos, list(dict.fromkeys(negs))

def main(src, out):
    md = open(src, encoding="utf-8").read()
    shots = re.findall(r"^## (S\d+)[^\n]*\n+```\n(.*?)```", md, re.S | re.M)
    pack = []
    for sid, body in shots:
        body = " ".join(body.split())
        pos, neg = split_block(body)
        pack.append({"shot": sid, "positive": pos, "negative": ", ".join(neg),
                     "note": "tools without a negative field: use positive only"})
    os.makedirs(out, exist_ok=True)
    json.dump(pack, open(os.path.join(out, "prompt_pack_047.json"), "w", encoding="utf-8"), indent=2, ensure_ascii=False)
    with open(os.path.join(out, "prompt_pack_047.md"), "w", encoding="utf-8") as f:
        f.write("# Prompt pack 047: negatives split out\n\n")
        for p in pack:
            f.write(f"## {p['shot']}\n\nPOSITIVE:\n```\n{p['positive']}\n```\nNEGATIVE: {p['negative']}\n\n")
    print(f"{len(pack)} shots -> {out}")

if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
