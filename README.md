# 学术论文写作 — traceable numbers, earned citations, editable manuscript

**Challenge:** `challenge-308a6fdc` — 写作01｜学术论文写作
**Entry point:** [`SKILL.md`](SKILL.md)

A manuscript as a **contract**: a materials index holds every measured value, each number
in the text must exist in it, the abstract may only restate numbers from the results, each
claim names its evidence or is declared a judgement, and every citation resolves to a
reference with author, year and DOI that shares a content word with the claim it supports.

## Quick start

```bash
python3 scripts/paper.py init -o work/ --title "..." --from materials.md
#  ... fill work/paper.json ...
python3 scripts/paper.py check  work/
python3 scripts/paper.py export work/          # PAPER.md / CLAIMS.md / claims.tsv / TRACE.md

python3 examples/run_example.py                # fixture + 12 injected damages
```

Case directory:

```bash
python3 scripts/run_case.py prepare --input /input --output /app/output
python3 scripts/run_case.py finish  --output /app/output
python3 scripts/run_case.py set manuscript=见 PAPER.md --cite sec1 --output /app/output
python3 scripts/run_case.py check   --output /app/output
```

## Layout

| path | what |
|-|-|
| `SKILL.md` | the contract: the four checks, the schema, limits |
| `scripts/paper.py` | CLI: `init`, `check`, `export`, `selftest` |
| `scripts/run_case.py` | case runner: `prepare`, `finish`, `set`, `check` |
| `scripts/paperkit/model.py` | schema, `norm_number`/`magnitude`, `data_numbers` |
| `scripts/paperkit/verify_paper.py` | traceability, citations, completeness, editability |
| `scripts/paperkit/render_paper.py` | PAPER / CLAIMS / claims.tsv / TRACE / QA |
| `references/paper-schema.md` | every field, roles, strengths, verdict mapping |
| `references/method.md` | why these rules, and the four set by a failure |
| `references/limitations.md` · `references/troubleshooting.md` | what is not judged · symptom → action |
| `examples/make_demo.py` | a six-section manuscript and the 12 damages |
| `examples/run_example.py` | the regression gate |

## Measured, not asserted

| what | result |
|-|-|
| Fixture (6 sections, 124 words, 3 claims, 1 figure, 1 reference) | **pass**: 3/3 claims evidenced, 6 data numbers all traced, 0 warnings |
| 12 injected damages (invented number, abstract-only number, claim without evidence, missing reference entry, missing DOI, uncited reference, off-topic citation, overclaiming, missing section, missing declaration, unnumbered figure, unreferenced figure) | **12/12 caught**, each with its intended verdict |
| `paper.py selftest` | **14/14** — 12 verdicts, a clean manuscript, and the renderer |
| Exports | `PAPER.md` with abstract, four headings and `**Figure 1.**`; `claims.tsv` with a header and three rows; `TRACE.md` with every number's material source |

## The four questions

* **写得实 — traceability.** Every number in the text must exist in `materials[].values`,
  matched on the **numeric part** (`12` matches `12 samples` — string comparison made every
  correct manuscript look fabricated). And every number in the abstract must appear in the
  results: a number can be traceable yet wrong in the abstract, and that is the first thing
  a referee sees.
* **引得对 — citations.** A claim needs evidence (figure, table, material, reference) or a
  declared `judgement`; a citation needs a reference with `authors`, `year`, `doi`; the
  claim must share a content word with the cited title; a `strong` claim needs experimental
  evidence, and absolute wording (`proves`, `always`, `never`) is only allowed when it has
  it; every reference must be cited.
* **全得起来 — completeness.** Six required sections, two required declarations, at least
  one figure, a paragraph-length window and a 350-word abstract cap. Every miss is named
  rather than silently filled — filling it would be inventing what the task forbids.
* **改得动 — editability.** Sections in conventional order (reported if not), figures
  numbered `1..N` and referenced in the text, one citation style, and a rendered
  `PAPER.md` that keeps heading levels plus a `claims.tsv` for line-by-line review.

## Design decisions worth arguing about

1. **Magnitude matching, not string matching.** The index stores values as written
   (`12 samples`); the prose says `12`. Comparing strings reported the clean fixture as
   fabricating its own measurements.
2. **Structural numbers are not data.** Citation markers, author-year parentheses, DOIs,
   `Figure 3`, `Section 4` and bare years are stripped before extraction, and the
   references section is skipped. Without that, every real manuscript fails.
3. **The abstract may not introduce a number** — a free, decisive check once the index
   exists.
4. **Relevance = shared content word.** Existence of a DOI proves nothing about support;
   a word-overlap test is cheap and catches a citation pasted onto the wrong sentence.
5. **Missing parts are reported, never invented.** The skill assembles only what the
   author supplied.
6. **The checker is tested against itself.** Fourteen cases, and every rule it got wrong
   during bring-up is documented in `references/method.md` §6.

## Requirements

Python 3.9+, standard library only. No model, no network. Verified: Python 3.12.14,
Windows 11.

---

## Repository

Public: <https://github.com/2168858778-code/paper-writing-skill>

## Change log

* `1.0.0` — material index with magnitude matching, abstract-vs-results consistency,
  citation resolution with relevance and strength, structural completeness, figure and
  citation-style editability, five exports, a fixture with 12 damages, a 14-case self-test.
* fixes during bring-up: numbers compared as strings (every correct manuscript failed);
  years/DOIs/figure numbers counted as data; `_kind` compared in the singular so the
  strong-claim rule never fired; a fixture claim whose wording shared no word with its
  cited title.
