# Academic Polishing (`academic-polishing`) — Before / After Examples

> Adapted from [AIScientists-Dev/academic-humanizer](https://github.com/AIScientists-Dev/academic-humanizer/blob/main/examples/before-after.md) (MIT License, by [Jie Ding / JieGroup](https://github.com/JieGroup)), extended with Chinese academic writing examples for bilingual use.

---

## 1. Chinese Academic Paper / Mathematical Modeling Example (中文学术论文与数学建模示例)

**Before (AI 套话 + 空洞修饰 + 无量化断言):**
> 近年来，随着城市冷链物流体系的飞速发展，生鲜配送路径优化问题受到了学术界与工业界的广泛关注。值得注意的是，现有方法在面对复杂的时间窗与碳排放约束时往往存在一定的局限性。本文开创性地提出了一种全新的混合整数规划模型，并通过大量全面而深入的实验充分证明，该方法能够显著降低运输成本，不仅提升了车辆利用率，而且为未来绿色智慧物流调度奠定了坚实基础。

**After (证据绑定 + 精确中性学术表达):**
> 城市生鲜冷链配送同时受客户时间窗与制冷碳排放约束，常规路径优化模型难以兼顾成本与减排目标。本文建立带时间窗与碳排放核算的混合整数规划模型，在标准算例及 12 组车队规模与时间窗扰动场景下进行求解验证。结果表明，模型可在 1.5 s 内收敛，较传统贪心策略降低综合配送成本 14.9%（由 1291.4 元降至 1098.9 元，表 2），减少碳排放 13.6%。

**What changed**: 删去“近年来……广泛关注”“值得注意的是”“开创性地”“奠定了坚实基础”等空洞套话；将“大量全面实验”替换为具体算例与扰动组数；将“充分证明……显著降低”降格为实证表述并绑定具体数值、降幅与表号，未改动任何原始数据与结论。

---

## 2. English Academic Paper Example (英文学术论文示例)

**Before (AI tells + over-claim):**
> In recent years, graph representation learning has attracted increasing attention. In this paper, we propose a novel method and demonstrate through extensive experiments that it significantly outperforms existing approaches, paving the way for a new paradigm. To the best of our knowledge, this is the first work to delve into this crucial problem.

**After (academic-polished):**
> Existing graph methods for imbalanced node classification reweight the loss but ignore label noise. We add a noise-aware reweighting term and evaluate it on three citation benchmarks, where it improves minority-class F1 by 3–6 points over focal loss while leaving majority-class accuracy within 1 point.

**What changed**: Removed formulaic opener, *"novel"*, *"extensive"*, unquantified *"significantly"*, *"paving the way"*, and *"to the best of our knowledge"*; downgraded *"demonstrate"* to *"evaluate"*; attached a concrete range and comparator while keeping all factual claims intact.

---

## 3. Funding-Proposal Mode — NIH Specific Aims Opening (Layer 6)

**Before (vague importance, method-as-aim, dominoed aims, no feasibility):**
> Early detection of sepsis is a very important and timely problem with many applications. In this proposal we will explore whether machine learning might possibly help. Aim 1: apply our model to ICU data. Aim 2: extend Aim 1 to multi-site data. Aim 3: if Aims 1–2 succeed, run a pilot. This work will be groundbreaking and have a large impact on the field.

**After (concrete gap + falsifiable central hypothesis + parallel outcome-framed aims + feasibility):**
> Sepsis is treatable when caught early, yet bedside scores fire too late and too often, so clinicians cannot tell a true alarm from noise. **The objective of this application is** to deliver an early-warning model whose alerts are calibrated and transferable enough to act on. Our central hypothesis, supported by our preliminary single-site results (Fig. 1), is that fusing continuous vital-sign trends with routine labs detects deterioration hours earlier without raising the false-alarm rate.
> **Aim 1: Establish** the detection-vs-false-alarm limit on retrospective ICU data and a model that approaches it, with calibration quantified by a proper scoring rule.
> **Aim 2: Determine** whether adding routine labs to vital-sign trends improves early detection, and for which patient subgroups it helps or hurts.
> **Aim 3: Quantify** how alert calibration transfers across sites, using a prospectively held-out hospital.
> The aims are independent: each yields a usable result on its own. **Impact:** a calibrated, transferable early-warning tool, evaluated with two partner hospitals (letters enclosed).

**What changed**: Replaced vague importance with the concrete clinical gap; made the central hypothesis falsifiable and anchored to preliminary evidence; rewrote method-as-aims into parallel outcome-framed aims; replaced hype with concrete rigor and feasibility proof. *(In real use, cite only real supplied team records—never invent preliminary results or letters.)*
