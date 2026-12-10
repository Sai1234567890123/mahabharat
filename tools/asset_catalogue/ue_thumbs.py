"""Read the editor thumbnails already stored inside .uasset files (no editor needed) for the asset sheet.

    python tools/asset_catalogue/ue_thumbs.py OUT_DIR CONTENT_DIR [CONTENT_DIR ...]

Writes OUT/UE/<pack>__<asset_name>.jpg for every asset that carries a thumbnail (160 px, JPEG q80), and
OUT/MS/<listing_id>.jpg for installed Megascans (their colour texture's thumbnail), replacing a swatch.
Megascans folders are matched to Fab listing ids through the bucket copy's paths.
Assets saved by a headless (-nullrhi) editor carry no thumbnail and are skipped.
"""
import io, os, re, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import fetch_thumbs as ft  # noqa: E402

UE_TYPES = ("SM_", "SK_", "SKM_", "NS_", "P_", "M_", "MI_", "BP_", "T_")


def thumb(path, head=400000):
    with open(path, "rb") as f: b = f.read(head)
    return ft._ue_thumb(b)


def megascans_ids():
    """megascans folder name (e.g. Sharp_Cliff_rcygn) -> listing id, from the bucket listing."""
    m = {}
    for lid, objs in ft._bucket_index().items():
        for _, u in objs:
            g = re.search(r"/uasset/Fab/Megascans/[^/]+/([^/]+)/", u)
            if g: m.setdefault(g.group(1), lid)
    return m


def main():
    out = Path(sys.argv[1]); roots = [Path(p) for p in sys.argv[2:]]
    ids = megascans_ids(); ue = ms = 0; seen = set()
    for root in roots:
        for dp, dn, fn in os.walk(root):
            dn[:] = [d for d in dn if not d.startswith("__External")]
            rel = Path(dp).relative_to(root); parts = rel.parts
            if len(parts) >= 4 and parts[0] == "Fab" and parts[1] == "Megascans":
                folder = parts[3]; lid = ids.get(folder)
                if not lid or lid in seen: continue
                tex = sorted(x for x in fn if re.match(r"T_.*_(B|D)\.uasset$", x))
                for x in tex:
                    d = thumb(Path(dp) / x)
                    if d:
                        ft.save_thumb(d, out / "MS" / f"{lid}.jpg"); seen.add(lid); ms += 1
                        for ext in (".swatch", ".miss"):
                            (out / "MS" / f"{lid}{ext}").unlink(missing_ok=True)
                        break
                continue
            pack = parts[0] if parts else "(root)"
            if pack == "Fab": continue
            for x in fn:
                if not x.endswith(".uasset") or not x.upper().startswith(UE_TYPES): continue
                dest = out / "UE" / f"{pack}__{x[:-7]}.jpg"
                if dest.exists(): continue
                try:
                    d = thumb(Path(dp) / x)
                except OSError:
                    continue
                if d: ft.save_thumb(d, dest); ue += 1
    print("UE thumbs:", ue, " Megascans thumbs:", ms)


if __name__ == "__main__":
    main()
