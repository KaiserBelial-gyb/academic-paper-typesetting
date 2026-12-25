---
name: academic-paper-typesetting
description: >-
  End-to-end Chinese academic paper, mathematical modeling, course design, and
  lab report typesetting workflow built on Paper Template (XeLaTeX + bundled
  SimSun/SimHei/SimKai/SimFang fonts), publication-grade vector Matplotlib
  charting, optional academic prose polishing (de-AI / evidence-bound editing),
  cover/division-page PDF post-processing, and native editable .docx export.
  Use when the user asks to typeset, polish, de-AI-edit, visualize, compile,
  merge covers, add a team division page, or export a clean PDF or Word (.docx)
  academic paper or report.
---

# Academic Paper Typesetting & Dual-Format Delivery Workflow

This skill packages a complete, repeatable pipeline for producing publication-grade Chinese academic papers, mathematical modeling papers, course design reports, and lab reports — outputting **pure-vector XeLaTeX PDF** and/or **native editable Microsoft Word (`.docx`)** from a single clean source.

## Bundled Assets

- **Template (XeLaTeX)**: [resources/paper_template/](./resources/paper_template/) — Patched Paper Template with offline Chinese fonts (`simsun.ttc`, `simhei.ttf`, `simkai.ttf`, `simfang.ttf`), `format.cls` (with `placeins` fallback), `style/objects.tex` (with `tabularray` fallback), and `tools/check.py`.
- **Division Page Template**: [resources/page_templates/division_page.tex](./resources/page_templates/division_page.tex) — Clean standalone team division page template.
- **Helper Scripts**:
  - [scripts/init_paper.py](./scripts/init_paper.py) — Initialize a clean paper project from template.
  - [scripts/pub_plot_kit.py](./scripts/pub_plot_kit.py) — Matplotlib academic vector figure kit (`Times New Roman` + `SimSun`, pure black axes, borderless legends, vector PDF).
  - [scripts/build_and_audit.py](./scripts/build_and_audit.py) — Multi-pass XeLaTeX build, `tools/check.py` log verification, blank/sparse page detection, and PNG preview rendering.
  - [scripts/cover_and_merge.py](./scripts/cover_and_merge.py) — Inspect original cover fonts (`inspect`), merge cover + body (`merge`), or insert standalone pages (e.g., team division) with automatic footer renumbering (`insert`).
  - [scripts/export_docx.py](./scripts/export_docx.py) — Export `论文.tex` or `.md` to native formatted `.docx` (OMML equations, three-line tables, bilingual fonts, 300 DPI figures, PyCharm-colored code appendix).
- **Detailed References** (read on demand):
  - [references/template-manual.md](./references/template-manual.md) — Paper Template macros, equation environments (`centereq`/`balanceeq`), and chapter conventions.
  - [references/visualization-guide.md](./references/visualization-guide.md) — Publication chart standards and non-repetitive chart selection matrix.
  - [references/cover-and-postprocess.md](./references/cover-and-postprocess.md) — Preserving exact cover fonts, PDF merging, and native `.docx` post-processing rules.
- **Optional User-Selectable Sub-Modules** (load only when requested or opted in):
  - **`academic-polishing`** ([references/academic-polishing-module.md](./references/academic-polishing-module.md) + [examples/polishing-before-after.md](./examples/polishing-before-after.md)) — Six-layer academic prose polishing & de-AI editing pass (EN & ZH papers, reports, and grant proposals). Strips AI tells and enforces claim↔evidence rigor without altering any number, equation, or citation. Adapted from [AIScientists-Dev/academic-humanizer](https://github.com/AIScientists-Dev/academic-humanizer) (MIT).

---

## Standard 6-Step Workflow

### Step 1 — Confirm Scope & Constraints
Before editing, lock down user preferences (only ask if unspecified and ambiguous):
1. **Document type**: Mathematical modeling / course paper (`paper`/`course`, with Chinese references) vs. lab report (`lab`, typically no references and target-language-only code in Appendix).
2. **Structure toggles**: TOC on (`\ShowTOCtrue`) or off (`\ShowTOCfalse`), target body length (e.g., ~15–20 pages), cover file provided or omitted, team division page needed or not.
3. **Delivery formats**: PDF only, native `.docx` only, or **both PDF + `.docx`**.
4. **Optional sub-module toggle (`academic-polishing`)**: Ask or check whether the user wants to enable the optional **`academic-polishing`** pass (academic de-AI polishing & claim↔evidence audit; off by default unless requested).
5. **Hard aesthetic rules (default unless user overrides)**:
   - **No AI tool declaration** unless explicitly requested.
   - **No generic TikZ/box flowcharts** (neither overall nor per-problem); rely on crisp prose, equations, tables, and real data figures.
   - **Pure black pre-appendix typography** (`bwprint` + `hidelinks`): all text, headings, TOC, citations, and axis labels before the Appendix are pure `#000000`; only Appendix source code retains PyCharm Light syntax highlighting.
   - **No large awkward whitespace**: tune float placement (`[!htbp]`), figure heights, and `\FloatBarrier` usage so pages remain balanced.

### Step 2 — Scaffold the Project
Run the initializer to copy the patched offline template into the target folder:
```bash
python "<skill_dir>/scripts/init_paper.py" "<target_dir>" --title "论文题目" --toc --mode paper
```
- Pass `--no-toc` to omit the Table of Contents (continuous Arabic page numbers starting at Abstract).
- Pass `--mode lab` to disable the References section for lab reports.
- Read [references/template-manual.md](./references/template-manual.md) before writing complex multi-line equations or cross-page tables.

### Step 3 — Generate Publication-Grade Vector Figures
Read [references/visualization-guide.md](./references/visualization-guide.md) and import `pub_plot_kit.py` in your plotting script:
```python
import sys
sys.path.insert(0, "<skill_dir>/scripts")
from pub_plot_kit import setup_academic_style, style_axes, clean_legend, save_vector_fig, PALETTE
```
Rules for every figure:
- **Vector PDF only** (`figures/figN_*.pdf`) embedded via `\includegraphics` in LaTeX (and auto-rasterized at 300 DPI when exporting `.docx`).
- **Fonts**: `Times New Roman` for English/digits/math (`stix`), `SimSun` (宋体) for Chinese; readable balanced font sizes (~9.5–11.5 pt).
- **Pure black axes**: spines, ticks, tick labels, and axis titles in `#000000`.
- **Borderless, non-overlapping legends**: `clean_legend(ax)` (`frameon=False`).
- **Visual diversity**: Do NOT repeat identical line/bar charts across sections; pick distinct chart archetypes (network/polar maps, Gantt schedules, waterfall+heatmap combos, 3D surfaces, tornado sensitivity, dumbbell robustness, Pareto trade-offs) tailored to each analytical claim.
- **Visual self-check**: Always inspect the companion `.png` preview of every generated figure (using your image-viewing or file-reading tool) to catch overlapping text, clipped titles, or unreadable legends before compiling the paper.

### Step 4 — Draft Chapters, Tables, References & Appendix
- Replace **every** `\FillIn{...}` placeholder and `TODO` skeleton; never leave template dummy values.
- Put real solving code in `code/` and include via `\lstinputlisting[style=pythoncode,caption={...}]{code/...}` (for Java/Matlab/C++, switch `style=appendixcode,language=Java` etc., and never leak Python plotting code into a Java-only lab report Appendix).
- Keep numbers across Abstract, Body, Tables, Figures, and Conclusions 100% consistent.

### Optional Step 4.5 — Academic Prose Polishing (`academic-polishing` Sub-Module)
Run this step **only when the user enables or requests** academic polishing / 润色 / 去 AI 味 / 表达优化:
1. Read [references/academic-polishing-module.md](./references/academic-polishing-module.md) (and [examples/polishing-before-after.md](./examples/polishing-before-after.md) if helpful).
2. Follow its 4-step **Read → Audit → Rewrite → Report** loop across Layers 1–5 (plus Layer 6 for funding proposals).
3. Strictly preserve every number, equation, LaTeX macro (`\label`, `\ref`, `\eqref`, `\cite`), and table value; deliver a brief change log confirming zero factual or numerical changes.

### Step 5 — Compile, Audit & Visually Inspect Pages
Run the automated build and audit script:
```bash
python "<skill_dir>/scripts/build_and_audit.py" "<target_dir>" --final --render key
```
Verify:
1. **Zero LaTeX errors**, zero `Overfull \hbox`, zero `Missing character`, zero `undefined` references, zero residual `\FillIn`/`TODO`.
2. **No sparse/blank middle pages**: if the audit warns of high whitespace ratio on any page, rebalance float widths/heights or move figures slightly and rebuild.
3. **Visual spot-check**: inspect rendered PNGs in `<target_dir>/preview/` (using your image-viewing or file-reading tool) to verify Abstract, TOC, key figure/table pages, and Appendix code formatting.

### Step 6 — Optional Cover Merge, Division Page & Native `.docx` Export
Read [references/cover-and-postprocess.md](./references/cover-and-postprocess.md) when needed:
1. **User supplied a cover (`.pdf` or `.docx`)**:
   - **CRITICAL**: Never guess or replace original cover fonts. Run `cover_and_merge.py inspect <orig.pdf> --extract-images figures/` first to inspect exact embedded font names/sizes and extract lossless logos.
   - Replicate the cover cleanly in XeLaTeX using those exact original fonts and aligned baselines, visually inspect `cover_preview.png` against the original, then merge:
     ```bash
     python "<skill_dir>/scripts/cover_and_merge.py" merge 封面.pdf 论文.pdf -o 论文_完整版.pdf
     ```
2. **Insert a standalone team division page** (e.g., between main body and back matter):
   - Adapt [resources/page_templates/division_page.tex](./resources/page_templates/division_page.tex) matching the target paper's font and insert with automatic footer renumbering:
     ```bash
     python "<skill_dir>/scripts/cover_and_merge.py" insert 原论文.pdf division_page.pdf --after-page 27 -o 论文_含分工.pdf
     ```
3. **Native editable `.docx` export** (from `论文.tex` or `.md`):
   ```bash
   python "<skill_dir>/scripts/export_docx.py" "<target_dir>/论文.tex" -o "<target_dir>/论文.docx" --toc
   ```
   Produces a cleanly formatted `.docx` with native Word OMML equations, strict three-line tables, `宋体`+`Times New Roman` bilingual typography, pure black body/links, 300 DPI embedded figures, centered `PAGE` footers, and PyCharm-colored Appendix code.
