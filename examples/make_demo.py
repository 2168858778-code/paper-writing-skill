#!/usr/bin/env python3
"""The fixture: a six-section manuscript with three claims and one figure.

The good manuscript lives in `paperkit.verify_paper._good()` so the self-test and the
example cannot drift apart.

    python3 examples/make_demo.py --out DIR
"""

from __future__ import annotations

import argparse
import copy
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "scripts"))

from paperkit import model as M       # noqa: E402
from paperkit import verify_paper as V  # noqa: E402


def good() -> dict:
    return M.normalise(V._good())


def damage(fn) -> dict:
    p = copy.deepcopy(V._good())
    fn(p)
    return M.normalise(p)


DAMAGE = {
    "invented_number": (
        lambda p: p["sections"][3]["paragraphs"].append(
            "The coefficient is 4.7 %/K in every device."), "untraceable"),
    "abstract_new_number": (
        lambda p: p["sections"][0]["paragraphs"].append(
            "The residual is 9.9 mV at 340 K."), "untraceable"),
    "claim_without_evidence": (
        lambda p: p["claims"][1].update({"evidence": []}), "bad_citation"),
    "missing_reference": (
        lambda p: p["claims"][2].update({"citations": ["ref9"]}), "bad_citation"),
    "reference_without_doi": (
        lambda p: p["references"][0].update({"doi": ""}), "bad_citation"),
    "uncited_reference": (
        lambda p: p["claims"][2].update({"citations": [], "evidence": ["mat1"]}),
        "bad_citation"),
    "off_topic_citation": (
        lambda p: p["references"][0].update(
            {"title": "Quantum chromodynamics and quark confinement"}), "bad_citation"),
    "overclaim": (
        lambda p: p["claims"][1].update(
            {"text": "two-point correction always removes all thermal drift"}), "bad_citation"),
    "missing_section": (lambda p: p["sections"].pop(4), "incomplete"),
    "missing_declaration": (
        lambda p: p["declarations"].update({"data_availability": ""}), "incomplete"),
    "figure_unnumbered": (
        lambda p: p["figures"][0].update({"number": None}), "not_editable"),
    "figure_unreferenced": (
        lambda p: p["sections"][3]["paragraphs"].__setitem__(
            0, "Across 12 samples the drift coefficient stays below 0.8 %/K, and the "
               "residual reaches 3.2 mV at 298 K."), "not_editable"),
}


def build(outdir: str) -> str:
    os.makedirs(outdir, exist_ok=True)
    p = os.path.join(outdir, "paper.json")
    with open(p, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(good(), fh, ensure_ascii=False, indent=1)
    return p


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.path.dirname(os.path.abspath(__file__)))
    a = ap.parse_args()
    print(f"wrote {build(a.out)}")
    print(f"{len(DAMAGE)} damages available to run_example")
