# How it works, and why each rule is what it is

## 1. Numbers are a lookup, not a promise

The topic's first requirement is that values come from the given materials. That is
checkable only if the materials are data: `materials[].values` holds what the records
actually contain, and every number in the draft must match one of them.

The comparison is on the **numeric part**: `12` in the prose matches `12 samples` in the
index. The first version compared normalised strings, so every correct manuscript was
reported as fabricating `12` — the index said `12samples`. Units are a separate concern
(the method-section skill checks them) and conflating the two made the check useless.

## 2. The abstract may not introduce a number

Every number in the abstract must also appear in the results section. This is the single
most referee-visible inconsistency, and it is free to check once §1 exists. A number can
be traceable to a material and still be wrong in the abstract — "9.9 mV" taken from a
different run — and this rule catches exactly that.

Structural numbers are excluded before extraction: citation markers `[1]`, author-year
parentheses, DOIs, `Figure 3`/`Table 2`/`Section 4` references, and bare years. The
references section is skipped entirely; a year in a bibliography is not a measurement.

> That exclusion list was built from a failure: with a naive `\d+` extractor, the
> reference list's `2020` and the figure number `1` made a clean manuscript untraceable.

## 3. A citation has to support its sentence

Three layers, cheapest first:

1. **existence** — the key resolves to a reference with `authors`, `year`, `doi`;
2. **relevance** — the claim and the reference title share at least one content word
   (stopwords removed). This is the same heuristic the reference-management skill uses;
   it catches a citation pasted to the wrong sentence;
3. **strength** — a `strong` claim must have a figure, table, material or experiment, and
   absolute wording (`proves`, `always`, `never`) is only allowed on a `strong` claim.

Every reference must also be cited by some claim: a bibliography entry nobody cites is
decoration, and the topic explicitly asks to identify it.

## 4. Completeness is a named list

Six required sections, two required declarations, at least one figure, a title, a
paragraph-length window (20–1800 characters) and an abstract cap (350 words). Each miss is
its own message, so the fix list reads like a checklist. A missing section is **reported**,
never silently filled — filling it would be the model writing what it was asked not to
invent.

## 5. Editability

* Conventional section order, reported when deviated from rather than refused (venues
  differ, but the author should know).
* Figure numbers must be `1..N` and each must be referenced as `Figure N`/`Fig. N`/
  `Table N` in the text — an unreferenced figure is the classic "orphan".
* One citation style: `[1]`-style and author-year cannot both appear.
* The rendered `PAPER.md` keeps heading levels so the author can continue in Markdown,
  and `claims.tsv` exists so every claim can be reviewed line by line.

## 6. Rules set by a failure

1. **String comparison for numbers** — see §1.
2. **Years, DOIs and figure numbers counted as data** — see §2.
3. **`_kind` is the plural collection name** (`materials`, not `material`), so the
   "strong claim needs experimental evidence" rule never fired; the self-test caught it.
4. **The fixture's claim shared no word with its cited title** — the relevance rule was
   right and the fixture was wrong; the claim now says "prior work on thermal drift".

## 7. What is not measured, on purpose

Whether the argument is any good, whether the materials are the right ones, whether the
references exist. The tool proves traceability, citation hygiene, structural completeness
and editability. The science stays with the author — and `TRACE.md` is written so the
author can audit the numbers in a minute.
