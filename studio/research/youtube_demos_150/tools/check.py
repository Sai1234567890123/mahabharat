import os, re, sys, glob
root = r"C:\Users\dharm\MahabharatBuild\youtube_demos\out"
for d in sorted(os.listdir(root)):
    p = os.path.join(root, d, "log.txt")
    if not os.path.exists(p): continue
    L = open(p, encoding="utf-8", errors="replace").read().splitlines()
    err = ""
    for i, l in enumerate(L):
        if l.startswith("Traceback"):
            blk = []
            for m in L[i + 1:i + 60]:
                blk.append(m)
                if m and not m.startswith((" ", "\t", "Traceback")) and not m.strip().startswith("~"): break
            if any("src\\demos" in b or "src/demos" in b for b in blk): err = blk[-1][:160]
        if "usage:" in l and "error:" in " ".join(L[i:i+4]): err = " ".join(L[i:i+4])[-160:]
    imgs = len(glob.glob(os.path.join(root, d, "**", "*.png"), recursive=True)) + len(glob.glob(os.path.join(root, d, "**", "*.mp4"), recursive=True))
    print(f"{d}\t{'FAIL' if err else 'ok'}\timgs={imgs}\t{err}")
