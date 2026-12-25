# 学术论文一键排版与双格式导出 Skill（小白零基础使用指南）

> **交流与互助**：使用过程中有任何问题或想法，欢迎大家加入 QQ 群 **`306324521`** 一起交流！

本 Skill 打包了完整的**中文学术论文 / 数学建模 / 课程设计 / 实验报告**自动化排版流水线：
- 内置离线版 **《论文模板》**（自带宋体、黑体、楷体、仿宋字体，免折腾字体缺失，已修复精简 TeX Live 缺少 `placeins`/`tabularray` 报错的问题）。
- 内置 **出版级学术矢量绘图工具**（英文/数字自动 `Times New Roman`、中文自动宋体、坐标轴纯黑、图例无底框不遮挡、告别雷同单调图表与土味流程图）。
- 内置 **编译体检与空白页自动巡检脚本**（自动检查报错、超宽、缺字、占位符残留与大面积空白页，并生成预览图供 AI 肉眼校对）。
- 内置 **封面无损对齐合并 & 成员分工页自动插页改页码工具**（严格保留学校原封面字体不变）。
- 内置 **原生规整 `.docx` 导出工具**（直接从 `论文.tex` 或 `.md` 导出可编辑 Word 文档：原生 Word 可编辑公式、严格三线表、中英文字体分离、300 DPI 高清插图、正文纯黑、附录代码 PyCharm 语法高亮）。
- 内置 **可选子模块 `academic-polishing`（学术润色与去 AI 表达）**（参考并改编自开源项目 [AIScientists-Dev/academic-humanizer](https://github.com/AIScientists-Dev/academic-humanizer)，按需开启，去除套话与过度断言、严格保留全部数值公式与引用）。

---

## 一、怎么安装这个 Skill？（全平台通用，30 秒搞定）

本 Skill 遵循通用 Agent Skill 规范（`SKILL.md` + `scripts/` + `references/` + `resources/`），不绑定任何单一客户端。把整个 `academic-paper-typesetting` 文件夹复制到你正在使用的工具目录即可：

| 使用工具 | 全局安装路径（所有项目通用） | 单项目安装路径 |
| --- | --- | --- |
| **通用标准（推荐）** | — | `<项目根目录>/.agents/skills/academic-paper-typesetting/` |
| **Claude Code** | `~/.claude/skills/academic-paper-typesetting/` | `<项目根目录>/.claude/skills/academic-paper-typesetting/` |
| **Codex CLI** | `~/.codex/skills/academic-paper-typesetting/` | `<项目根目录>/.agents/skills/academic-paper-typesetting/` |
| **Cursor / Windsurf / Trae / Cline** | 放入对应工具的全局 `skills/` 目录 | `<项目根目录>/.agents/skills/academic-paper-typesetting/`（或 `.cursor/skills/`） |
| **Antigravity / Gemini CLI** | `~/.gemini/config/skills/academic-paper-typesetting/` | `<项目根目录>/.agents/skills/academic-paper-typesetting/` |
| **不用 AI 客户端（纯命令行）** | 放任意文件夹，直接 `python scripts/xxx.py` 运行即可 | — |

> 注：Windows 下的 `~` 代表 `C:\Users\<你的用户名>`。放好后新开对话即可生效。

---

## 二、本地环境准备（首次使用检查）

1. **Python 3.8+**（必需）及常用库：
   ```bash
   pip install matplotlib numpy python-docx pymupdf
   ```
2. **导出 PDF 需要**：安装任意支持 XeLaTeX 的 TeX 发行版（如 TeX Live 2024+ 或 MiKTeX）。
3. **原生导出 `.docx`（带可编辑 Word 公式）需要**：安装 [Pandoc](https://pandoc.org/installing.html)（Windows 可直接执行 `winget install JohnMacFarlane.Pandoc`）。

---

## 三、小白直接复制可用的对话指令模板

装好 Skill 后，新开对话把你的题目/草稿/数据发给 AI，直接复制下面任意一句话发它即可：

### 场景 1：数学建模 / 课程设计论文（同时要 PDF + 可编辑 Word）
> 请使用 `academic-paper-typesetting` skill 帮我完成这篇论文的排版与可视化优化：
> 1. 采用论文模板，不要流程图、不要 AI 工具使用声明，要目录（或不要目录），正文控制在 20 页左右，参考文献为中文，附录只放核心代码。
> 2. 图表用纯矢量图，风格多样不雷同，英文数字新罗马、中文宋体、坐标轴纯黑、图例无底框不遮挡。
> 3. 除附录代码高亮外，前面所有文字和链接保持纯黑，不要出现大面积空白页。
> 4. 最后同时输出 **PDF** 和原生格式规整的 **Word（`.docx`）** 版本。

### 场景 2：给已有论文加上学校封面（不改原封面字体）
> 请使用 `academic-paper-typesetting` skill，先解析我上传的学校封面 PDF 的真实字体，不要改字体，把表单对齐调规整后，与正文合并成一个完整版 PDF。

### 场景 3：在已有论文 PDF 中间加一页成员分工
> 请使用 `academic-paper-typesetting` skill，在合适的位置插入一页「张三和李四的成员分工说明」，字体版式与原文一致，后续页码自动顺延。

### 场景 4：把现有 Markdown 或 LaTeX 论文直接转成规整的 `.docx`
> 请使用 `academic-paper-typesetting` skill 的 `export_docx.py`，把这篇文档原生导出为格式规整的 `.docx`（带三线表、可编辑公式、中英文字体规范和页码）。

### 场景 5：按需启用学术润色去 AI 味子模块（`academic-polishing`）
> 请使用 `academic-paper-typesetting` skill，并启用其中的 `academic-polishing` 可选子模块，帮我给这篇论文做一次学术去 AI 表达与证据绑定润色（绝不改动数值、公式和文献编号），然后排版输出 PDF 和 `.docx`。

---

## 四、目录结构一览

```text
academic-paper-typesetting/
├── SKILL.md                             # Agent 核心执行规范（入口）
├── README_小白使用指南.md                # 给人看的零基础安装与提示词指南
├── references/                          # 按需加载的深度参考手册与可选子模块
│   ├── template-manual.md               # 论文模板宏命令与格式规范
│   ├── visualization-guide.md           # 出版级矢量图表规范与防雷同图谱
│   ├── cover-and-postprocess.md         # 封面原字体还原、插页与 Word 导出细节
│   └── academic-polishing-module.md     # [可选子模块] 学术润色与去 AI 表达（参考 AIScientists-Dev/academic-humanizer）
├── examples/
│   └── polishing-before-after.md        # [可选子模块] 中英文学术润色前后对照示例
├── scripts/                             # 一键自动化 Python 工具集
│   ├── init_paper.py                    # 一键初始化论文模板目录
│   ├── pub_plot_kit.py                  # 出版级矢量绘图样式库
│   ├── build_and_audit.py               # 自动 XeLaTeX 编译 + 体检 + 空白页检测 + 渲染预览
│   ├── cover_and_merge.py               # 封面字体诊断、封面合并、插页与自动改页码
│   └── export_docx.py                   # 原生规整 .docx 导出引擎（OMML公式+三线表+代码高亮）
└── resources/
    ├── paper_template/                   # 离线完整《论文模板》（含字体与降级兼容补丁）
    └── page_templates/                  # 独立成员分工单页 LaTeX 模板
```
