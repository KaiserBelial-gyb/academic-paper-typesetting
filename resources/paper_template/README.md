# 数学建模论文模板

**正式写作从 `论文.tex` 开始，编译器选 XeLaTeX。** 先打开 `示例.pdf` 第 2、3 页看公式效果。`论文.pdf` 是带灰色填写提示的空白稿。两个入口共用 `format.cls` 和 `style/`，正式稿不读取示例数据。

## 1. 接手项目的 agent 先做什么

1. 阅读用户给出的赛题、格式要求、现有正文与支撑文件。确认问题数、已知数据、交付格式以及是否需要目录。具体要求优先于本模板的推荐值。
2. 查看 `论文.tex` 的 `\input` 顺序，再打开本次任务涉及的分章。先保留已有正文、标签与计算结果，按任务范围修改。涉及排版时优先调整 `style/` 里的对应文件。
3. 修改 `\title{论文题目}`。将每个 `\FillIn{说明}` **连同命令一起**替换为实际内容。缺少数据、文献或实验结果时保留明确的待补项，说明还缺什么。示例数字不得充当题目数据。
4. 核对摘要、问题重述、第五节和结论中的问题顺序及数值。按实际问题数增删段落。原稿里的四个问题和若干假设仅用于展示结构。
5. 完成编译、检查日志、逐页检查 PDF。交付时说明改动文件、使用的入口、编译结果及仍待确认之处。

`history/plan-2.0/` 保留旧包中的历史记录，仅供追溯。这里没有当前任务清单。`style/legacy-front.tex` 保存旧版纸质前置页，默认不加载。正式参赛前请按当次通知核对封面、匿名要求、页数、目录、附录及支撑材料。

## 2. 在项目根目录编译

推荐使用含中文支持的完整 TeX Live 2024 或更新版本。根目录指 `论文.tex`、`format.cls` 和 `fonts/` 所在的位置。源码为 UTF-8，解压后保留中文文件名和相对路径。在线编辑器中指定主文件为 `论文.tex`，编译器为 XeLaTeX。

```bash
latexmk -xelatex -interaction=nonstopmode -halt-on-error -file-line-error 论文.tex
```

没有 latexmk 时使用下面的命令。首轮生成引用，第二轮生成目录和链接。如果页码变化或仍提示重编，再运行一遍。

```bash
xelatex -interaction=nonstopmode -halt-on-error -file-line-error 论文.tex
xelatex -interaction=nonstopmode -halt-on-error -file-line-error 论文.tex
```

- 单独编译 `示例.tex` 可以查看完整的四页演示。用 `python examples/shuttle.py` 复算假设数据。编译论文不需要运行 Python，也不需要开启 shell escape。
- `\ShowTOCtrue` 保留原版的目录，前置页用 I、II，正文从 1 重新计页。替换成 `\ShowTOCfalse` 后不输出目录，摘要页为 1，全文连续编号。
- 默认类选项 `withoutpreface,bwprint` 关闭旧版纸质前置页并使用黑白链接。切换彩色链接可把 `bwprint` 替换为 `colorprint`。
- 只有主文件可单独编译。若提示找不到 `format.cls`、中文字体或分章文件，先核对工作目录、文件名编码和完整的解压目录。

## 3. 文件分工

| 文件 | 编辑内容 |
| --- | --- |
| `论文.tex` | 唯一的正式入口，负责题名、目录开关、分章顺序和参考文献分页 |
| `0.摘要.tex` 至 `4.符号说明.tex` | 摘要与关键词、引言、总体分析、假设、可跨页的符号表 |
| `5.模型的建立与求解.tex` | 汇总各问，按需启用新的 `\input` |
| `5.1.问题1的建立求解.tex` | 第一问的二级标题及子文件路径 |
| `5.1.1.分析与准备.tex` | 问题分析、预处理和方法对比 |
| `5.1.2.建模与求解.tex` | 模型、约束、推导、参数与结果表 |
| `6.模型检验.tex` 至 `8.模型改进推广.tex` | 按任务选用检验方法，给出优缺点、改进和推广条件 |
| `9.参考文献.tex`、`10.附录.tex` | 手工文献表、独立编号的附图附表、支撑文件清单和源代码 |
| `code/q1.py` | 正式稿附录直接读取的问题一源码骨架，使用时替换为实际求解程序 |
| `format.cls` | 类选项、宏包、页面尺寸、前置页和通用命令 |
| `style/fonts.tex`、`style/layout.tex` | 中西文和数学字体、字号、标题、行距、页码、目录和文献 |
| `style/equations.tex`、`style/objects.tex` | 公式分行、图表、代码与交叉引用 |
| `示例.tex`、`examples/` | 独立的校园接驳车算例，含单行公式、分行公式、表格、矢量图和代码 |
| `tools/check.py` | 可选的本地只读检查工具，使用 Python 3.8 以上标准库 |

### 增加问题二

复制 `5.1.问题1的建立求解.tex`、`5.1.1.分析与准备.tex`、`5.1.2.建模与求解.tex` 为对应的 `5.2`、`5.2.1`、`5.2.2` 文件。将新入口命名为 `5.2.问题2的建立求解.tex`，修改其中的标题和两个 `\input` 路径。然后在第五节汇总文件中启用该入口。

新文件内成对修改 `\label`、`\ref`、`\eqref` 与自定义公式环境的可选标签。推荐统一使用 `eq:q2-cost`、`fig:q2-result`、`tab:q2-results` 这样的前缀。各问共享的符号、数据清洗步骤只定义一次，在后文引用。

## 4. 排版参数

长度使用 bp，1 bp 等于 1/72 英寸。页面为 A4，四边页边距 25 mm，无页眉，页码在页脚居中。首行缩进 24 bp，正文基线距固定为 18 bp，不再叠加行距倍数。

| 对象 | 字体和字号 | 对齐 | 段前 / 段后 |
| --- | --- | --- | --- |
| 论文题目 | 三号黑体常规，16 bp | 居中 | 0 / 12 bp |
| 摘要标题 | 四号黑体常规，14 bp | 居中 | 0 / 6 bp |
| 摘要与正文 | 小四宋体，12 bp | 两端对齐，首行两字 | 0 / 0 bp |
| 关键词 | 小四，标签加粗 | 顶格 | 6 / 0 bp |
| 一级标题 | 四号黑体常规，14 bp | 居中 | 12 / 6 bp |
| 二级标题 | 小四黑体常规，12 bp | 左对齐 | 9 / 6 bp |
| 三级标题 | 小四黑体常规，12 bp | 左对齐 | 6 / 3 bp |
| 行间公式 | Latin Modern Math，主字号 12 bp | 每行居中，编号靠右 | 6 / 6 bp |
| 图题、表题 | 五号黑体常规，10.5 bp | 图下表上，居中 | 与图表间距 3 bp |
| 表格、参考文献、代码 | 五号，10.5 bp | 文献悬挂缩进，代码等宽 | 文献条目间距 3 bp |

- 中文字体从模板的 `fonts/` 目录加载。正文使用宋体（simsun.ttc），正文强调用宋体模拟粗体。标题、目录一级条目和图表题使用常规黑体（simhei.ttf），不额外加粗。楷体（simkai.ttf）和仿宋（simfang.ttf）分别使用 `\kaishu` 和 `\fangsong`。这四个文件复制自 Windows，分享模板前请确认字体授权。推荐安装 xeCJK。精简环境可用 `style/basic-cjk.tex` 提供的原生断行预览，标点和行末位置可能略有区别。
- 普通西文和正文数字优先用 Times New Roman，缺失时依次尝试 Liberation Serif、TeX Gyre Termes 与 Latin Modern Roman。代码使用 Consolas 或 Latin Modern Mono。
- **数学字体单独设置为 Latin Modern Math。** 行内变量、希腊字母、函数、运算符、数学数字和公式编号都使用数学字体。保留 `unicode-math`、`\setmathfont` 和 `\setoperatorfont` 的配置。新增数学符号时先查现有命令，避免再加载会重设数学字体的宏包。
- 标量写 `\(x_i\)`，向量写 `\(\vect{x}\)`，矩阵写 `\(\matr{A}\)`，常量或直立缩写写 `\(\symup{RMSE}\)`。函数用 `\sin`、`\log`、`\min`、`\operatorname{Var}`，微分用 `\dif t`。`\text{中文条件}` 用于文字说明。符号表和图表中的变量同样进入数学模式。

## 5. 公式布局与编号

**先按数学含义分组，再按实际宽度分行。** 简短定义留在正文。独立结论用 `equation`。同一行可以容纳两个紧密相关的短式，用 `\qquad` 分隔。推导的每一行应包含一个有意义的步骤，尽量避免单独留下一个短尾项。

### 两条完整等式，共用一个编号

```tex
\begin{centereq}[eq:trips]
  N_{\symup{pool}} = \left\lceil\frac{\sum_{t=1}^4 D_t}{q}\right\rceil, \\
  N_{\symup{slot}} = \sum_{t=1}^4 \left\lceil\frac{D_t}{q}\right\rceil .
\end{centereq}
由式~\eqref{eq:trips} 可比较两种方案。
```

`\\` 指定换行，每行独立居中。整组共用一个右侧编号，行间额外间隔 `\jot` 为 4 bp。无编号用 `centereq*`。每行需要独立编号时用 `gather`，逐行放置 `\label`。仅在明确要求对齐等号时使用 `aligned`。

### 一个长表达式，按宽度均衡分行

```tex
\begin{balanceeq}[eq:cost]
  C(\vect{n})=c_1\sum_{t=1}^{4}r_t n_t
  \EqBreak {}+c_2\sum_{t=1}^{4}(qn_t-D_t)
  \EqBreak {}+c_3\sum_{t=2}^{4}\lvert n_t-n_{t-1}\rvert
  \EqBreak {}+c_4\sum_{t=1}^{4}\lvert n_t-n_t^{(0)}\rvert .
\end{balanceeq}
```

- `\EqBreak` 标出允许断行的位置。模板测量各段组合的实际宽度，以当前行宽的 82% 为默认上限，优先使用较少的行，再尽量平衡各行的宽度。只在给出的候选点处断开，放得下时保留一行。无编号用 `balanceeq*`。
- 每个片段都应能独立排版。`{}+` 和 `{}-` 保留行首二元运算符的间距。不要在分数、根号、矩阵、上下标或一对 `\left` 与 `\right` 内部设置断点。
- 标签写在环境名后的方括号内。`balanceeq` 会重复测量表达式，内部避免手动换行、`&`、`\label`、计数器或其他有副作用的命令。若单个片段已超宽，日志会提示 `Term ... too wide`，此时增加候选点或定义中间量。
- 需要调整单个公式的行宽时，可在局部分组内写 `\renewcommand{\FormulaWidth}{.78\linewidth}`。不建议用 `\resizebox` 缩小公式。特别长的推导可分成几组，中间用文字解释关键转折。

## 6. 图表、文献和附录

- 普通表格放在 `table` 浮动体里，表内用 `papertabular`。每行用 `&` 分隔各列，新增一列时每行增加一个单元格即可。模板使用 `tabularray` 排列单元格，三条线沿用 `booktabs` 默认粗细。表格按内容取宽并居中，单元格水平、垂直居中。超过版心宽度时优先让长列折行。不可断开的长公式或文件名仍需手动检查。
- 跨页符号表见 `4.符号说明.tex`。将表题和标签写在 `\begin{papertabular}[caption={主要符号及含义},label={tab:符号说明}]` 中，续页自动重复第一行。跨页表直接放在正文中，不套 `table`。

```latex
\begin{table}[!htbp]
  \caption{参数设置}\label{tab:settings}
  \begin{papertabular}
    \toprule 参数 & 含义 & 取值 \\
    \midrule
    \(n\) & 样本量 & \FillIn{数值} \\
    \bottomrule
  \end{papertabular}
\end{table}
```

- 图表题后的 `\label` 紧跟 `\caption`。文本使用 `图~\ref{fig:q1-result}`、`表~\ref{tab:q1-results}`、`式~\eqref{eq:q1-model}`。编号由 LaTeX 生成。图表前后保留完整段落，确有必要时用 `\FloatBarrier` 限制漂移。
- 图表用 `[!htbp]`，优先采用清晰的矢量图。文字拥挤时先调整列宽、拆表或精简表头。示例指标与实际模型不符时，连同正文引用一起更新或删除。
- 假设、优点和缺点保留加粗标签加自然段的形式，不加圆点。回归误差表只适合相应任务。优化模型可检验可行性、下界、最优间隙或基准差异。
- 在 `9.参考文献.tex` 中用 `\bibitem{key}` 登记文献。正文的 `\cite{key}` 和 `\cite{key1,key2}` 自动排成带方括号的右上角标，点击编号可跳到文末。`\upcite` 和 `\supercite` 保留相同效果，无需再套 `\textsuperscript`。文末编号、图表和公式引用保持正常位置。
- `\PaperAppendix` 另起一页并生成独立编号的附表、附图。正文用 `附表~\ref{tab:appendix-files}` 引用。
- 正式稿附录直接读取 `code/q1.py`。请将其中的 `TODO` 骨架替换为实际程序，重新编译后附录会同步更新。示例稿独立读取 `examples/shuttle.py`。编译只排印源码，不会运行程序。附录根据 Python 3 语法自动着色，配色参考 PyCharm Light。需要调整颜色时可在 `style/objects.tex` 中修改。
- 新增问题二时，把程序保存为 `code/q2.py`，在 `10.附录.tex` 中补充文件清单和下面的引用。其他语言请将 `style=pythoncode` 改为相应的语言选项，如 `language=Matlab`，并修改扩展名。只摘录部分代码时可以加 `firstline=10,lastline=35`。

```latex
\lstinputlisting[style=pythoncode,caption={问题二核心算法},label={code:q2}]{code/q2.py}
```

## 7. 编译后检查

```bash
python tools/check.py
python tools/check.py --main 示例.tex
python tools/check.py --final
```

第一条检查正式稿，第二条在单独编译示例后使用，第三条用于正式交稿前。若编译时使用了 `-outdir=build`，给检查命令追加 `--build-dir build`。工具只读文件，不编译、不改稿。它会报告缺失文件、过期 PDF、未解析引用、溢出版心、缺字和占位提示。`--final` 会在占位内容未清理时返回非零退出码，原始空白稿出现此提示是预期行为。

检查脚本只跟踪常规的显式文件路径和常见日志信息。动态宏、数据真实性及以下项目仍需人工或 agent 对照 PDF 核实。

- [ ] 首页题目、摘要、关键词完整，目录与页码符合当前要求，书签跳转正确。
- [ ] 无未处理的占位文字、无关示例、重复编号、缺图、问号引用或孤立标题。
- [ ] 长公式按含义断行，多行逐行居中，末行有实质内容，右侧编号不挤压公式。
- [ ] 图表未越界或截断，表题与表格、图题与图片在同一页。图表数字、单位与正文相符。
- [ ] 结论能够从数据和代码复算，文献可查，附录清单与交付文件一致。
- [ ] 交付包只含需要的源码、字体、图表、代码及 PDF，排除 `.aux`、`.log`、`.out`、`.toc`、`.xdv`、`.fls`、`.fdb_latexmk` 等中间文件。
