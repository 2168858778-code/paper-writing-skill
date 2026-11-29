# Known limitations

Visible at run time: `paper-qa.json` (`problems`), `TRACE.md`, `QA.md`,
`result.json` → `uncertainty`.

## What is not judged

| not judged | consequence |
|---|---|
| whether the argument is sound | a well-traced but weak paper passes |
| whether the materials are the right ones | a coherent set of irrelevant records passes |
| whether a DOI exists | a well-formed but fake DOI passes |
| whether a caption matches its figure | only that a caption exists |
| writing quality | the renderer assembles the author's own sentences |

## Traceability

* Comparison is on the numeric part only: `0.8 %` and `0.8 %/K` both match a material
  value of `0.8 %/K`. Units are the method skill's job.
* A number that appears in the materials **and** somewhere else for a different reason
  passes; the check is "does this value exist in the index", not "is this the right value
  here".
* Numbers inside words are not extracted (`5fold` → `5`), and thousands separators are
  stripped (`1,200` → `1200`).
* The references section is excluded from the check, so a wrong year inside a reference is
  invisible here (the reference skill checks entries).

## Citations

* Relevance is word overlap with the reference title after stopword removal. Synonyms
  (`drift` vs `bias`) are reported as "no shared content word" even when the citation is
  correct; a very generic title can share a word with almost anything.
* Only the title is compared, not the abstract or the venue.
* `judgement: true` exempts a claim from needing evidence — it does not exempt it from
  the absolute-wording rule.
* Chinese claim text and English titles share no words by construction, so a
  Chinese-language claim citing an English paper is always reported. Add the English
  term to the claim text, or accept the warning.

## Completeness

* The six-section template is the generic one. A letter, a perspective or a dataset paper
  legitimately lacks `results`, and will be reported as incomplete.
* Paragraph length is a character count: a short but complete paragraph (a one-line
  conclusion) is reported below 20 characters, and a long results paragraph above 1800 is
  reported as one paragraph rather than a structure problem.
* The abstract cap counts Latin words plus CJK characters; the two are not commensurable.

## Editability

* Section order follows one conventional sequence; a venue that puts methods last is
  reported as deviating.
* Figure numbering must be `1..N` in declaration order; a manuscript that numbers
  figures by chapter (`1.1`) is reported.
* The citation-style detector recognises `[1]`, `[1,2]`, `[1–3]` and `(Author, 2020)`; it
  does not recognise `\cite{}`, footnotes, or numeric superscripts.

## Scale

* A few thousand words and tens of claims run instantly.
* `TRACE.md` lists every distinct data number; a manuscript with hundreds of distinct
  numbers produces a long table (that is the point, but it is long).
