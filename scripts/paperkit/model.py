"""The paper file: materials, claims, sections, figures and references.

Two properties carry the topic's first requirement (写得实) mechanically:

* every number in the draft must be traceable to a `materials[]` record, so a value the
  model invented has nowhere to point;
* every number in the abstract must also appear in the results, which is the failure a
  referee finds first when an abstract is written from memory.

Claims carry their evidence ids, so "结论来自给定材料" is a lookup rather than a promise.
"""

from __future__ import annotations

import json
import re
from typing import Any

SECTION_ROLES = ("abstract", "introduction", "related_work", "method", "results",
                 "discussion", "conclusion", "data_availability", "references")
REQUIRED_ROLES = ("abstract", "introduction", "method", "results", "conclusion",
                  "references")
EVIDENCE_KINDS = ("figure", "table", "material", "reference", "experiment")
STRENGTHS = ("strong", "moderate", "weak")

NUM = re.compile(r"(?<![A-Za-z])[-+]?\d+(?:[.,]\d+)?(?:\s*[%‰])?(?:\s*/\s*[A-Za-z]+)?")
ABSOLUTE = re.compile(r"\b(?:prove[sd]?|always|never|all|none|cannot|impossible|"
                      r"guarantee[sd]?|definitively|unambiguously)\b", re.I)


def norm_number(s: str) -> str:
    t = (s or "").strip().replace("\u2212", "-").replace(",", "")
    m = re.match(r"^([-+]?\d+(?:\.\d+)?)\s*(.*)$", t)
    if not m:
        return re.sub(r"\s+", "", t).lower()
    num = float(m.group(1))
    unit = re.sub(r"\s+", "", m.group(2)).lower().replace("‰", "%")
    return f"{num:g}{unit}"


def numbers(text: str) -> list[str]:
    return [norm_number(m.group(0)) for m in NUM.finditer(text or "")]


# numbers that are structural or bibliographic, not data
_STRIP = [
    r"\[\d+(?:[,\u2013-]\d+)*\]",                 # [12] citation markers
    r"\([A-Z][A-Za-z-]+(?: et al\.?)?,?\s*\d{4}\)",  # (Li et al., 2020)
    r"\bdoi:\s*\S+", r"\b10\.\d{4,9}/\S+",       # DOIs
    r"\b(?:Figure|Fig\.?|Table|Eq\.?|Equation|Section|Appendix)\s*\d+\w*",
    r"\b19\d{2}\b", r"\b20\d{2}\b",               # bare years
]


def data_numbers(text: str) -> list[str]:
    """Numbers that carry data: strips citations, DOIs, figure numbers and years.

    A year in a reference list or a figure number is not a measurement, and counting it
    as one made every manuscript look untraceable.
    """
    t = text or ""
    for rx in _STRIP:
        t = re.sub(rx, " ", t)
    return numbers(t)


def magnitude(value: str) -> str:
    """The numeric part of a value, so '12 samples' and '12' are the same measurement.

    Units are checked by the method-section skill; here the question is only whether the
    number exists in the materials at all.
    """
    m = re.match(r"^([-+]?\d+(?:\.\d+)?)", (value or "").strip().replace(",", ""))
    if not m:
        return ""
    return f"{float(m.group(1)):g}"


def magnitudes(values) -> set[str]:
    return {m for m in (magnitude(v) for v in values) if m}


def tokens(text: str) -> set[str]:
    stop = {"the", "a", "an", "of", "in", "on", "for", "and", "with", "to", "by",
            "from", "at", "as", "is", "are", "be", "we", "our", "this", "that",
            "results", "method", "paper", "study"}
    return {w for w in re.findall(r"[A-Za-z\u4e00-\u9fff]{2,}", (text or "").lower())
            if w not in stop}


def load(path: str) -> dict[str, Any]:
    with open(path, encoding="utf-8-sig") as fh:
        return normalise(json.load(fh))


def normalise(raw: dict[str, Any]) -> dict[str, Any]:
    out = dict(raw)
    out["title"] = (raw.get("title") or "").strip()
    out["materials"] = [{"id": str(m.get("id") or f"mat{i}"),
                         "kind": (m.get("kind") or "record").strip().lower(),
                         "description": (m.get("description") or "").strip(),
                         "values": [str(v) for v in (m.get("values") or [])],
                         "source": (m.get("source") or "").strip()}
                        for i, m in enumerate(raw.get("materials") or [], 1)]
    out["sections"] = [{"id": str(s.get("id") or f"sec{i}"),
                        "role": (s.get("role") or "").strip().lower(),
                        "heading": (s.get("heading") or "").strip(),
                        "level": int(s.get("level") or 2),
                        "paragraphs": [str(p).strip() for p in (s.get("paragraphs") or [])
                                       if str(p).strip()]}
                       for i, s in enumerate(raw.get("sections") or [], 1)]
    out["claims"] = [{"id": str(c.get("id") or f"c{i}"),
                      "text": (c.get("text") or "").strip(),
                      "section": str(c.get("section") or ""),
                      "strength": (c.get("strength") or "moderate").strip().lower(),
                      "evidence": [str(e) for e in (c.get("evidence") or [])],
                      "judgement": bool(c.get("judgement")),
                      "citations": [str(x) for x in (c.get("citations") or [])]}
                     for i, c in enumerate(raw.get("claims") or [], 1)]
    out["figures"] = [{"id": str(f.get("id") or f"fig{i}"),
                       "kind": (f.get("kind") or "figure").strip().lower(),
                       "number": f.get("number"),
                       "caption": (f.get("caption") or "").strip(),
                       "section": str(f.get("section") or "")}
                      for i, f in enumerate(raw.get("figures") or [], 1)]
    out["references"] = [{"id": str(r.get("id") or f"ref{i}"),
                          "key": str(r.get("key") or r.get("id") or f"ref{i}"),
                          "authors": (r.get("authors") or "").strip(),
                          "year": r.get("year"),
                          "title": (r.get("title") or "").strip(),
                          "venue": (r.get("venue") or "").strip(),
                          "doi": (r.get("doi") or "").strip()}
                         for i, r in enumerate(raw.get("references") or [], 1)]
    out["declarations"] = {k: (raw.get("declarations") or {}).get(k)
                           for k in ("data_availability", "funding", "conflicts",
                                     "author_contributions", "ethics")}
    return out


def scaffold(title: str = "") -> dict[str, Any]:
    return normalise({
        "title": title,
        "materials": [{"id": "mat1", "kind": "record", "description": "",
                       "values": [], "source": ""}],
        "sections": [{"id": "sec1", "role": "abstract", "heading": "Abstract",
                      "level": 2, "paragraphs": [""]}],
        "claims": [{"id": "c1", "text": "", "section": "sec1", "strength": "moderate",
                    "evidence": [], "judgement": False, "citations": []}],
        "figures": [],
        "references": [],
        "declarations": {"data_availability": "", "funding": "",
                         "conflicts": "", "author_contributions": "", "ethics": ""},
    })


def by_id(p: dict[str, Any]) -> dict[str, dict]:
    out = {}
    for kind in ("materials", "sections", "claims", "figures", "references"):
        for item in p.get(kind) or []:
            out[item["id"]] = {**item, "_kind": kind}
    return out


def material_numbers(p: dict[str, Any]) -> set[str]:
    """Every value the given materials actually contain."""
    out: set[str] = set()
    for m in p.get("materials") or []:
        for v in m.get("values") or []:
            out.add(norm_number(v))
        out.update(numbers(m.get("description") or ""))
    return out


def section_text(p: dict[str, Any], role: str) -> str:
    return "\n\n".join(" ".join(s.get("paragraphs") or [])
                       for s in p.get("sections") or [] if s.get("role") == role)


def all_text(p: dict[str, Any]) -> str:
    return "\n\n".join(" ".join(s.get("paragraphs") or [])
                       for s in p.get("sections") or [])
