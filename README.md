# academic-paper-typesetting

> 中文学术论文 / 数学建模 / 课程设计 / 实验报告 **一键排版、出版级矢量可视化、封面合并与原生 `.docx` 导出**通用 Agent Skill。

> **交流与反馈**：欢迎大家加入 QQ 群 **`306324521`** 一起交流排版技巧、模型写作与工具使用经验！

不绑定任何单一 AI 客户端——遵循通用 Agent Skill 目录规范（`SKILL.md` + `scripts/` + `references/` + `resources/`），支持 **Claude Code、Codex、Cursor、Windsurf、Trae、Cline、Antigravity、Gemini CLI**，也支持**不装 AI 客户端、纯命令行直接运行**。

---

## 核心特性

- **离线开箱即用《论文模板》**：内置宋体 / 黑体 / 楷体 / 仿宋字体，A4 25mm 页边距、黑体各级标题、宋体小四正文 + Times New Roman 西文/数字、18 bp 行距；已内置精简 TeX Live 缺少 `placeins`/`tabularray` 的自动降级补丁，默认附录前纯黑（`bwprint`）+ 附录 PyCharm Light 语法高亮。
- **出版级学术矢量绘图库（`scripts/pub_plot_kit.py`）**：一键配置 `Times New Roman` + 宋体双语零警告混排、纯黑 `#000000` 坐标轴、无底框自然图例、色盲友好学术配色，输出纯矢量 PDF + 预览 PNG，拒绝雷同单调图表与装饰性流程图。
- **自动编译与版面体检（`scripts/build_and_audit.py`）**：自动调用 XeLaTeX 多遍编译、执行源码与日志检查（报错、超宽、缺字、占位符残留）、自动检测疑似大面积空白页并渲染巡检图。
- **原生规整 Word（`.docx`）导出（`scripts/export_docx.py`）**：直接从 `论文.tex` 或 `.md` 导出可编辑 `.docx`——原生 Word 可编辑 OMML 数学公式、严格学术三线表（顶/底 `1.5pt`、表头下 `0.75pt`、跨页重复表头）、中英文字体分离、纯黑正文与链接、300 DPI 高清插图、居中原生页码以及 PyCharm Light 彩色代码附录。
- **可选子模块：`academic-polishing`（学术润色与去 AI 表达）**：用户可按需开启的六层学术文本精修模块（支持中英文论文、建模报告与基金申请书），去除套话、空洞修饰与过度断言，严格绑定“论断 ↔ 数据/图表/文献证据”，同时绝不改动任何数值、公式或引用编号。
- **封面无损对齐合并 & 独立分工页插页（`scripts/cover_and_merge.py`）**：支持解析原封面 PDF 真实字体与校徽（绝不擅自改字体）、无损合并封面与正文、以及在论文中间插入《成员分工说明》并自动顺延后续页脚页码。

---

## 快速安装（小白 30 秒上手）

### 方式 A：小白一键下载（不用装 Git）
前往右侧 **[Releases 页面](https://github.com/KaiserBelial-gyb/academic-paper-typesetting/releases/latest)** 下载 `academic-paper-typesetting-skill.zip`，解压得到 `academic-paper-typesetting` 文件夹。

### 方式 B：Git 克隆
```bash
git clone https://github.com/KaiserBelial-gyb/academic-paper-typesetting.git
```

### 放到对应工具的 Skills 目录即可生效

| 使用工具 | 全局安装路径（所有项目通用） | 单项目安装路径 |
| --- | --- | --- |
| **通用标准（推荐）** | — | `<项目根目录>/.agents/skills/academic-paper-typesetting/` |
| **Claude Code** | `~/.claude/skills/academic-paper-typesetting/` | `<项目根目录>/.claude/skills/academic-paper-typesetting/` |
| **Codex CLI** | `~/.codex/skills/academic-paper-typesetting/` | `<项目根目录>/.agents/skills/academic-paper-typesetting/` |
| **Cursor / Windsurf / Trae / Cline** | 放入对应工具的全局 `skills/` 目录 | `<项目根目录>/.agents/skills/academic-paper-typesetting/`（或 `.cursor/skills/`） |
| **Antigravity / Gemini CLI** | `~/.gemini/config/skills/academic-paper-typesetting/` | `<项目根目录>/.agents/skills/academic-paper-typesetting/` |
| **不用 AI 客户端（纯命令行）** | 放任意文件夹，直接 `python scripts/xxx.py` 运行 | — |

> Windows 下的 `~` 代表 `C:\Users\<你的用户名>`。放好后新开对话即可自动识别。

---

## 环境依赖

1. **Python 3.8+** 及常用库：
   ```bash
   pip install matplotlib numpy python-docx pymupdf
   ```
2. **导出 PDF**：安装支持 XeLaTeX 的 TeX 发行版（如 [TeX Live](https://tug.org/texlive/) 或 [MiKTeX](https://miktex.org/)）。
3. **导出原生 `.docx`（带可编辑 Word 公式）**：安装 [Pandoc](https://pandoc.org/installing.html)（Windows 可运行 `winget install JohnMacFarlane.Pandoc`）。

---

## 小白直接复制可用的提示词

### 1. 论文 / 数学建模 / 课程设计（同时输出 PDF + 原生 `.docx`）
> 请使用 `academic-paper-typesetting` skill 帮我完成这篇论文的排版与可视化优化：
> 1. 采用内置论文模板，不要流程图、不要 AI 工具使用声明，要目录（或不要目录），正文控制在 20 页左右，参考文献为中文，附录只放核心代码。
> 2. 图表用纯矢量图，风格多样不雷同，英文数字新罗马、中文宋体、坐标轴纯黑、图例无底框不遮挡。
> 3. 除附录代码高亮外，前面所有文字和链接保持纯黑，避免大面积空白页。
> 4. 最后同时输出 **PDF** 和原生格式规整的 **Word（`.docx`）** 版本。

### 2. 对齐并合并学校封面（不改原封面字体）
> 请使用 `academic-paper-typesetting` skill，先解析我上传的封面 PDF 的真实字体，不要改字体，把表单对齐调规整后与正文合并为一个完整版 PDF。

### 3. 在已有论文 PDF 中间插入一页成员分工
> 请使用 `academic-paper-typesetting` skill，在合适的位置插入一页「张三和李四的成员分工说明」，字体版式与原文保持一致，后续页码自动顺延。

### 4. 直接把 Markdown / LaTeX 导出为规整 `.docx`
> 请使用 `academic-paper-typesetting` skill 的 `export_docx.py`，把这篇文档原生导出为格式规整的 `.docx`（带三线表、可编辑公式、中英文字体规范与页码）。

### 5. 开启可选子模块 `academic-polishing`（学术润色去 AI 味）
> 请使用 `academic-paper-typesetting` skill，并启用其中的 **`academic-polishing`** 可选子模块，对我的论文草稿进行学术润色与证据绑定审校（保留全部数值、公式与文献引用不变），再完成排版导出 PDF 和 `.docx`。

---

## 命令行直接使用示例

```bash
# 1. 初始化一个新论文项目
python scripts/init_paper.py ./my_paper --title "我的论文题目" --toc --mode paper

# 2. 编译 XeLaTeX 并执行交稿级体检 + 空白页检测 + 渲染巡检图
python scripts/build_and_audit.py ./my_paper --final --render key

# 3. 原生导出为格式规整的 Word (.docx)
python scripts/export_docx.py ./my_paper/论文.tex -o ./my_paper/论文.docx --toc

# 4. 封面字体诊断 / 封面合并 / 插入分工页并顺延页码
python scripts/cover_and_merge.py inspect cover.pdf --extract-images ./figures
python scripts/cover_and_merge.py merge cover.pdf ./my_paper/论文.pdf -o ./my_paper/完整版.pdf
python scripts/cover_and_merge.py insert ./my_paper/论文.pdf division_page.pdf --after-page 27 -o ./my_paper/含分工.pdf
```

---

## 目录结构

```text
academic-paper-typesetting/
├── SKILL.md                             # Agent 核心执行规范（入口）
├── README.md                            # 项目主页与使用说明
├── README_小白使用指南.md                # 零基础离线阅读指南
├── CONTRIBUTING.md                      # 贡献者、原作者致谢与贡献指南
├── LICENSE                              # MIT 开源协议、上游致谢与字体声明
├── references/                          # 按需加载的深度参考手册与可选子模块
│   ├── template-manual.md               # 论文模板宏命令与格式规范
│   ├── visualization-guide.md           # 出版级矢量图表规范与防雷同图谱
│   ├── cover-and-postprocess.md         # 封面原字体还原、插页与 Word 导出细节
│   └── academic-polishing-module.md     # [可选子模块] 学术润色与去 AI 表达（六层规范）
├── examples/                            # 配套示例
│   └── polishing-before-after.md        # [可选子模块] 中英文学术论文与基金申请润色前后对照
├── scripts/                             # 一键自动化 Python 工具集
│   ├── init_paper.py                    # 一键初始化论文模板目录
│   ├── pub_plot_kit.py                  # 出版级矢量绘图样式库
│   ├── build_and_audit.py               # 自动 XeLaTeX 编译 + 体检 + 空白页检测 + 渲染预览
│   ├── cover_and_merge.py               # 封面字体诊断、封面合并、插页与自动改页码
│   └── export_docx.py                   # 原生规整 .docx 导出引擎（OMML公式+三线表+代码高亮）
└── resources/
    ├── paper_template/                  # 离线完整《论文模板》（含字体、降级补丁与 Word 参考样式）
    └── page_templates/                  # 独立成员分工单页 LaTeX 模板
```

---

## 交流社区

欢迎大家加入 QQ 群：**`306324521`**，交流论文排版、数学建模可视化、模板定制与使用问题反馈。

---

## Contributors & Acknowledgments（贡献者与致谢）

- **项目维护者**：[@KaiserBelial-gyb](https://github.com/KaiserBelial-gyb) — 负责 `academic-paper-typesetting` 整体架构设计、离线论文模板集成、出版级矢量绘图库、封面/分工页后处理与原生 `.docx` 导出引擎开发。
- **可选子模块 `academic-polishing` 原作者参考与致谢**：
  - 本项目的可选子模块 `academic-polishing`（[references/academic-polishing-module.md](references/academic-polishing-module.md) 与 [examples/polishing-before-after.md](examples/polishing-before-after.md)）核心参考并改编自 [**AIScientists-Dev/academic-humanizer**](https://github.com/AIScientists-Dev/academic-humanizer)（MIT License），原作者为 [**Jie Ding (`JieGroup`)**](https://github.com/JieGroup)（[jding.org](https://jding.org)）。特此向原作者致谢，并完整保留其 MIT 许可声明。
  - 同时致敬 `academic-humanizer` 所基于的上游开源工作：[**blader/humanizer**](https://github.com/blader/humanizer)（MIT License）与 [**koaeraser/ARMS**](https://github.com/koaeraser/ARMS)。

欢迎通过 Issue 或 Pull Request 共同完善本项目！

---

## 协议与字体说明

- 本仓库的脚本、文档与排版配置采用 **MIT License** 开源。
- `resources/paper_template/fonts/` 中附带的字体文件仅用于个人学习与离线学术排版便利，其版权归各自原版权方所有；若用于商业分发请替换为自由开源字体（如思源宋体 / 思源黑体 / Fandol）。
