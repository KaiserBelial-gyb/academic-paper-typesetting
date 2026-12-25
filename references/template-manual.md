# Paper Template Reference Manual

## Core Typographic Spec (`format.cls` + `style/`)
- **Paper & Margins**: A4 (`210mm × 297mm`), `25mm` margins on all 4 sides, no header, centered footer page number (`footskip=12mm`).
- **Fonts (offline in `fonts/`)**:
  - Body text: `SimSun` (`simsun.ttc`, 12 bp / 小四, fixed 18 bp leading, 24 bp / 2-char first-line indent, justified).
  - Headings & Captions: `SimHei` (`simhei.ttf`, regular weight, no faux bold) — Title 16 bp centered, H1 14 bp centered, H2/H3 12 bp left, Figure/Table captions 10.5 bp centered.
  - Western & digits: `Times New Roman` (auto-fallback to Liberation Serif / TeX Gyre Termes).
  - Math: `Latin Modern Math` (`unicode-math`, `\vect{x}`, `\matr{A}`, `\symup{RMSE}`, `\dif t`).
  - Code: `Consolas` / `Latin Modern Mono`, PyCharm Light color palette strictly inside `lstlisting`.
- **Class Options**:
  - `\documentclass[withoutpreface,bwprint]{format}` — Pure black links/citations/TOC (recommended default).
  - `\documentclass[withoutpreface,colorprint]{format}` — Colored hyperlinks.
  - `\ShowTOCtrue` (Abstract = Roman I, TOC = Roman II, Body = Arabic 1+) vs. `\ShowTOCfalse` (Abstract = Arabic 1, continuous).

## Custom Environments & Macros
1. **Multi-equation centered block (shared number)**:
   ```tex
   \begin{centereq}[eq:label]
     a = b + c, \\
     d = e + f.
   \end{centereq}
   ```
   Use `centereq*` for unnumbered.
2. **Auto-balanced long equation**:
   ```tex
   \begin{balanceeq}[eq:cost]
     C(\vect{n}) = c_1 \sum_{t=1}^T x_t
     \EqBreak {}+ c_2 \sum_{t=1}^T y_t
     \EqBreak {}+ c_3 \sum_{t=1}^T z_t.
   \end{balanceeq}
   ```
   Put `\EqBreak` only at top-level operator boundaries (never inside `\frac`, `\left...\right`, or matrices).
3. **Academic Three-Line Table (`papertabular`)**:
   - Standard table inside `\begin{table}[!htbp] ... \end{table}`:
     ```tex
     \begin{table}[!htbp]
       \caption{参数标定结果}\label{tab:params}
       \begin{papertabular}
         \toprule 参数 & 含义 & 取值 \\
         \midrule
         \(\beta_0\) & 初始传播率 & \(1.041\) \\
         \bottomrule
       \end{papertabular}
     \end{table}
     ```
   - Cross-page table (e.g., symbol table in `4.符号说明.tex`): pass `[caption={主要符号说明},label={tab:symbols}]` directly to `papertabular` without wrapping in `table`.
   - Note: In minimal TeX Live environments lacking `tabularray.sty`, the patched `style/objects.tex` falls back cleanly to standard `booktabs` + `tabular` (prefer explicit `\begin{tabular}{...}` or `\begin{longtable}{...}` if customizing column widths in minimal TeX Live).
4. **References & Superscript Citations**:
   - Register entries in `9.参考文献.tex` with `\bibitem{key}`.
   - Cite in body with `\cite{key}` or `\cite{k1,k2}` — automatically rendered as superscript `[1,2]`.
5. **Pure-Code Appendix**:
   ```tex
   \PaperAppendix
   \lstinputlisting[style=pythoncode,caption={核心求解程序},label={code:main}]{code/solve.py}
   ```
   For Java / C++ / MATLAB: use `style=appendixcode,language=Java` (or `C++` / `Matlab`).
