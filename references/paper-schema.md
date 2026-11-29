# paper.json — fields, rules and exports

## `materials[]` — the only source of numbers

| field | type | req | meaning |
|-|-|-|-|
| `id` | string | ✔ | `mat1`, … |
| `kind` | string | | `record` · `code_output` · `interview` · `survey` · `figure_data` |
| `description` | string | | what the record is; numbers in it also count as values |
| `values[]` | string[] | ✔ | the measured values **as written**, with units |
| `source` | string | ✔ | file, log, or notebook page |

A number in the manuscript is traceable when its **numeric part** matches a material
value: `12` in the text matches `12 samples` in the index. Units are not compared here.

## `sections[]`

| field | type | req | meaning |
|-|-|-|-|
| `id` | string | ✔ | `sec1`, … |
| `role` | string | ✔ | see the roles below |
| `heading` | string | ✔ | the printed heading |
| `level` | int | | 2 = `##`, 3 = `###` |
| `paragraphs[]` | string[] | ✔ | the prose, one string per paragraph |

Roles and their conventional order:

`abstract` → `introduction` → `related_work` → `method` → `results` → `discussion` →
`conclusion` → `data_availability` → `references`

Required: `abstract`, `introduction`, `method`, `results`, `conclusion`, `references`.
Violating the order is reported, not refused — some venues differ — but the deviation is
printed so the author decides.

## `claims[]`

| field | type | req | meaning |
|-|-|-|-|
| `id` | string | ✔ | `c1`, … |
| `text` | string | ✔ | the sentence as printed |
| `section` | string | ✔ | the section it appears in |
| `strength` | string | ✔ | `strong` · `moderate` · `weak` |
| `evidence[]` | string[] | ✔ (or `judgement`) | figure / table / material / reference ids |
| `judgement` | bool | | true when the sentence is the authors' opinion |
| `citations[]` | string[] | | reference keys cited by this claim |

Rules:

* a `strong` claim needs a `figure`, `table`, `material` or `experiment` in its evidence —
  a reference alone is someone else's result;
* absolute wording (`proves`, `always`, `never`, `all`, `cannot`, `guarantee`, …) is only
  allowed on a `strong` claim, otherwise it is overclaiming;
* every citation must resolve to a reference that has `authors`, `year` and `doi`;
* the claim must share at least one content word with the cited title — a cheap relevance
  check, the same one used by the reference skill;
* every reference must be cited by at least one claim (an uncited entry is decorative).

## `figures[]`

| field | type | req | meaning |
|-|-|-|-|
| `id` | string | ✔ | `fig1`, … |
| `kind` | string | ✔ | `figure` · `table` |
| `number` | int | ✔ | printed as `Figure N` / `Table N` |
| `caption` | string | ✔ | the caption |
| `section` | string | ✔ | where it is placed |

Numbers must be `1..N` in order, and each one must be referenced in the text
(`Figure 3`, `Fig. 3`, `Table 2`).

## `references[]`

| field | type | req | meaning |
|-|-|-|-|
| `id` / `key` | string | ✔ | the citation key |
| `authors` | string | ✔ | as printed |
| `year` | int | ✔ | |
| `title` | string | ✔ | used for the relevance check |
| `venue` | string | | journal or conference |
| `doi` | string | ✔ | a citation must be checkable |

## `declarations{}`

`data_availability` ✔ · `conflicts` ✔ · `funding` · `author_contributions` · `ethics`

## Checks and verdicts

| verdict | triggered by |
|-|-|
| `untraceable` | a number in the text with no material value, or an abstract number absent from the results |
| `bad_citation` | claim without evidence, unresolvable citation, missing DOI, no shared content word, overclaiming, uncited reference |
| `incomplete` | missing section / declaration / figure, paragraph below 20 or above 1800 characters, abstract over 350 words |
| `not_editable` | section order deviates, figure numbers not `1..N`, figure never referenced, mixed citation styles |
| `pass` | none of the above |

## Exports

| file | content |
|-|-|
| `PAPER.md` | the manuscript: title, sections with their headings, figure captions, declarations |
| `CLAIMS.md` | claim → strength → evidence (with kind) → citation (with year) |
| `claims.tsv` | the same, tab-separated, for line-by-line review |
| `TRACE.md` | every data number, how many times it appears, and the material it came from |
| `QA.md` / `paper-qa.json` | verdict, counts, section roles, and the fix list |
