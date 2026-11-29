---
name: weekly-skill
description: >-
  Write and check a manuscript whose every number and claim can be traced: a materials
  index holds the measured values, each number in the text must exist in it, the abstract
  may only restate numbers that appear in the results, every claim names its evidence
  (figure, table, material, reference) or is declared a judgement, every citation
  resolves to a reference with author, year and DOI and shares a content word with the
  claim it supports, and the structure, figures, declarations and citation style stay
  editable. Use when a task asks to draft a paper from given materials, assemble sections
  to a template, or check a manuscript for invented values and unsupported citations.
  中文场景：学术论文写作、材料索引、结果段与图注、引用与参考文献核对、章节结构、成稿一致性复核。
---

# 学术论文写作：写得实，引得对，全得起来，改得动

| 题目要求 | 这个 skill 怎么保证 |
|---|---|
| **写得实** | 正文每个数值必须能在 `materials[].values` 里找到（按数值大小比对，`12 samples` 与正文 `12` 视为同一测量）；**摘要里的数值必须是结果段数值的子集** |
| **引得对** | 每条 claim 必须挂证据（figure/table/material/reference/experiment）或声明为 `judgement`；引用必须解析到有 author/year/DOI 的条目；claim 与被引文献标题必须**共享内容词**；绝对化措辞（prove/always/never）必须是 `strong` 且带实验证据 |
| **全得起来** | 六个必备章节（abstract/introduction/method/results/conclusion/references）+ `data_availability`/`conflicts` 声明 + ≥1 图表；缺失**逐项点名**而不是悄悄少写 |
| **改得动** | 章节顺序按学科惯例校验；图表编号必须 1..N 连续且正文至少引用一次；引用风格必须统一（`[1]` 或 author-year，不许混用） |

## 它做什么，不做什么

它**不替你想论点**。你填 `paper.json`（材料索引、章节段落、claims、图表、参考文献、声明），它：

1. 校验上面四件事；
2. 组装 `PAPER.md`（标题/各节/图注/声明，层级保留，可直接继续编辑）；
3. 输出 `CLAIMS.md` + `claims.tsv`（逐条主张→证据→引用）、`TRACE.md`（**每个数值→材料出处**，没有来源的会标出来）、`QA.md`。

## 依赖

Python 3.9+，标准库，无模型、无网络。

## 五分钟流程

```bash
python3 "$SKILL_DIR/scripts/paper.py" init -o work/ --title "..." --from materials.md
#  ... 填 work/paper.json ...
python3 "$SKILL_DIR/scripts/paper.py" check  work/
python3 "$SKILL_DIR/scripts/paper.py" export work/
```

Case 目录：

```bash
python3 "$SKILL_DIR/scripts/run_case.py" prepare --input /input --output /app/output
python3 "$SKILL_DIR/scripts/run_case.py" finish  --output /app/output
python3 "$SKILL_DIR/scripts/run_case.py" set manuscript=... --cite sec1 --output /app/output
python3 "$SKILL_DIR/scripts/run_case.py" check   --output /app/output
```

## paper.json

```jsonc
{
  "title": "...",
  "materials": [{"id": "mat1", "kind": "record", "description": "residual measurements",
                 "values": ["3.2 mV", "12 samples", "0.8 %/K", "298 K"],
                 "source": "run-2026-11-29"}],
  "sections": [{"id": "sec4", "role": "results", "heading": "3 Results", "level": 2,
                "paragraphs": ["Across 12 samples ... 3.2 mV at 298 K (Figure 1)."]}],
  "claims": [{"id": "c1", "text": "the drift coefficient stays below 0.8 %/K",
              "section": "sec4", "strength": "strong",
              "evidence": ["mat1", "fig1"], "citations": []}],
  "figures": [{"id": "fig1", "kind": "figure", "number": 1,
               "caption": "Residual against enclosure temperature.", "section": "sec4"}],
  "references": [{"id": "ref1", "key": "ref1", "authors": "Wei Li, San Zhang",
                  "year": 2020, "title": "Thermal drift in cantilever calibration",
                  "venue": "Journal of Fabricated Metrology", "doi": "10.1000/jfm.2020.12"}],
  "declarations": {"data_availability": "...", "conflicts": "none declared"}
}
```

章节 role：`abstract` `introduction` `related_work` `method` `results` `discussion`
`conclusion` `data_availability` `references`。
证据强度：`strong`（需图表/材料/实验）`moderate` `weak`。
字段字典见 `references/paper-schema.md`。

## 设计取舍

1. **数值溯源按"大小"比对，不按字符串。** 材料里写 `12 samples`、正文写 `12`，是同一个测量；字符串比对会让所有正确稿件被判造假。
2. **摘要不许引入新数字。** 这是审稿人第一眼能抓的错，也是"写得实"最锋利的判据。
3. **引用要"共享内容词"。** 作者/年份/DOI 只能证明条目存在，不能证明它支撑这句；共享内容词是最便宜的相关性检查（在 refs-skill 里也用同一条）。
4. **绝对化措辞必须有实验证据。** "always/never/prove" 出现在 `moderate` claim 里就是过度声称。
5. **引用风格统一是"改得动"的一部分**：混用 `[1]` 和 (Li, 2020) 让作者没法逐条复核。
6. **检查器对自己做测试**：12 类破坏必须各自被抓。

## 限制

* 不做文献检索、不验证 DOI 真实存在：只校验"有没有写、格式对不对、和这句相不相关"。
* 相关性是词重叠，同义词（`drift` vs `bias`）判不出相关；会误报。
* 数值比对忽略单位（`0.8 %` 与 `0.8 %/K` 都算命中）；单位一致性由方法章节 skill 负责。
* 参考文献段与年份/DOI/图表编号被排除在数值溯源之外（否则每篇都会被判造假）。
* 只支持 Markdown 成稿；Word/LaTeX 需要从 `PAPER.md` 再转。

## 出错怎么办

| 症状 | 原因 | 处理 |
|-|-|-|
| `untraceable` | 正文有材料里没有的数值，或摘要引入了结果段没有的数字 | 补材料记录，或删掉该数值；摘要只能复述结果 |
| `bad_citation` | claim 无证据 / 引用无条目 / 条目缺 DOI / 与标题无共同词 / 绝对化措辞 / 参考文献未被引用 | 按点名逐条补 |
| `incomplete` | 缺章节、缺声明、缺图表、段落过短或过长、摘要超词 | 补或拆 |
| `not_editable` | 章节顺序乱 / 图表编号不连续 / 图表未被引用 / 引用风格混用 | 调整顺序与编号 |

## 最小示例

```bash
$ python3 "$SKILL_DIR/scripts/paper.py" check work/
OK overall=pass words=124 sections=6 claims=3/3 with evidence numbers=6 materials=7 values

$ python3 examples/run_example.py
EXAMPLE OK  words=124 sections=6 claims=3 numbers=6 verdict=pass
```

*(示意输出 —— 来自 `examples/` 的样本，不是评测案例。)* 完整闭环（含 12 类破坏注入）：
`python3 examples/run_example.py`。

更多：`references/paper-schema.md`、`references/method.md`、
`references/limitations.md`、`references/troubleshooting.md`。
