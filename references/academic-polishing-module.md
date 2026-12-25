# Optional Sub-Module: Academic Polishing (`academic-polishing`)

> **Module ID**: `academic-polishing` (可选子模块：学术润色与去 AI 表达)
> **Scope**: Optional, user-selectable editing pass for academic papers, mathematical modeling reports, theses, rebuttals, and funding proposals (Chinese & English).
> **Attribution**: Adapted from [**AIScientists-Dev/academic-humanizer**](https://github.com/AIScientists-Dev/academic-humanizer) (`v0.3.3`, MIT License, created by [Jie Ding / JieGroup](https://github.com/JieGroup)), which itself builds on [blader/humanizer](https://github.com/blader/humanizer) (MIT) and [koaeraser/ARMS](https://github.com/koaeraser/ARMS).

---

## Purpose & Ethical Boundary

This optional sub-module improves the clarity, precision, and scholarly voice of AI-assisted academic manuscripts while enforcing evidence-bound rigor:
- **Never alters** any number, experimental result, equation, LaTeX macro (`\label`, `\ref`, `\eqref`, `\cite`), or reference entry.
- **Never casualizes** academic prose with conversational opinion, humor, or blog-style filler; for scientific writing, **neutral and precise *is* the human voice**.
- **Not for evading AI disclosure**: always follow the AI-use disclosure policy required by the target venue, course, or competition.

## When to Activate
Activate **only** when the user explicitly requests prose polishing / 去 AI 味 / 学术润色 / 表达降噪, or opts into the `academic-polishing` module during Step 1 intake. Skip during pure layout/compilation tasks unless requested.

## 4-Step Editing Loop
1. **Read & Classify**: Identify language (Chinese / English), document type (paper / modeling report / funding proposal), and any user-provided writing sample or target venue.
2. **Audit (before rewriting)**: List detected AI-tell patterns with locations and flag any empirical claims lacking a number, table/figure pointer, or citation.
3. **Rewrite**: Preserve paragraph structure, LaTeX syntax, numbers, equations, and citation keys verbatim; strip tells; calibrate verbs to evidence; preserve legitimate scholarly hedging.
4. **Report**: Deliver the cleaned text plus a concise change log (patterns removed, claims softened or anchored to evidence, confirmation that zero numbers/equations/citations changed).

---

## Layer 1 — General AI-Tell Catalog (EN & ZH)
Scan for and rewrite generic AI tells (respecting Layer 3 academic exceptions):
- **English tells**: inflated significance (*"marking a pivotal moment"*), superficial `-ing` tails (*"..., highlighting..."*), promotional adjectives (*rich, vibrant, groundbreaking, seamless*), vague attributions (*"experts argue"* with no cite), overused AI vocabulary (*delve, underscore, intricate, tapestry, testament, landscape, pivotal, showcase, foster, leverage, realm*), copula avoidance (*"serves as"* → *"is"*), negative parallelisms (*"not just X, but Y"*), rule-of-three padding, synonym cycling for one referent, boilerplate fillers (*"it is worth noting that"*, *"in order to"*), **overlong clause-stacked sentences (split them)**, and **em-dash overuse (recast with commas, colons, parentheses, or separate sentences)**.
- **Chinese academic tells (中文常见 AI 腔扩展)**:
  - 套话开头：`近年来，随着……的飞速发展，……受到了广泛关注` → 直接切入具体研究缺口或工程瓶颈。
  - 空洞强调：`值得注意的是`、`需要指出的是`、`不难发现`、`尤为重要的是` → 删去引导词，直接陈述事实与数据。
  - 过度拔高与堆砌修饰：`开创性地`、`全面而深入地`、`具有里程碑意义`、`显著提升了……性能`（无量化数值）→ 替换为具体降幅、误差指标与表/图索引。
  - 机械排比与连词轰炸：连续句首使用 `此外`、`同时`、`进一步地`、`与此同时`、`不仅……而且……`，以及滥用长破折号 `——` → 按逻辑合并或拆成短句。

## Layer 2 — Academic AI Tells (Remove or Fix)
1. **Over-claiming verbs**: Empirical results *show*, *indicate*, or *provide evidence*; they do not *prove* or *guarantee* universal truths (reserve `证明` strictly for mathematical theorems with formal proofs). Never write *"significantly"* / *"显著"* without a statistical test or explicit numerical magnitude.
2. **Significance hype**: Cut *"paves the way for"*, *"bridges the gap"*, *"of paramount importance"*, *"sheds light on"*, *"开辟了新范式"*, *"奠定了坚实基础"*. Name the concrete failure mode or problem addressed instead.
3. **Empty intensifiers**: Replace *"extensive/comprehensive experiments"* / *"大量全面实验"* with exact counts (e.g., *"3 类车型、8 组价格灵敏度与 4 组路段扰动场景"*).
4. **Novelty padding**: Avoid repeating *"novel"* / *"创新性地"* or *"to the best of our knowledge"* / *"首次"*. State specifically what prior models omit and what this model adds.
5. **Formulaic openers**: Cut *"In recent years..."* / *"With the rapid development of..."* / *"随着经济社会的快速发展..."*. Open with the concrete domain constraint or gap.
6. **Connective overuse**: Do not chain consecutive sentences starting with *Moreover / Furthermore / Additionally* or `此外 / 进一步地 / 与此同时`.
7. **Contribution-list cliches**: Every contribution bullet must cite a concrete metric, theorem, or artifact—not a vague restatement of the abstract.
8. **Citation dumping**: Prefer citing the 1–2 most relevant works with a phrase explaining why, rather than unexplained citation chains `[1,2,3,4,5]` where avoidable.
9. **Hedging-by-vagueness**: Cut *"somewhat"*, *"relatively"*, *"to some extent"* / *"一定程度上"*, *"较为明显"*. Quantify with numbers or ranges.
10. **Boilerplate emphasis**: Cut *"Notably,"*, *"Importantly,"*, *"It should be emphasized that"* / *"值得注意的是"*—let the evidence carry the weight.
11. **Overlong clause-stacked sentences**: Split sentences exceeding ~30 English words (or ~60–70 Chinese characters with 3+ nested clauses) into crisp single-idea sentences.

## Layer 3 — Scholarly Conventions to Preserve (Do NOT Over-Correct)
- **Evidence-tied hedging**: Keep *"suggests"*, *"is consistent with"*, *"may indicate"*, *"在当前假设下表明"*, *"与……趋势一致"* when uncertainty is genuine. Never upgrade a calibrated hedge into an over-claim.
- **Passive voice & formal academic voice**: Keep standard objective phrasing (*"Samples were normalized..."*, *"本文采用……进行求解"*).
- **First-person plural ("we" / "本文")**: Standard in papers; do not distort it.
- **Exact technical content**: Keep definitions, named algorithms/metrics, mathematical symbols, equations, LaTeX labels/references, and every citation key verbatim.

## Layer 4 — Claim ↔ Evidence Discipline
Audit every empirical sentence against two questions:
1. Is the claim anchored to a number, range, figure, table, or citation?
2. Does the verb match the strength of the evidence?

- Unbacked claim → add pointer (`表 3`, `图 2`, `式 (5)`) or soften verb.
- Verb stronger than evidence → downgrade (*"demonstrates universal superiority"* → *"reduces total cost by 7.65% on the benchmark instance, Table 4"*).
- Vague magnitude → replace with attributed numbers or ranges (`3–6%`, `降幅 7.65%`), leading with comparison against the strongest baseline.

## Layer 5 — Voice & Venue Calibration
If the user supplies prior writing samples or specifies a target venue (e.g., CUMCM / 数学建模国赛, Chinese core journal, IEEE / NeurIPS / ICLR, Nature / Science), match that register's sentence rhythm, terminology density, and opening style.

## Layer 6 — Funding-Proposal Mode (NSF / NIH / NSFC)
Only apply when editing grant/funding proposals (not standard papers):
- **Register shift**: Proposals sell **vision + feasibility**, not finished results. Keep ambitious vision framing (*"long-term goal"*, *"foundational framework"*) when backed by preliminary data, classical foundations, or team track record—do not flatten it.
- **First-pages primacy**: Concentrate editing on the opening summary / Specific Aims / 立项依据前两页 so the **hook, concrete gap, central hypothesis/idea, parallel aims, and payoff** land cleanly.
- **Proposal-specific fixes**:
  - Replace vague importance (*"very important problem"*) with the concrete cost of the gap.
  - Rewrite method-as-aim (*"Apply X to Y"*) into outcome/question-framed aims.
  - Eliminate dominoed aims (Aim 2/3 collapsing if Aim 1 fails) by phrasing aims as parallel with explicit fallbacks.
  - Enforce **Claim ↔ Feasibility**: anchor bold aims to real supplied preliminary results, citations, or methods; never invent data, publications, or collaborator letters—flag missing support to the author instead.

---

## Reference Examples
See [examples/polishing-before-after.md](../examples/polishing-before-after.md) for concrete Chinese and English before/after rewrites across papers and grant proposals.
