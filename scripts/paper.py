#!/usr/bin/env python3
"""paper -- write and check a manuscript whose every number and claim can be traced.

    init [--from MATERIALS.md] -o OUT   -> paper.json (the one file you fill)
    check OUT                           -> paper-qa.json (traceable, cited, complete, editable)
    export OUT                          -> PAPER.md / CLAIMS.md / claims.tsv / TRACE.md / QA.md
    selftest                            prove the checker catches untraceable claims
"""

from __future__ import annotations

import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass


def die(msg: str, code: int = 2) -> None:
    print(f"ERROR {msg}", file=sys.stderr)
    raise SystemExit(code)


def P(out: str) -> dict[str, str]:
    return {"paper": os.path.join(out, "paper.json"),
            "qa": os.path.join(out, "paper-qa.json")}


def load(p: str):
    if not os.path.exists(p):
        die(f"no paper.json at {p}")
    with open(p, encoding="utf-8-sig") as fh:
        return json.load(fh)


def save(p: str, obj) -> None:
    os.makedirs(os.path.dirname(os.path.abspath(p)) or ".", exist_ok=True)
    with open(p, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(obj, fh, ensure_ascii=False, indent=1)


def cmd_init(a) -> int:
    from paperkit import model as M
    os.makedirs(a.out, exist_ok=True)
    p = P(a.out)
    paper = M.scaffold(a.title or "")
    if a.from_materials:
        if not os.path.exists(a.from_materials):
            die(f"no materials file at {a.from_materials}")
        text = open(a.from_materials, encoding="utf-8-sig").read()
        paper["materials"][0]["description"] = text[:2000]
        paper["materials"][0]["values"] = sorted(set(M.numbers(text)))[:200]
        paper["materials"][0]["source"] = os.path.basename(a.from_materials)
        paper["_source"] = os.path.abspath(a.from_materials)
    save(p["paper"], paper)
    print(f"OK wrote {p['paper']}")
    if a.from_materials:
        print(f"   seeded {len(paper['materials'][0]['values'])} values from the materials")
    print("   fill: title, sections[], claims[] (evidence + citations), figures[], "
          "references[], declarations")
    return 0


def cmd_check(a) -> int:
    from paperkit import model as M, verify_paper as V
    p = P(a.out)
    paper = M.normalise(load(p["paper"]))
    qa = V.run(paper)
    save(p["qa"], qa)
    s = qa["summary"]
    print(f"OK overall={s['overall']} words={s['words']} sections={s['sections']} "
          f"claims={s['claims_with_evidence']}/{s['claims']} with evidence "
          f"numbers={s['numbers_in_text']} materials={s['material_values']} values")
    for kind, items in qa["problems"].items():
        for it in items[:6]:
            print(f"   {kind}: {it}")
    return 0 if s["overall"] == "pass" else 1


def cmd_export(a) -> int:
    from paperkit import model as M, render_paper as R, verify_paper as V
    p = P(a.out)
    paper = M.normalise(load(p["paper"]))
    qa = V.run(paper)
    save(p["qa"], qa)
    for k, v in R.write_all(a.out, paper, qa).items():
        print(f"WROTE {k}: {v}")
    print(f"VERDICT {qa['summary']['overall']}")
    return 0 if qa["summary"]["overall"] == "pass" else 1


def cmd_selftest(a) -> int:
    from paperkit import model as M, render_paper as R, verify_paper as V
    results = V.selftest()
    bad = [r for r in results if not r["ok"]]
    print(f"{'fault':<24}{'expected':<18}{'got'}")
    for r in results:
        print(f"{r['fault']:<24}{str(r['expected']):<18}{r.get('got')}"
              f"{'' if r['ok'] else '   <-- NO'}")
    try:
        paper = M.normalise(V._good())
        qa = V.run(paper)
        md = R.paper_md(paper, qa)
        trace = R.trace_md(paper)
        ok = ("**Figure 1.**" in md and "## Abstract" in md
              and "| `3.2mv`" in trace.replace(" %", "").lower() or "3.2" in trace)
        print(f"{'render:figure+abstract':<24}{'both present':<18}"
              f"{'ok' if ok else 'missing'}{'' if ok else '   <-- NO'}")
        if not ok:
            bad.append({"fault": "render"})
    except Exception as exc:                              # noqa: BLE001
        print(f"render failed: {exc}")
        bad.append({"fault": "render"})
    if bad:
        print(f"\nSELFTEST FAILED ({len(bad)})")
        return 1
    print("\nSELFTEST OK (numbers traceable, citations resolve, structure complete)")
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="paper", description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("init")
    p.add_argument("-o", "--out", required=True)
    p.add_argument("--title", default=None)
    p.add_argument("--from", dest="from_materials", default=None)
    p.set_defaults(func=cmd_init)
    for name, fn in (("check", cmd_check), ("export", cmd_export)):
        p = sub.add_parser(name)
        p.add_argument("out")
        p.set_defaults(func=fn)
    sub.add_parser("selftest").set_defaults(func=cmd_selftest)
    a = ap.parse_args(argv)
    return a.func(a)


if __name__ == "__main__":
    raise SystemExit(main())
