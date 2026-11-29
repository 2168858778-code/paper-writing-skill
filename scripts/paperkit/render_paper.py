"""Exports: the assembled manuscript, the claim table, and the number trace."""

from __future__ import annotations

import csv
import io
import json
import os
import re
from typing import Any

from . import model as M


def paper_md(p: dict[str, Any], qa: dict | None) -> str:
    lines = [f"# {p.get('title') or '(untitled)'}", ""]
    if qa:
        s = qa["summary"]
        lines += [f"<sub>{s['words']} words · {s['sections']} sections · "
                  f"{s['claims']} claims · {s['figures']} figure(s) · "
                  f"{s['references']} reference(s) · verdict `{s['overall']}`</sub>", ""]
    figs = {f["id"]: f for f in p.get("figures") or []}
    for s in p.get("sections") or []:
        if s["role"] == "abstract":
            lines += ["## Abstract", ""]
        else:
            lines += [f"{'#' * min(3, max(2, s.get('level') or 2))} {s.get('heading')}", ""]
        for para in s.get("paragraphs") or []:
            lines.append(para)
            lines.append("")
        for f in figs.values():
            if f.get("section") == s["id"]:
                label = "Figure" if f["kind"] == "figure" else "Table"
                lines += [f"**{label} {f.get('number')}.** {f.get('caption')}", ""]
    decl = p.get("declarations") or {}
    if any(decl.values()):
        lines += ["## Declarations", ""]
        for k, v in decl.items():
            if v:
                lines.append(f"- **{k.replace('_', ' ')}**: {v}")
        lines.append("")
    return "\n".join(lines)


def claims_tsv(p: dict[str, Any]) -> str:
    idx = M.by_id(p)
    buf = io.StringIO()
    w = csv.writer(buf, delimiter="\t", lineterminator="\n")
    w.writerow(["id", "section", "strength", "judgement", "text", "evidence",
                "evidence_kinds", "citations"])
    for c in p.get("claims") or []:
        kinds = [idx[e]["_kind"] if e in idx else "missing" for e in c["evidence"]]
        w.writerow([c["id"], c["section"], c["strength"], c["judgement"], c["text"],
                    "; ".join(c["evidence"]), "; ".join(kinds),
                    "; ".join(c["citations"])])
    return buf.getvalue()


def claims_md(p: dict[str, Any]) -> str:
    idx = M.by_id(p)
    refs = {r["id"]: r for r in p.get("references") or []}
    lines = ["# Claims, evidence and citations", "",
             "| claim | strength | evidence | citation |", "|---|---|---|---|"]
    for c in p.get("claims") or []:
        ev = ", ".join(f"{e} ({idx[e]['_kind']})" if e in idx else f"{e} (missing)"
                       for e in c["evidence"]) or ("*(judgement)*" if c["judgement"] else "**none**")
        cit = ", ".join(
            f"{k} ({refs[next((r for r in refs if r in (refs[r]['key'], r)), '')]['year']})"
            if any(k in (refs[r]["key"], r) for r in refs) else f"{k} (missing)"
            for k in c["citations"]) or "--"
        lines.append(f"| {c['id']}: {c['text'][:90]} | {c['strength']} | {ev} | {cit} |")
    return "\n".join(lines) + "\n"


def trace_md(p: dict[str, Any]) -> str:
    """Every number in the text, with the material record that carries it."""
    # index by magnitude, so "12" in the text finds the material value "12 samples"
    mats: dict[str, str] = {}
    for m in p.get("materials") or []:
        for v in m.get("values") or []:
            for key in (M.norm_number(v), M.magnitude(v)):
                if key:
                    mats.setdefault(key, m["id"])
    lines = ["# Number trace", "",
             "Every number printed in the manuscript, and the material record it comes "
             "from. A number with no source is a number the model invented.", "",
             "| number | counts | source |", "|---|---|---|"]
    seen: dict[str, int] = {}
    for s in p.get("sections") or []:
        for para in s.get("paragraphs") or []:
            for n in M.data_numbers(para):
                seen[n] = seen.get(n, 0) + 1
    for n, cnt in sorted(seen.items(), key=lambda kv: (-kv[1], kv[0])):
        src = mats.get(n) or mats.get(M.magnitude(n))
        lines.append(f"| `{n}` | {cnt} | {src or '**no material**'} |")
    return "\n".join(lines) + "\n"


def qa_md(qa: dict) -> str:
    s = qa["summary"]
    lines = ["# Manuscript QA", "", f"verdict: **{s['overall']}**", "",
             "| check | value |", "|---|---|"]
    for k in ("words", "abstract_words", "sections", "claims", "claims_with_evidence",
              "materials", "material_values", "numbers_in_text", "figures", "references"):
        lines.append(f"| {k} | {s.get(k)} |")
    if s.get("roles"):
        lines += ["", "| section role | count |", "|---|---|"]
        for r, n in s["roles"].items():
            lines.append(f"| {r} | {n} |")
    if qa.get("human_review"):
        lines += ["", "## needs a human", "", "| where | reason | action |", "|---|---|---|"]
        seen = set()
        for c in qa["human_review"]:
            if c["reason"] in seen:
                continue
            seen.add(c["reason"])
            lines.append(f"| {c['where']} | {c['reason']} | {c['action']} |")
    return "\n".join(lines) + "\n"


def write_all(outdir: str, p: dict[str, Any], qa: dict | None) -> dict[str, str]:
    os.makedirs(outdir, exist_ok=True)
    written: dict[str, str] = {}

    def put(name: str, text: str) -> None:
        path = os.path.join(outdir, name)
        with open(path, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(text)
        written[name] = path

    put("PAPER.md", paper_md(p, qa))
    put("CLAIMS.md", claims_md(p))
    put("claims.tsv", claims_tsv(p))
    put("TRACE.md", trace_md(p))
    if qa:
        put("QA.md", qa_md(qa))
        put("paper-qa.json", json.dumps(qa, ensure_ascii=False, indent=1))
    return written
