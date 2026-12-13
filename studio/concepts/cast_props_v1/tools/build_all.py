#!/usr/bin/env python3
"""Build every concept sheet (characters and props) in parallel, then the contact sheets and indexes.

  python3 tools/build_all.py                 # everything + contact sheets + INDEX.md/index.html
  python3 tools/build_all.py --chars         # character sheets only
  python3 tools/build_all.py --props         # prop sheets only
  python3 tools/build_all.py --only bhishma,bhishma_conch   # named tags / prop ids
  python3 tools/build_all.py --no-contact    # skip contact sheets and indexes
Writes W/build_report.json with ok/failed per item.
"""
import argparse, json, pathlib, sys, time, traceback
from multiprocessing import Pool

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import sheet as S  # noqa: E402

W = S.W


def _job(item):
    kind, ident = item
    t = time.time()
    try:
        path = S.build_character_sheet(ident) if kind == "char" else S.build_prop_sheet(ident)
        kb = pathlib.Path(path).stat().st_size // 1024
        return {"kind": kind, "id": ident, "ok": True, "path": str(pathlib.Path(path).relative_to(W)),
                "kb": kb, "seconds": round(time.time() - t, 2)}
    except Exception as e:
        return {"kind": kind, "id": ident, "ok": False, "error": f"{type(e).__name__}: {e}",
                "trace": traceback.format_exc(limit=4)[-1500:], "seconds": round(time.time() - t, 2)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", default="", help="comma list of character tags and/or prop ids")
    ap.add_argument("--chars", action="store_true")
    ap.add_argument("--props", action="store_true")
    ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--no-contact", action="store_true")
    a = ap.parse_args()
    both = not a.chars and not a.props
    chars = sorted(p.stem for p in S.SPEC_C.glob("*.json")) if (a.chars or both) else []
    props = sorted(p.stem for p in S.SPEC_P.glob("*.json")) if (a.props or both) else []
    if a.only:
        want = {x.strip() for x in a.only.split(",") if x.strip()}
        chars = [c for c in chars if c in want]
        props = [p for p in props if p in want]
        missing = want - set(chars) - set(props)
        if missing:
            print("no spec for:", ", ".join(sorted(missing)))
    items = [("char", c) for c in chars] + [("prop", p) for p in props]
    status = S.module_status()
    print(f"building {len(chars)} character and {len(props)} prop sheets on {a.jobs} processes; modules: {status}")
    t0 = time.time()
    with Pool(a.jobs) as pool:
        res = []
        for r in pool.imap_unordered(_job, items, chunksize=2):
            res.append(r)
            if not r["ok"]:
                print(f"  FAILED {r['kind']} {r['id']}: {r['error']}")
    res.sort(key=lambda r: (r["kind"], r["id"]))
    ok = [r for r in res if r["ok"]]
    bad = [r for r in res if not r["ok"]]
    report = {"built_at": time.strftime("%Y-%m-%d %H:%M:%S"), "modules": status, "seconds": round(time.time() - t0, 1),
              "ok": len(ok), "failed": len(bad), "items": res}
    contact_out = []
    if not a.no_contact and not a.only:
        try:
            import contact
            contact_out = contact.main(a.jobs)
        except Exception as e:
            report["contact_error"] = f"{type(e).__name__}: {e}"
            print("contact sheets FAILED:", e)
    report["contact"] = [str(pathlib.Path(p).relative_to(W)) for p in contact_out]
    (W / "build_report.json").write_text(json.dumps(report, indent=1))
    big = [r for r in ok if r.get("kb", 0) > 400]
    print(f"done in {report['seconds']} s: {len(ok)} ok, {len(bad)} failed"
          + (f", {len(big)} over 400 KB" if big else "") + f"; report: {W/'build_report.json'}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
