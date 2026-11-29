#!/usr/bin/env python3
"""End-to-end regression for the manuscript skill.

    python3 examples/run_example.py        # PASS/FAIL, exit 0/1
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
CLI = os.path.join(ROOT, "scripts", "paper.py")
sys.path.insert(0, HERE)


def run(args: list[str]) -> tuple[int, str]:
    r = subprocess.run([sys.executable, CLI] + args, capture_output=True, text=True,
                       encoding="utf-8", errors="replace")
    return r.returncode, (r.stdout or "") + (r.stderr or "")


def load(p):
    with open(p, encoding="utf-8-sig") as fh:
        return json.load(fh)


def dump(p, o):
    with open(p, "w", encoding="utf-8") as fh:
        json.dump(o, fh, ensure_ascii=False, indent=1)


def main() -> int:
    import make_demo

    fails: list[str] = []

    def check(cond, msg):
        if not cond:
            fails.append(msg)

    tmp = tempfile.mkdtemp(prefix="paper-example-")
    out = os.path.join(tmp, "out")
    os.makedirs(out, exist_ok=True)
    dump(os.path.join(out, "paper.json"), make_demo.good())

    rc, o = run(["check", out])
    print(o.strip().splitlines()[0])
    qa = load(os.path.join(out, "paper-qa.json"))
    s = qa["summary"]
    check(rc == 0, "check failed on the good manuscript")
    check(s["overall"] == "pass", f"overall {s['overall']}")
    check(s["sections"] == 6, f"{s['sections']} sections")
    check(s["claims"] == 3 and s["claims_with_evidence"] == 3, "a claim has no evidence")
    check(s["figures"] == 1 and s["references"] == 1, "figure/reference count off")
    check(s["numbers_in_text"] >= 3, "no data numbers detected at all")

    rc, o = run(["export", out])
    for f in ("PAPER.md", "CLAIMS.md", "claims.tsv", "TRACE.md", "QA.md"):
        check(os.path.exists(os.path.join(out, f)), f"{f} missing")
    md = open(os.path.join(out, "PAPER.md"), encoding="utf-8").read()
    check(md.startswith("# Two-point correction"), "PAPER.md title missing")
    check("## Abstract" in md and "**Figure 1.**" in md, "abstract or figure caption missing")
    check(md.count("## ") >= 4, "section headings were not rendered")
    trace = open(os.path.join(out, "TRACE.md"), encoding="utf-8").read()
    check("no material" not in trace, "the clean manuscript has an untraced number")
    check("3.2" in trace, "TRACE.md does not list the 3.2 mV reading")
    claims = open(os.path.join(out, "claims.tsv"), encoding="utf-8").read()
    check(claims.count("\n") == 4, "claims.tsv should have a header and three rows")

    # ---- damages ------------------------------------------------------- #
    for name, (fn, expect) in make_demo.DAMAGE.items():
        d = os.path.join(tmp, "bad_" + name)
        os.makedirs(d, exist_ok=True)
        dump(os.path.join(d, "paper.json"), make_demo.damage(fn))
        rc, _ = run(["check", d])
        got = load(os.path.join(d, "paper-qa.json"))["summary"]["overall"]
        caught = rc != 0 and got == expect
        print(f"damage {name:<24} caught: {'yes' if caught else 'NO'} ({got}, want {expect})")
        check(caught, f"damage {name} gave {got}, wanted {expect}")

    if fails:
        print("\nEXAMPLE FAILED")
        for f in fails:
            print("  - " + f)
        return 1
    print(f"\nEXAMPLE OK  words={s['words']} sections={s['sections']} claims={s['claims']} "
          f"numbers={s['numbers_in_text']} verdict={s['overall']}")
    print(f"artifacts: {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
