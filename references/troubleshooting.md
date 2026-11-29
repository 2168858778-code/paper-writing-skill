# Troubleshooting: symptom → cause → action

## Setup

**`check` says `no paper.json`** — run `paper.py init -o work/ --from materials.md` first
(or `run_case.py prepare`), then fill the file. `init --from` seeds the material values
from whatever numbers the file contains.

**The material index is empty** — the file had no extractable numbers, or it was a format
the reader does not parse. Fill `materials[].values` by hand; every number in the text must
have a counterpart there.

## The verdict

**`untraceable`** — two kinds:
* `number '4.7' is not in any material` → either add a material record that carries it, or
  delete the number. This is the invented-value check; do not "fix" it by widening the
  index with numbers that were never measured.
* `abstract reports '9.9' but the results section never states it` → the abstract may only
  restate results. Move the number into the results (with its material), or drop it.

**`bad_citation`** — `no evidence and not declared as a judgement` (add evidence, or set
`judgement: true`); `citation 'ref9' has no reference entry` (add it); `missing doi`
(a citation must be checkable); `shares no content word with ref1` (the citation may be
pasted onto the wrong sentence — check it, or add the shared term to the claim);
`a 'strong' claim needs a figure, table, material or experiment` (downgrade to `moderate`
or attach the evidence); `absolute wording ('always') in a 'moderate' claim` (either the
claim is strong and needs evidence, or the wording must go); `never cited by a claim`
(remove the reference or cite it).

**`incomplete`** — the message names the missing section, declaration, figure or the
too-short/too-long paragraph, and the abstract word count.

**`not_editable`** — `sections are out of the conventional order` (reorder, or accept and
document); `figure has no integer number` (number it); `never referenced in the text as
Figure/Table N` (cite it, or remove it); `figure numbers are not 1..N` (renumber);
`mixed citation styles` (pick one).

## Rendering

**`PAPER.md` lost my heading levels** — levels come from `sections[].level`; 2 becomes
`##`, 3 becomes `###`, and the abstract is always `## Abstract`.

**Figure captions appear in the wrong place** — a caption is printed in the section named
by `figures[].section`, not where the figure is referenced.

**`TRACE.md` says `**no material**`** — that number has no counterpart in the index. It is
the same finding as `untraceable`, listed by frequency so the most-repeated invented value
is at the top.

## Workflow

**`finish` says `verdict pass` but contract fields are empty** — `finish` fills the
manuscript metrics; the contract fields are yours:
`run_case.py set manuscript=见 PAPER.md --cite sec1`.

**`run_case.py check` fails while `paper.py check` passes** — `result.json` is stale; run
`finish` again, then `set`.

**I edited a section and the check now fails** — expected if you introduced a number: the
value must exist in the materials. That is the contract working.

## Still stuck

1. `paper.py selftest` — if this fails, the environment is broken.
2. `python3 -c "import json;q=json.load(open('paper-qa.json'));print(q['summary'])"`.
3. `TRACE.md` — read the `no material` rows first; they explain most failures.
