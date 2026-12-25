# Cover Alignment, Page Insertion & Native `.docx` Post-Processing Guide

## 1. Replicating & Aligning a User-Supplied Cover (Without Changing Fonts!)
When a user provides an existing `.docx` or `.pdf` cover and asks to "align it cleanly and merge with the paper":
1. **Never guess fonts from a Word preview fallback.** If the user provides a `.pdf`, immediately inspect its real embedded fonts:
   ```bash
   python scripts/cover_and_merge.py inspect "<orig_cover.pdf>" --page 1 --extract-images figures/
   ```
   Read the exact font names, sizes, and coordinates directly from the output before writing any cover `.tex`.
2. **Match every font literally**:
   - Set `\setmainfont` AND `\setCJKmainfont` to the exact form font reported by `inspect` so digits (such as student IDs or class numbers) do NOT accidentally switch fonts.
   - Define a dedicated font family for any stylized cover heading font if the original cover uses one.
3. **Sub-millimeter baseline & underline alignment**:
   - Align label baselines strictly with filled-field baselines (e.g., matching `\raisebox` offset to the underline spacing + rule thickness).
   - Align the left/right edges of single-column and two-column underline fields to a consistent grid.
4. **Visually compare** the compiled `cover_preview.png` side-by-side against page 1 of the original PDF before merging:
   ```bash
   python scripts/cover_and_merge.py merge 封面.pdf 论文_无封面正文.pdf -o 论文_完整版.pdf
   ```

## 2. Inserting a Standalone Page (e.g., Team Division / 成员分工说明)
When asked to insert a division-of-labor page into an existing PDF:
1. Inspect the target PDF's font (`cover_and_merge.py inspect <paper.pdf> --page 28`) so the inserted page uses the **exact same body/heading font** (e.g., `SourceHanSerifCN` or `SimSun` + `SimHei`), exact margins, and exact footer baseline.
2. Best placement: immediately after the last main-body section (e.g., `八、模型的改进与推广`) and before back matter (`AI 工具使用声明` / `参考文献` / `附录`). Do NOT insert between Abstract and Introduction, and do NOT use a numbered table caption (`表 X`) so existing table numbers remain unbroken.
3. Compile the 1-page TeX with `\setcounter{page}{<insert_page_num>}` and splice + auto-renumber:
   ```bash
   python scripts/cover_and_merge.py insert 原论文.pdf division_page.pdf --after-page 27 -o 论文_含分工.pdf
   ```

## 3. Native Editable `.docx` Export (`scripts/export_docx.py`)
Supports exporting either `论文.tex` (Paper Template project) or a `.md` manuscript to a clean, natively editable `.docx`:
```bash
python scripts/export_docx.py 论文.tex -o 论文.docx --toc
```
What the exporter guarantees automatically:
- **Native Word OMML Math Equations**: Powered by Pandoc (`--reference-doc=reference_academic.docx`), converting LaTeX equations (`equation`, `centereq`, `balanceeq`, `$...$`) into true Microsoft Word editable equations (`<m:oMath>`).
- **Exact Bilingual Typography**: `Times New Roman` for ASCII/digits + `宋体` (`SimSun`) for Chinese body (`12pt`, `18pt` exact line spacing, `24pt` first-line indent) + `黑体` (`SimHei`) for Title (`16pt`), H1 (`14pt` centered), H2/H3 (`12pt` left), and Captions (`10.5pt` centered). Pure black `#000000` text and hyperlinks throughout pre-appendix content.
- **Strict Academic Three-Line Tables (三线表)**: Top/bottom `1.5pt`, header separator `0.75pt`, zero vertical rules, `tblHeader` repeat header across pages, `cantSplit` rows, centered `10.5pt` text.
- **High-DPI Embedded Figures**: Vector `.pdf` figures are automatically rasterized at 300 DPI lossless PNG and scaled cleanly within `15.2cm` printable width with `keep_with_next` linking figure & caption.
- **PyCharm Light Syntax-Highlighted Appendix**: `\lstinputlisting` source files are injected with line numbers, top/bottom rules, and PyCharm Light token colors in `Consolas` + `宋体 8.2pt`.
- **Native Word Page Numbers & Optional TOC**: Centered `PAGE` field in the footer; if `--toc` is passed, open in Word and right-click the TOC → "更新域" (Update Field) to populate exact page numbers.
