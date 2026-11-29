"""Verification: is the manuscript traceable, cited, complete and editable?

  写得实  traceability  every number in the draft exists in the materials, and every
                       number in the abstract also appears in the results
  引得对  citation      every claim's citations resolve to a reference with author, year
                       and DOI, and the claim shares a content word with that title
  全得起来 completeness  the required sections and declarations are present; missing ones
                       are named instead of omitted
  改得动  editability   heading levels are ordered, figures are numbered consecutively,
                       every figure is referenced, and citations use one bracketed style
"""

from __future__ import annotations

import copy
import json
import re
from typing import Any

from . import model as M

MAX_ABSTRACT_WORDS = 350
MIN_PARAGRAPH = 20
MAX_PARAGRAPH = 1800
CITE_STYLE = re.compile(r"\[\d+(?:[,\u2013-]\d+)*\]|\([A-Z][A-Za-z-]+(?:\s+et al\.?)?,?\s*\d{4}\)")


def _words(s: str) -> int:
    latin = len(re.findall(r"[A-Za-z0-9][A-Za-z0-9'\-]*", s or ""))
    cjk = len(re.findall(r"[\u4e00-\u9fff]", s or ""))
    return latin + cjk


def run(p: dict[str, Any]) -> dict[str, Any]:
    problems: dict[str, list[str]] = {k: [] for k in
                                      ("traceability", "citation", "completeness",
                                       "editability")}
    idx = M.by_id(p)
    bodies = {s["id"]: " ".join(s.get("paragraphs") or [])
              for s in p.get("sections") or []}
    mats = M.material_numbers(p)
    mats_mag = M.magnitudes(mats)

    # ---- 写得实 ---------------------------------------------------------- #
    for s in p.get("sections") or []:
        if s["role"] == "references":
            continue                      # years and DOIs live here by nature
        for i, para in enumerate(s.get("paragraphs") or [], 1):
            for n in M.data_numbers(para):
                if n in mats or M.magnitude(n) in mats_mag:
                    continue
                problems["traceability"].append(
                    f"{s['id']} paragraph {i}: number {n!r} is not in any material")
    abs_nums = set(M.data_numbers(M.section_text(p, "abstract")))
    res_nums = set(M.data_numbers(M.section_text(p, "results")))
    for n in sorted(abs_nums - res_nums):
        problems["traceability"].append(
            f"abstract reports {n!r} but the results section never states it")

    # ---- 引得对 ---------------------------------------------------------- #
    refs = {r["id"]: r for r in p.get("references") or []}
    for c in p.get("claims") or []:
        if not c["evidence"] and not c["judgement"]:
            problems["citation"].append(
                f"{c['id']}: no evidence and not declared as a judgement")
        for e in c["evidence"]:
            if e not in idx:
                problems["citation"].append(f"{c['id']}: evidence {e!r} does not exist")
        for key in c["citations"]:
            ref = next((r for r in refs.values() if key in (r["key"], r["id"])), None)
            if not ref:
                problems["citation"].append(
                    f"{c['id']}: citation {key!r} has no reference entry")
                continue
            for f in ("authors", "year", "doi"):
                if not ref.get(f):
                    problems["citation"].append(
                        f"{ref['id']}: missing {f} (a citation must be checkable)")
            shared = M.tokens(c["text"]) & M.tokens(ref["title"])
            if not shared:
                problems["citation"].append(
                    f"{c['id']}: shares no content word with {ref['id']} "
                    f"({ref['title'][:50]!r}) -- check that it supports the claim")
        if c["strength"] not in M.STRENGTHS:
            problems["citation"].append(f"{c['id']}: strength {c['strength']!r} not allowed")
        # _kind is the plural collection name
        if c["strength"] == "strong" and not any(
                e in idx and idx[e]["_kind"] in ("figures", "tables", "materials",
                                                 "experiments")
                for e in c["evidence"]):
            problems["citation"].append(
                f"{c['id']}: a `strong` claim needs a figure, table, material or experiment")
        if M.ABSOLUTE.search(c["text"]) and c["strength"] != "strong":
            problems["citation"].append(
                f"{c['id']}: absolute wording ({M.ABSOLUTE.search(c['text']).group(0)!r}) "
                f"in a `{c['strength']}` claim -- overclaiming")
    # every reference must be cited somewhere
    cited = {k for c in p.get("claims") or [] for k in c["citations"]}
    for r in refs.values():
        if r["key"] not in cited and r["id"] not in cited:
            problems["citation"].append(f"{r['id']}: never cited by a claim (decorative)")

    # ---- 全得起来 -------------------------------------------------------- #
    roles = {s["role"] for s in p.get("sections") or []}
    for role in M.REQUIRED_ROLES:
        if role not in roles:
            problems["completeness"].append(f"missing section: {role}")
    for s in p.get("sections") or []:
        if s["role"] not in M.SECTION_ROLES:
            problems["completeness"].append(f"{s['id']}: unknown role {s['role']!r}")
        if not s.get("paragraphs"):
            problems["completeness"].append(f"{s['id']}: no paragraphs")
        for i, para in enumerate(s.get("paragraphs") or [], 1):
            if len(para) < MIN_PARAGRAPH:
                problems["completeness"].append(
                    f"{s['id']} paragraph {i}: shorter than {MIN_PARAGRAPH} characters")
            if len(para) > MAX_PARAGRAPH:
                problems["completeness"].append(
                    f"{s['id']} paragraph {i}: longer than {MAX_PARAGRAPH} characters")
    abstract_words = _words(M.section_text(p, "abstract"))
    if abstract_words > MAX_ABSTRACT_WORDS:
        problems["completeness"].append(
            f"abstract is {abstract_words} words (limit {MAX_ABSTRACT_WORDS})")
    if not (p.get("title") or "").strip():
        problems["completeness"].append("no title")
    for k in ("data_availability", "conflicts"):
        if not (p.get("declarations") or {}).get(k):
            problems["completeness"].append(f"declaration missing: {k}")
    if not p.get("figures"):
        problems["completeness"].append("no figures or tables at all")

    # ---- 改得动 ---------------------------------------------------------- #
    order = [s["role"] for s in p.get("sections") or []]
    rank = {r: i for i, r in enumerate(M.SECTION_ROLES)}
    ranks = [rank.get(r, 99) for r in order]
    if ranks != sorted(ranks):
        problems["editability"].append(
            "sections are out of the conventional order: " + " → ".join(order))
    nums = []
    for f in p.get("figures") or []:
        n = f.get("number")
        if not isinstance(n, int):
            problems["editability"].append(f"{f['id']}: figure has no integer number")
        else:
            nums.append(n)
        if not f.get("caption"):
            problems["editability"].append(f"{f['id']}: no caption")
        blob = " ".join(bodies.values())
        marker = re.compile(rf"\b(?:Figure|Fig\.?|Table)\s*{n}\b", re.I) if isinstance(n, int) else None
        if marker and not marker.search(blob):
            problems["editability"].append(
                f"{f['id']}: never referenced in the text as Figure/Table {n}")
    if nums and nums != list(range(1, len(nums) + 1)):
        problems["editability"].append(f"figure numbers are not 1..N: {nums}")
    blob = M.all_text(p)
    styles = {("bracket" if s.startswith("[") else "author-year")
              for s in CITE_STYLE.findall(blob)}
    if len(styles) > 1:
        problems["editability"].append(
            f"mixed citation styles in the text: {sorted(styles)}")

    problems = {k: list(dict.fromkeys(v)) for k, v in problems.items()}
    summary = {
        "title": p.get("title"),
        "sections": len(p.get("sections") or []),
        "roles": {r: sum(1 for s in p.get("sections") or [] if s["role"] == r)
                  for r in M.SECTION_ROLES
                  if any(s["role"] == r for s in p.get("sections") or [])},
        "words": sum(_words(" ".join(s.get("paragraphs") or []))
                     for s in p.get("sections") or []),
        "abstract_words": abstract_words,
        "materials": len(p.get("materials") or []),
        "material_values": len(mats),
        "claims": len(p.get("claims") or []),
        "claims_with_evidence": sum(1 for c in p.get("claims") or []
                                    if c["evidence"] or c["judgement"]),
        "references": len(p.get("references") or []),
        "figures": len(p.get("figures") or []),
        "numbers_in_text": len(set(M.data_numbers(blob))),
        "problems": {k: len(v) for k, v in problems.items()},
    }
    summary["overall"] = _overall(summary)
    return {"schema": "paper-qa/1.0", "summary": summary, "problems": problems,
            "human_review": _checklist(problems)}


def _overall(s: dict) -> str:
    p = s["problems"]
    if p["traceability"]:
        return "untraceable"
    if p["citation"]:
        return "bad_citation"
    if p["completeness"]:
        return "incomplete"
    if p["editability"]:
        return "not_editable"
    return "pass"


def _checklist(problems: dict[str, list[str]]) -> list[dict]:
    action = {
        "traceability": "quote the material value, or delete the number; the abstract must "
                        "restate a result, not introduce one",
        "citation": "add the reference with author/year/DOI, cite the claim that needs it, "
                    "or declare the sentence as a judgement",
        "completeness": "add the missing section, declaration, figure or paragraph",
        "editability": "restore the conventional section order, renumber figures 1..N, "
                       "reference each one, and use one citation style",
    }
    out = []
    for kind, items in problems.items():
        for it in items[:30]:
            out.append({"where": it.split(":")[0], "reason": it, "action": action[kind]})
    return out


# --------------------------------------------------------------------------- #
# self-test
# --------------------------------------------------------------------------- #

def _good() -> dict:
    return M.normalise({
        "title": "Two-point correction for thermally drifting cantilevers",
        "materials": [
            {"id": "mat1", "kind": "record", "description": "residual measurements",
             "values": ["3.2 mV", "12 samples", "0.8 %/K", "298 K", "280 K", "340 K"],
             "source": "run-2026-11-29"},
            {"id": "mat2", "kind": "record", "description": "device count", "values": ["3"],
             "source": "lab notebook"},
        ],
        "sections": [
            {"id": "sec1", "role": "abstract", "heading": "Abstract", "level": 2,
             "paragraphs": ["Thermal drift biases cantilever calibration. We apply a "
                            "two-point correction to 12 samples and report a residual of "
                            "3.2 mV at 298 K, within the readout resolution."]},
            {"id": "sec2", "role": "introduction", "heading": "1 Introduction", "level": 2,
             "paragraphs": ["A calibration performed at one temperature is biased at "
                            "another, and prior work assumes a stabilised enclosure [1]."]},
            {"id": "sec3", "role": "method", "heading": "2 Method", "level": 2,
             "paragraphs": ["Three cantilevers were ramped from 280 K to 340 K and a "
                            "first-order fit was applied to each trace."]},
            {"id": "sec4", "role": "results", "heading": "3 Results", "level": 2,
             "paragraphs": ["Across 12 samples the drift coefficient stays below 0.8 %/K, "
                            "and the residual reaches 3.2 mV at 298 K (Figure 1)."]},
            {"id": "sec5", "role": "conclusion", "heading": "4 Conclusion", "level": 2,
             "paragraphs": ["Two-point correction removes most of the drift in a short run "
                            "without a stabilised enclosure."]},
            {"id": "sec6", "role": "references", "heading": "References", "level": 2,
             "paragraphs": ["[1] Wei Li, San Zhang. Thermal drift in cantilever "
                            "calibration. Journal of Fabricated Metrology, 2020. "
                            "doi:10.1000/jfm.2020.12"]},
        ],
        "claims": [
            {"id": "c1", "text": "the drift coefficient stays below 0.8 %/K across 12 samples",
             "section": "sec4", "strength": "strong", "evidence": ["mat1", "fig1"],
             "citations": []},
            {"id": "c2", "text": "two-point correction removes most of the thermal drift",
             "section": "sec5", "strength": "moderate", "evidence": ["mat1"]},
            {"id": "c3", "text": "prior work on thermal drift assumes a stabilised "
                                 "enclosure",
             "section": "sec2", "strength": "moderate", "evidence": ["ref1"],
             "citations": ["ref1"]},
        ],
        "figures": [{"id": "fig1", "kind": "figure", "number": 1,
                     "caption": "Residual against enclosure temperature for three devices.",
                     "section": "sec4"}],
        "references": [{"id": "ref1", "key": "ref1", "authors": "Wei Li, San Zhang",
                        "year": 2020, "title": "Thermal drift in cantilever calibration",
                        "venue": "Journal of Fabricated Metrology",
                        "doi": "10.1000/jfm.2020.12"}],
        "declarations": {"data_availability": "raw logs available on request",
                         "conflicts": "none declared"},
    })


def selftest() -> list[dict]:
    base = run(_good())
    out = [{"fault": "none", "expected": "pass", "got": base["summary"]["overall"],
            "ok": base["summary"]["overall"] == "pass"}]

    def mutate(fn):
        p = copy.deepcopy(_good())
        fn(p)
        return run(M.normalise(p))

    cases = [
        ("invented_number", lambda p: p["sections"][3]["paragraphs"].append(
            "The coefficient is 4.7 %/K in every device."), "untraceable"),
        ("abstract_new_number", lambda p: p["sections"][0]["paragraphs"].append(
            "The residual is 9.9 mV at 340 K."), "untraceable"),
        ("claim_without_evidence", lambda p: p["claims"][1].update({"evidence": []}),
         "bad_citation"),
        ("missing_reference", lambda p: p["claims"][2].update({"citations": ["ref9"]}),
         "bad_citation"),
        ("reference_without_doi", lambda p: p["references"][0].update({"doi": ""}),
         "bad_citation"),
        ("uncited_reference", lambda p: p["claims"][2].update(
            {"citations": [], "evidence": ["mat1"]}), "bad_citation"),
        ("off_topic_citation", lambda p: p["references"][0].update(
            {"title": "Quantum chromodynamics and quark confinement"}), "bad_citation"),
        ("overclaim", lambda p: p["claims"][1].update(
            {"text": "two-point correction always removes all thermal drift"}), "bad_citation"),
        ("missing_section", lambda p: p["sections"].pop(4), "incomplete"),
        ("missing_declaration", lambda p: p["declarations"].update(
            {"data_availability": ""}), "incomplete"),
        ("figure_unnumbered", lambda p: p["figures"][0].update({"number": None}),
         "not_editable"),
        ("figure_unreferenced", lambda p: p["sections"][3]["paragraphs"].__setitem__(
            0, "Across 12 samples the drift coefficient stays below 0.8 %/K, and the "
               "residual reaches 3.2 mV at 298 K."), "not_editable"),
    ]
    for name, fn, expect in cases:
        try:
            got = mutate(fn)["summary"]["overall"]
        except Exception as exc:                          # noqa: BLE001
            got = f"crash:{type(exc).__name__}"
        out.append({"fault": name, "expected": expect, "got": got, "ok": got == expect})
    return out
