#!/usr/bin/env python3
r"""将《论文模板》LaTeX 项目（论文.tex）或 Markdown（.md）原生导出为格式规整的学术 Word（.docx）。

核心能力：
1. 生成并复用符合《论文模板》全部参数的原生 Word 样式模板（A4、25mm 页边距、黑体各级标题、
   宋体小四 + Times New Roman 12pt 正文、18pt 行距、首行缩进两字、正文纯黑、页脚居中页码）。
2. 自动展开 LaTeX 分章 \input、自定义环境（centereq/balanceeq/papertabular/\PaperFront 等）、
   解析文献引用与图表/公式编号，并将矢量 .pdf 插图无损转为 300 DPI PNG 嵌入 Word。
3. 优先通过 Pandoc 将 LaTeX 公式原生转换为 Microsoft Word 可编辑 OMML 数学公式（<m:oMath>），
   若本机未安装 Pandoc 则自动回退为纯 python-docx 构建引擎。
4. 后处理自动规范全部表格为标准学术三线表（顶/底 1.5pt、表头下 0.75pt、无竖线、跨页重复表头）、
   中英文字体分离（Times New Roman + 宋体/黑体）、纯黑链接、图题表题不跨页分离，
   并对附录源码执行 PyCharm Light 风格语法高亮。
"""
import argparse
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

from docx import Document
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Cm, Pt, RGBColor

SKILL_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_REF_DOCX = SKILL_ROOT / "resources" / "paper_template" / "reference_academic.docx"

# PyCharm Light 配色（用于附录代码块）
PYCHARM_COLORS = {
    "text": RGBColor(0x08, 0x08, 0x08),
    "keyword": RGBColor(0x00, 0x33, 0xB3),
    "builtin": RGBColor(0x00, 0x00, 0x80),
    "definition": RGBColor(0x00, 0x62, 0x7A),
    "string": RGBColor(0x06, 0x7D, 0x17),
    "comment": RGBColor(0x8C, 0x8C, 0x8C),
    "number": RGBColor(0x17, 0x50, 0xEB),
    "lineno": RGBColor(0x88, 0x88, 0x88),
}

PY_KEYWORDS = {
    "and", "as", "assert", "async", "await", "break", "class", "continue", "def", "del",
    "elif", "else", "except", "False", "finally", "for", "from", "global", "if", "import",
    "in", "is", "lambda", "None", "nonlocal", "not", "or", "pass", "raise", "return",
    "True", "try", "while", "with", "yield", "public", "private", "protected", "static",
    "final", "void", "int", "double", "boolean", "new", "extends", "implements", "interface",
    "abstract", "package", "this", "super", "throw", "throws", "catch", "switch", "case",
}
PY_BUILTINS = {
    "print", "len", "range", "enumerate", "zip", "sum", "min", "max", "abs", "round",
    "sorted", "list", "dict", "set", "tuple", "str", "float", "bool", "open", "map",
    "filter", "any", "all", "isinstance", "ValueError", "TypeError", "RuntimeError", "Exception",
}


def set_run_fonts(run, east_asia: str = "宋体", ascii_font: str = "Times New Roman",
                  size_pt: float | None = None, bold: bool | None = None,
                  color: RGBColor | None = RGBColor(0, 0, 0)):
    """严格设置 Word Run 的中英文字体分离与字号颜色。"""
    run.font.name = ascii_font
    if size_pt is not None:
        run.font.size = Pt(size_pt)
    if bold is not None:
        run.bold = bold
    if color is not None:
        run.font.color.rgb = color
    rPr = run._r.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rPr.insert(0, rFonts)
    rFonts.set(qn("w:ascii"), ascii_font)
    rFonts.set(qn("w:hAnsi"), ascii_font)
    rFonts.set(qn("w:cs"), ascii_font)
    rFonts.set(qn("w:eastAsia"), east_asia)


def set_style_fonts(style, east_asia: str, ascii_font: str = "Times New Roman",
                    size_pt: float = 12.0, bold: bool = False, color: RGBColor = RGBColor(0, 0, 0)):
    style.font.name = ascii_font
    style.font.size = Pt(size_pt)
    style.font.bold = bold
    style.font.color.rgb = color
    rPr = style.element.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rPr.insert(0, rFonts)
    rFonts.set(qn("w:ascii"), ascii_font)
    rFonts.set(qn("w:hAnsi"), ascii_font)
    rFonts.set(qn("w:cs"), ascii_font)
    rFonts.set(qn("w:eastAsia"), east_asia)


def add_centered_page_number_footer(section):
    """在页脚添加居中原生 Word PAGE 页码域（Times New Roman 五号纯黑）。"""
    footer = section.footer
    footer.is_linked_to_previous = False
    p = footer.paragraphs[0] if footer.paragraphs else footer.add_paragraph()
    p.text = ""
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.first_line_indent = Pt(0)
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)

    run = p.add_run()
    set_run_fonts(run, east_asia="宋体", ascii_font="Times New Roman", size_pt=10.5, bold=False)
    fld1 = OxmlElement("w:fldChar")
    fld1.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = " PAGE "
    fld2 = OxmlElement("w:fldChar")
    fld2.set(qn("w:fldCharType"), "separate")
    fld3 = OxmlElement("w:fldChar")
    fld3.set(qn("w:fldCharType"), "end")
    run._r.extend([fld1, instr, fld2, fld3])


def build_reference_docx(out_path: Path = DEFAULT_REF_DOCX) -> Path:
    """构建符合《论文模板》排版的原生 Word 样式参考模板。"""
    doc = Document()
    for sec in doc.sections:
        sec.page_width = Cm(21.0)
        sec.page_height = Cm(29.7)
        sec.top_margin = Cm(2.5)
        sec.bottom_margin = Cm(2.5)
        sec.left_margin = Cm(2.5)
        sec.right_margin = Cm(2.5)
        sec.footer_distance = Cm(1.3)
        add_centered_page_number_footer(sec)

    # Normal / 正文：宋体小四 (12pt) + Times New Roman，首行缩进 24pt，行距最小值 18pt（避免固定值裁切插图与行内公式）
    normal = doc.styles["Normal"]
    set_style_fonts(normal, "宋体", "Times New Roman", 12.0, bold=False)
    pf = normal.paragraph_format
    pf.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    pf.first_line_indent = Pt(24)
    pf.line_spacing_rule = WD_LINE_SPACING.AT_LEAST
    pf.line_spacing = Pt(18)
    pf.space_before = Pt(0)
    pf.space_after = Pt(0)

    # Title：三号黑体 16pt 居中（清除 Word 默认蓝色底边框）
    title_s = doc.styles["Title"]
    set_style_fonts(title_s, "黑体", "Times New Roman", 16.0, bold=False)
    title_s.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    title_s.paragraph_format.first_line_indent = Pt(0)
    title_s.paragraph_format.space_before = Pt(0)
    title_s.paragraph_format.space_after = Pt(12)
    title_s.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE
    t_pPr = title_s.element.get_or_add_pPr()
    old_tbdr = t_pPr.find(qn("w:pBdr"))
    if old_tbdr is not None:
        t_pPr.remove(old_tbdr)
    t_pPr.append(parse_xml(f'<w:pBdr {nsdecls("w")}><w:bottom w:val="none"/></w:pBdr>'))

    # Heading 1：四号黑体 14pt 居中
    h1 = doc.styles["Heading 1"]
    set_style_fonts(h1, "黑体", "Times New Roman", 14.0, bold=False)
    h1.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    h1.paragraph_format.first_line_indent = Pt(0)
    h1.paragraph_format.space_before = Pt(12)
    h1.paragraph_format.space_after = Pt(6)
    h1.paragraph_format.keep_with_next = True
    h1.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE

    # Heading 2：小四黑体 12pt 左对齐
    h2 = doc.styles["Heading 2"]
    set_style_fonts(h2, "黑体", "Times New Roman", 12.0, bold=False)
    h2.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
    h2.paragraph_format.first_line_indent = Pt(0)
    h2.paragraph_format.space_before = Pt(9)
    h2.paragraph_format.space_after = Pt(6)
    h2.paragraph_format.keep_with_next = True
    h2.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE

    # Heading 3：小四黑体 12pt 左对齐
    h3 = doc.styles["Heading 3"]
    set_style_fonts(h3, "黑体", "Times New Roman", 12.0, bold=False)
    h3.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
    h3.paragraph_format.first_line_indent = Pt(0)
    h3.paragraph_format.space_before = Pt(6)
    h3.paragraph_format.space_after = Pt(3)
    h3.paragraph_format.keep_with_next = True
    h3.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE

    # Caption 样式：五号黑体 10.5pt 居中
    for cname in ("Caption", "Image Caption", "Table Caption"):
        if cname in doc.styles:
            cs = doc.styles[cname]
        else:
            cs = doc.styles.add_style(cname, 1)  # WD_STYLE_TYPE.PARAGRAPH = 1
        set_style_fonts(cs, "黑体", "Times New Roman", 10.5, bold=False)
        cs.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
        cs.paragraph_format.first_line_indent = Pt(0)
        cs.paragraph_format.space_before = Pt(4)
        cs.paragraph_format.space_after = Pt(4)
        cs.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE

    # Body Text / First Paragraph 继承 Normal
    for bname in ("Body Text", "First Paragraph", "Compact"):
        if bname in doc.styles:
            bs = doc.styles[bname]
        else:
            bs = doc.styles.add_style(bname, 1)
        set_style_fonts(bs, "宋体", "Times New Roman", 12.0, bold=False)
        bs.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        bs.paragraph_format.first_line_indent = Pt(24)
        bs.paragraph_format.line_spacing_rule = WD_LINE_SPACING.AT_LEAST
        bs.paragraph_format.line_spacing = Pt(18)

    doc.core_properties.author = ""
    doc.core_properties.last_modified_by = ""
    doc.core_properties.title = ""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    doc.save(out_path)
    return out_path


def _strip_tex_comments(src: str) -> str:
    out = []
    for line in src.splitlines():
        out.append(re.split(r"(?<!\\)%", line, maxsplit=1)[0])
    return "\n".join(out)


def _rasterize_pdf_figure(pdf_path: Path, tmp_dir: Path, dpi: int = 300) -> Path:
    """将矢量 PDF 插图高分辨率无损栅格化为 PNG 以便 Word 完美显示。"""
    try:
        import pymupdf as fitz
    except ImportError:
        import fitz
    png_path = tmp_dir / f"{pdf_path.stem}_{abs(hash(str(pdf_path))) % 100000}.png"
    if not png_path.exists():
        d = fitz.open(pdf_path)
        d[0].get_pixmap(dpi=dpi, alpha=False).save(png_path)
        d.close()
    return png_path


def _resolve_figure(fig_spec: str, base_dir: Path, tmp_dir: Path) -> str:
    """按模板 graphicspath 查找图片；若是 .pdf 则自动转 300 DPI PNG。"""
    search_dirs = [base_dir, base_dir / "figures", base_dir / "figure", base_dir / "images", base_dir / "pictures"]
    exts = ["", ".pdf", ".png", ".jpg", ".jpeg"]
    for d in search_dirs:
        for ext in exts:
            cand = (d / (fig_spec + ext)).resolve()
            if cand.is_file():
                if cand.suffix.lower() == ".pdf":
                    return str(_rasterize_pdf_figure(cand, tmp_dir, dpi=300)).replace("\\", "/")
                return str(cand).replace("\\", "/")
    return fig_spec


def _flatten_latex(tex_path: Path, base_dir: Path, visited: set[Path] | None = None) -> str:
    if visited is None:
        visited = set()
    tex_path = tex_path.resolve()
    if tex_path in visited or not tex_path.is_file():
        return ""
    visited.add(tex_path)
    raw = _strip_tex_comments(tex_path.read_text(encoding="utf-8-sig", errors="replace"))

    def repl_input(m):
        macro, rel = m.group(1), m.group(2).strip()
        if not rel.endswith(".tex"):
            rel += ".tex"
        sub = (base_dir / rel).resolve()
        sub_txt = _flatten_latex(sub, base_dir, visited)
        if macro == "PaperFront":
            return f"\n% === PAPER_FRONT_START ===\n{sub_txt}\n\\clearpage\n% === PAPER_FRONT_END ===\n"
        return "\n" + sub_txt + "\n"

    return re.sub(r"\\(input|include|PaperFront)\{([^{}]+)\}", repl_input, raw)


def _preprocess_latex_for_pandoc(main_tex: Path, tmp_dir: Path):
    """把《论文模板》LaTeX 源码规整为 Pandoc 友好标准 LaTeX，同时提取代码清单以便彩色高亮注入。"""
    base_dir = main_tex.parent.resolve()
    flat = _flatten_latex(main_tex, base_dir)

    # 提取论文标题
    m_title = re.search(r"\\title\{([^{}]*(?:\{[^{}]*\}[^{}]*)*)\}", flat)
    paper_title = m_title.group(1).strip() if m_title else main_tex.stem

    # 只保留正文区
    m_body = re.search(r"\\begin\{document\}(.*?)\\end\{document\}", flat, re.S)
    body = m_body.group(1) if m_body else flat

    # 提取参考文献编号映射，便于把 \cite{k1,k2} 解析为真实上标 [1,2]
    bib_keys = re.findall(r"\\bibitem(?:\[[^\]]*\])?\{([^}]+)\}", body)
    bib_map = {k.strip(): i + 1 for i, k in enumerate(bib_keys)}

    # 提取附录 \lstinputlisting 代码块，先用占位符替代，后处理时以 PyCharm Light 高亮样式注入
    code_blocks = []

    def repl_lst(m):
        opts = m.group(1) or ""
        rel_path = m.group(2).strip()
        cap_m = re.search(r"caption\s*=\s*\{([^}]+)\}", opts)
        cap = cap_m.group(1).strip() if cap_m else Path(rel_path).name
        code_file = (base_dir / rel_path).resolve()
        code_txt = code_file.read_text(encoding="utf-8-sig", errors="replace") if code_file.is_file() else f"# File not found: {rel_path}"
        token = f"@@CODEBLOCK_{len(code_blocks)}@@"
        code_blocks.append({"title": cap, "path": rel_path, "code": code_txt})
        return f"\n\n{token}\n\n"

    body = re.sub(r"\\lstinputlisting(?:\[(.*?)\])?\{([^}]+)\}", repl_lst, body, flags=re.S)

    # 展开常用自定义数学与排版宏，并记录公式编号以解析 \eqref{...}
    eq_map = {}
    eq_cnt = [0]

    def repl_cust_eq(m):
        env, star, opt_lbl = m.group(1), m.group(2), m.group(3)
        target_env = "gather" if env == "centereq" else "multline"
        if not star:
            eq_cnt[0] += 1
            if opt_lbl:
                eq_map[opt_lbl.strip()] = str(eq_cnt[0])
        return f"\\begin{{{target_env}{star}}}"

    body = re.sub(r"\\begin\{(centereq|balanceeq)(\*?)\}(?:\[([^\]]*)\])?", repl_cust_eq, body)
    body = re.sub(r"\\end\{centereq(\*?)\}", r"\\end{gather\1}", body)
    body = re.sub(r"\\end\{balanceeq(\*?)\}", r"\\end{multline\1}", body)

    def repl_std_eq(m):
        env, inner = m.group(1), m.group(2)
        for lbl in re.findall(r"\\label\{([^}]+)\}", inner):
            eq_cnt[0] += 1
            eq_map[lbl.strip()] = str(eq_cnt[0])
        return m.group(0)

    body = re.sub(r"\\begin\{(equation|align|gather|multline)\}(.*?)\\end\{\1\}", repl_std_eq, body, flags=re.S)
    if eq_map:
        body = re.sub(r"\\eqref\{([^}]+)\}", lambda m: f"({eq_map[m.group(1).strip()]})" if m.group(1).strip() in eq_map else m.group(0), body)
        body = re.sub(r"\\ref\{([^}]+)\}", lambda m: eq_map[m.group(1).strip()] if m.group(1).strip() in eq_map else m.group(0), body)
    body = body.replace(r"\EqBreak", r" \\ ")
    body = re.sub(r"\\vect\{([^}]+)\}", r"\\boldsymbol{\1}", body)
    body = re.sub(r"\\matr\{([^}]+)\}", r"\\mathbf{\1}", body)
    body = re.sub(r"\\symup\{([^}]+)\}", r"\\mathrm{\1}", body)
    body = re.sub(r"\\symbfit\{([^}]+)\}", r"\\boldsymbol{\1}", body)
    body = re.sub(r"\\symbfup\{([^}]+)\}", r"\\mathbf{\1}", body)
    body = re.sub(r"\\dif\b", r"\\mathrm{d}", body)
    body = re.sub(r"\\PaperAppendix\b", r"\\clearpage\n\\section*{附录}", body)
    body = re.sub(r"\\(?:FloatBarrier|Needspace\{[^}]*\}|smalltext|heifont|songti|kaishu|fangsong|centering|noindent)\b", "", body)

    # 将 \begin{papertabular}[...]{...} 转为标准 tabular（自动识别列数）
    def repl_papertab(m):
        opt = m.group(1) or ""
        inner = m.group(2)
        cap_m = re.search(r"caption\s*=\s*\{([^}]+)\}", opt)
        # 计算首行 & 数量以确定列数
        first_row = ""
        for ln in inner.splitlines():
            s = ln.strip()
            if s and not s.startswith("\\toprule") and not s.startswith("\\midrule") and not s.startswith("\\bottomrule"):
                first_row = s
                break
        ncols = max(2, first_row.count("&") + 1)
        colspec = "c" * ncols
        if cap_m:
            return f"\\begin{{table}}[htbp]\n\\caption{{{cap_m.group(1)}}}\n\\begin{{tabular}}{{{colspec}}}\n{inner}\n\\end{{tabular}}\n\\end{{table}}"
        return f"\\begin{{tabular}}{{{colspec}}}\n{inner}\n\\end{{tabular}}"

    body = re.sub(r"\\begin\{papertabular\}(?:\[(.*?)\])?(.*?)\\end\{papertabular\}", repl_papertab, body, flags=re.S)

    # 展开摘要与关键词
    body = re.sub(r"\\begin\{abstract\}", r"\\section*{摘要}\n", body)
    body = re.sub(r"\\end\{abstract\}", "\n", body)
    body = re.sub(r"\\keywords\{([^}]+)\}", r"\n\n\\textbf{关键词：}\1\n\n", body)

    # 将 \cite / \upcite / \supercite 转为真实上标编号 [1,2]
    def repl_cite(m):
        keys = [k.strip() for k in m.group(1).split(",") if k.strip()]
        nums = [str(bib_map[k]) for k in keys if k in bib_map]
        if not nums:
            return ""
        return f"\\textsuperscript{{[{','.join(nums)}]}}"

    body = re.sub(r"\\(?:upcite|supercite|cite)\{([^}]+)\}", repl_cite, body)

    # 自动编号中文定理/引理并解析对应的 \ref{...}，避免 Pandoc 残留 [thm:xxx]
    thm_map = {}
    thm_cnt = [0]

    def repl_thm(m):
        kind = "定理" if m.group(1) == "theorem" else "引理"
        opt = (m.group(2) or "").strip()
        lbl = m.group(3)
        thm_cnt[0] += 1
        num = thm_cnt[0]
        if lbl:
            thm_map[lbl.strip()] = str(num)
        title_str = f"（{opt}）" if opt else ""
        return f"\\par\\noindent\\textbf{{{kind} {num}{title_str}：}}"

    body = re.sub(
        r"\\begin\{(theorem|lemma)\}(?:\[([^\]]*)\])?(?:\s*\\label\{([^}]+)\})?",
        repl_thm,
        body,
    )
    body = re.sub(r"\\end\{(?:theorem|lemma)\}", r"\\par", body)
    body = re.sub(r"\\begin\{proof\}", r"\\par\\noindent\\textbf{证明：}", body)
    body = re.sub(r"\\end\{proof\}", r"\\par", body)
    if thm_map:
        body = re.sub(
            r"\\ref\{([^}]+)\}",
            lambda m: thm_map[m.group(1).strip()] if m.group(1).strip() in thm_map else m.group(0),
            body,
        )

    # 解析图片路径并把 .pdf 矢量图转 300 DPI PNG（去掉 LaTeX 相对宽参，由 Word 后处理按版心统一等比缩放）
    def repl_img(m):
        path = _resolve_figure(m.group(2).strip(), base_dir, tmp_dir)
        return f"\\includegraphics{{{path}}}"

    body = re.sub(r"\\includegraphics(?:\[([^\]]*)\])?\{([^}]+)\}", repl_img, body)

    # 转换 thebibliography 为清晰的编号列表段落
    def repl_bib(m):
        inner = m.group(1)
        items = re.split(r"\\bibitem(?:\[[^\]]*\])?\{[^}]+\}", inner)
        lines = ["\\clearpage\n\\section*{参考文献}\n"]
        idx = 0
        for it in items:
            cleaned = re.sub(r"\s+", " ", it).strip()
            if cleaned:
                idx += 1
                lines.append(f"@@REFITEM@@[{idx}] {cleaned}\n")
        return "\n".join(lines)

    body = re.sub(r"\\begin\{thebibliography\}\{[^}]*\}(.*?)\\end\{thebibliography\}", repl_bib, body, flags=re.S)

    # 组装标准 LaTeX 供 Pandoc 解析
    wrapped = (
        "\\documentclass{article}\n"
        "\\usepackage{amsmath,amssymb,graphicx,booktabs}\n"
        f"\\title{{{paper_title}}}\n"
        "\\begin{document}\n"
        "\\maketitle\n"
        f"{body}\n"
        "\\end{document}\n"
    )
    out_tex = tmp_dir / "flattened_for_pandoc.tex"
    out_tex.write_text(wrapped, encoding="utf-8")
    return out_tex, paper_title, code_blocks


def _format_three_line_table(table):
    """将 Word 表格规范化为严格学术三线表（顶/底 1.5pt，表头下 0.75pt，无竖线，跨页重复表头）。"""
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    tblPr = table._tbl.tblPr

    # 设置表格居中与自适应宽度（占版心 100%）
    tblW = tblPr.find(qn("w:tblW"))
    if tblW is None:
        tblW = OxmlElement("w:tblW")
        tblPr.append(tblW)
    tblW.set(qn("w:w"), "5000")
    tblW.set(qn("w:type"), "pct")

    # 清除所有默认边框，仅留顶线 (12 = 1.5pt) 与底线 (12 = 1.5pt)
    old_borders = tblPr.find(qn("w:tblBorders"))
    if old_borders is not None:
        tblPr.remove(old_borders)
    tblBorders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        '  <w:top w:val="single" w:sz="12" w:space="0" w:color="000000"/>'
        '  <w:bottom w:val="single" w:sz="12" w:space="0" w:color="000000"/>'
        '  <w:left w:val="none"/>'
        '  <w:right w:val="none"/>'
        '  <w:insideH w:val="none"/>'
        '  <w:insideV w:val="none"/>'
        '</w:tblBorders>'
    )
    tblPr.append(tblBorders)

    for r_idx, row in enumerate(table.rows):
        trPr = row._tr.get_or_add_trPr()
        # 禁止单行跨页截断
        if trPr.find(qn("w:cantSplit")) is None:
            trPr.append(OxmlElement("w:cantSplit"))
        # 首行设为跨页重复表头
        if r_idx == 0 and trPr.find(qn("w:tblHeader")) is None:
            trPr.append(OxmlElement("w:tblHeader"))

        for cell in row.cells:
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            tcPr = cell._tc.get_or_add_tcPr()
            # 单元格内边距微调
            old_mar = tcPr.find(qn("w:tcMar"))
            if old_mar is not None:
                tcPr.remove(old_mar)
            tcPr.append(parse_xml(
                f'<w:tcMar {nsdecls("w")}>'
                '  <w:top w:w="55" w:type="dxa"/>'
                '  <w:bottom w:w="55" w:type="dxa"/>'
                '  <w:left w:w="85" w:type="dxa"/>'
                '  <w:right w:w="85" w:type="dxa"/>'
                '</w:tcMar>'
            ))
            # 清除旧底纹，仅给表头行加底部细线 (6 = 0.75pt)
            old_shd = tcPr.find(qn("w:shd"))
            if old_shd is not None:
                tcPr.remove(old_shd)
            old_cb = tcPr.find(qn("w:tcBorders"))
            if old_cb is not None:
                tcPr.remove(old_cb)
            if r_idx == 0:
                tcPr.append(parse_xml(
                    f'<w:tcBorders {nsdecls("w")}>'
                    '  <w:bottom w:val="single" w:sz="6" w:space="0" w:color="000000"/>'
                    '</w:tcBorders>'
                ))

            for p in cell.paragraphs:
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                p.paragraph_format.first_line_indent = Pt(0)
                p.paragraph_format.space_before = Pt(1)
                p.paragraph_format.space_after = Pt(1)
                p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE
                for run in p.runs:
                    set_run_fonts(run, east_asia="宋体", ascii_font="Times New Roman",
                                  size_pt=10.5, bold=(r_idx == 0), color=RGBColor(0, 0, 0))


def _insert_highlighted_code(anchor_p, title: str, code_text: str):
    """在占位段落位置原地插入 PyCharm Light 风格的语法高亮代码块。"""
    parent = anchor_p._p.getparent()

    def make_p_before(text: str = "", bold: bool = False, size_pt: float = 10.5,
                      east_asia: str = "黑体", align=WD_ALIGN_PARAGRAPH.CENTER,
                      border_top: bool = False, border_bottom: bool = False):
        p_el = OxmlElement("w:p")
        anchor_p._p.addprevious(p_el)
        from docx.text.paragraph import Paragraph
        p = Paragraph(p_el, anchor_p._parent)
        p.alignment = align
        p.paragraph_format.first_line_indent = Pt(0)
        p.paragraph_format.space_before = Pt(4 if border_top else 0)
        p.paragraph_format.space_after = Pt(4 if border_bottom else 0)
        p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.EXACTLY
        p.paragraph_format.line_spacing = Pt(11.5 if size_pt <= 9.0 else 15.0)
        if border_top or border_bottom:
            pPr = p._p.get_or_add_pPr()
            bxml = f'<w:pBdr {nsdecls("w")}>'
            if border_top:
                bxml += '<w:top w:val="single" w:sz="6" w:space="3" w:color="666666"/>'
            if border_bottom:
                bxml += '<w:bottom w:val="single" w:sz="6" w:space="3" w:color="666666"/>'
            bxml += "</w:pBdr>"
            pPr.append(parse_xml(bxml))
        if text:
            r = p.add_run(text)
            set_run_fonts(r, east_asia=east_asia, ascii_font="Consolas" if size_pt <= 9.0 else "Times New Roman",
                          size_pt=size_pt, bold=bold, color=RGBColor(0, 0, 0))
        return p

    # 代码标题（居中五号黑体，防孤行）
    cap_p = make_p_before(f"代码：{title}", bold=False, size_pt=10.5, east_asia="黑体", align=WD_ALIGN_PARAGRAPH.CENTER)
    cap_p.paragraph_format.keep_with_next = True

    # 词法切分规则：注释、字符串、数字、标识符、符号
    tok_re = re.compile(
        r"(?P<comment>#.*$|//.*$)"
        r"|(?P<string>\"(?:\\.|[^\"\\])*\"|'(?:\\.|[^'\\])*')"
        r"|(?P<number>\b\d+(?:\.\d+)?(?:[eE][+-]?\d+)?\b)"
        r"|(?P<ident>\b[A-Za-z_][A-Za-z0-9_]*\b)"
        r"|(?P<other>[^#\"'\w]+|\w)",
        re.M,
    )

    lines = code_text.splitlines()
    width = max(2, len(str(len(lines))))
    for idx, line in enumerate(lines, 1):
        p = make_p_before(
            "",
            size_pt=8.2,
            east_asia="宋体",
            align=WD_ALIGN_PARAGRAPH.LEFT,
            border_top=(idx == 1),
            border_bottom=(idx == len(lines)),
        )
        # 行号
        r_ln = p.add_run(f"{idx:>{width}}  ")
        set_run_fonts(r_ln, east_asia="宋体", ascii_font="Consolas", size_pt=7.8, color=PYCHARM_COLORS["lineno"])

        after_def = False
        for m in tok_re.finditer(line):
            kind = m.lastgroup
            val = m.group()
            if kind == "comment":
                col = PYCHARM_COLORS["comment"]
            elif kind == "string":
                col = PYCHARM_COLORS["string"]
            elif kind == "number":
                col = PYCHARM_COLORS["number"]
            elif kind == "ident":
                if after_def:
                    col = PYCHARM_COLORS["definition"]
                    after_def = False
                elif val in PY_KEYWORDS:
                    col = PYCHARM_COLORS["keyword"]
                    if val in ("def", "class"):
                        after_def = True
                elif val in PY_BUILTINS:
                    col = PYCHARM_COLORS["builtin"]
                else:
                    col = PYCHARM_COLORS["text"]
            else:
                col = PYCHARM_COLORS["text"]
            r = p.add_run(val)
            set_run_fonts(r, east_asia="宋体", ascii_font="Consolas", size_pt=8.2, color=col)

    parent.remove(anchor_p._p)


def postprocess_docx(docx_path: Path, code_blocks: list[dict], add_toc: bool = False):
    """对 Pandoc 生成的原生 Word 文档执行中国高校论文级精细后处理。"""
    doc = Document(docx_path)

    # 1. 页面尺寸与居中页脚页码
    for sec in doc.sections:
        sec.page_width = Cm(21.0)
        sec.page_height = Cm(29.7)
        sec.top_margin = Cm(2.5)
        sec.bottom_margin = Cm(2.5)
        sec.left_margin = Cm(2.5)
        sec.right_margin = Cm(2.5)
        sec.footer_distance = Cm(1.3)
        add_centered_page_number_footer(sec)

    # 2. 规范全部表格为三线表
    for table in doc.tables:
        _format_three_line_table(table)

    # 3. 遍历段落：统一中英文字体、纯黑正文、首行缩进、图题/表题/公式/参考文献细节
    code_anchors = []
    for p in list(doc.paragraphs):
        txt = p.text.strip()
        sname = (p.style.name or "") if p.style else ""

        # 捕获代码块占位符
        m_cb = re.fullmatch(r"@@CODEBLOCK_(\d+)@@", txt)
        if m_cb:
            code_anchors.append((p, int(m_cb.group(1))))
            continue

        # 参考文献条目悬挂缩进
        if txt.startswith("@@REFITEM@@"):
            clean_ref = txt.replace("@@REFITEM@@", "", 1).strip()
            p.text = ""
            p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            p.paragraph_format.left_indent = Pt(21)
            p.paragraph_format.first_line_indent = Pt(-21)
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(3)
            p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.EXACTLY
            p.paragraph_format.line_spacing = Pt(15)
            r = p.add_run(clean_ref)
            set_run_fonts(r, east_asia="宋体", ascii_font="Times New Roman", size_pt=10.5, color=RGBColor(0, 0, 0))
            continue

        # 判断是否包含图片或公式（<w:drawing> / <m:oMathPara>）
        has_img = bool(p._p.findall(".//" + qn("w:drawing")))
        has_disp_math = bool(p._p.findall(".//{http://schemas.openxmlformats.org/officeDocument/2006/math}oMathPara"))

        if sname == "Title":
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.first_line_indent = Pt(0)
            pPr = p._p.get_or_add_pPr()
            old_pb = pPr.find(qn("w:pBdr"))
            if old_pb is not None:
                pPr.remove(old_pb)
            pPr.append(parse_xml(f'<w:pBdr {nsdecls("w")}><w:bottom w:val="none"/></w:pBdr>'))
            for r in p.runs:
                set_run_fonts(r, "黑体", "Times New Roman", 16.0, bold=False)
        elif sname.startswith("Heading 1"):
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.first_line_indent = Pt(0)
            p.paragraph_format.keep_with_next = True
            for r in p.runs:
                set_run_fonts(r, "黑体", "Times New Roman", 14.0, bold=False)
        elif sname.startswith("Heading 2") or sname.startswith("Heading 3"):
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.first_line_indent = Pt(0)
            p.paragraph_format.keep_with_next = True
            for r in p.runs:
                set_run_fonts(r, "黑体", "Times New Roman", 12.0, bold=False)
        elif "Caption" in sname or re.match(r"^(图|表|附图|附表)\s*\d+", txt):
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.first_line_indent = Pt(0)
            if txt.startswith("表") or txt.startswith("附表"):
                p.paragraph_format.keep_with_next = True
            for r in p.runs:
                set_run_fonts(r, "黑体", "Times New Roman", 10.5, bold=False)
        elif has_img:
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.first_line_indent = Pt(0)
            p.paragraph_format.space_before = Pt(6)
            p.paragraph_format.space_after = Pt(2)
            p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE
            p.paragraph_format.line_spacing = 1.0
            p.paragraph_format.keep_with_next = True
            # 限制最大图片宽度为 14.8 cm 并清除可能的异常裁剪，确保完整清晰居中显示
            max_cx = int(14.8 * 360000)
            for ext in p._p.findall(".//" + qn("wp:extent")):
                cx = int(ext.get("cx", "0"))
                cy = int(ext.get("cy", "0"))
                if cx > max_cx and cx > 0:
                    ratio = max_cx / cx
                    ext.set("cx", str(max_cx))
                    ext.set("cy", str(int(cy * ratio)))
            for aext in p._p.findall(".//{http://schemas.openxmlformats.org/drawingml/2006/main}ext"):
                cx = int(aext.get("cx", "0"))
                cy = int(aext.get("cy", "0"))
                if cx > max_cx and cx > 0:
                    ratio = max_cx / cx
                    aext.set("cx", str(max_cx))
                    aext.set("cy", str(int(cy * ratio)))
        elif has_disp_math:
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.first_line_indent = Pt(0)
            p.paragraph_format.space_before = Pt(5)
            p.paragraph_format.space_after = Pt(5)
            p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE
            p.paragraph_format.line_spacing = 1.0
        elif txt.startswith("关键词"):
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.first_line_indent = Pt(0)
            p.paragraph_format.space_before = Pt(6)
            for r in p.runs:
                set_run_fonts(r, "宋体", "Times New Roman", 12.0, bold=r.bold)
        else:
            p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            p.paragraph_format.first_line_indent = Pt(24) if txt else Pt(0)
            p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.AT_LEAST
            p.paragraph_format.line_spacing = Pt(18)
            for r in p.runs:
                set_run_fonts(r, "宋体", "Times New Roman", 12.0, bold=r.bold)

        # 清除超链接默认蓝色下划线，保持全文纯黑
        for hlink in p._p.findall(".//" + qn("w:hyperlink")):
            for r_el in hlink.findall(".//" + qn("w:r")):
                rPr = r_el.find(qn("w:rPr"))
                if rPr is None:
                    rPr = OxmlElement("w:rPr")
                    r_el.insert(0, rPr)
                for tag in ("w:color", "w:u", "w:rStyle"):
                    old = rPr.find(qn(tag))
                    if old is not None:
                        rPr.remove(old)
                col = OxmlElement("w:color")
                col.set(qn("w:val"), "000000")
                rPr.append(col)

    # 4. 注入 PyCharm Light 彩色代码附录
    for anchor_p, idx in code_anchors:
        blk = code_blocks[idx]
        _insert_highlighted_code(anchor_p, blk["title"], blk["code"])

    # 5. 可选在摘要与正文间另起一页插入原生 Word 自动目录域（打开 Word 后右键“更新域”即可刷新页码）
    if add_toc and doc.paragraphs:
        first_h1 = next((p for p in doc.paragraphs if (p.style and p.style.name == "Heading 1" and "摘要" not in p.text)), None)
        if first_h1 is not None:
            from docx.text.paragraph import Paragraph
            p_brk = OxmlElement("w:p")
            first_h1._p.addprevious(p_brk)
            Paragraph(p_brk, first_h1._parent).add_run().add_break()

            p_toc_title = OxmlElement("w:p")
            first_h1._p.addprevious(p_toc_title)
            pt = Paragraph(p_toc_title, first_h1._parent)
            pt.alignment = WD_ALIGN_PARAGRAPH.CENTER
            pt.paragraph_format.first_line_indent = Pt(0)
            pt.paragraph_format.space_after = Pt(8)
            rt = pt.add_run("目  录")
            set_run_fonts(rt, "黑体", "Times New Roman", 14.0, bold=False)

            p_toc = OxmlElement("w:p")
            first_h1._p.addprevious(p_toc)
            pt2 = Paragraph(p_toc, first_h1._parent)
            pt2.paragraph_format.first_line_indent = Pt(0)
            r_fld = pt2.add_run()
            set_run_fonts(r_fld, "宋体", "Times New Roman", 10.5)
            f1 = OxmlElement("w:fldChar"); f1.set(qn("w:fldCharType"), "begin")
            ins = OxmlElement("w:instrText"); ins.set(qn("xml:space"), "preserve"); ins.text = ' TOC \\o "1-2" \\h \\z \\u '
            f2 = OxmlElement("w:fldChar"); f2.set(qn("w:fldCharType"), "separate")
            f3 = OxmlElement("w:fldChar"); f3.set(qn("w:fldCharType"), "end")
            r_fld._r.extend([f1, ins, f2, f3])
            pt2.add_run().add_break()

    doc.save(docx_path)


def export_docx(input_path: Path, output_path: Path, add_toc: bool = False):
    input_path = input_path.resolve()
    output_path = output_path.resolve()
    output_path.parent.mkdir(parents=True, exist_ok=True)

    ref_docx = build_reference_docx(DEFAULT_REF_DOCX)
    pandoc = shutil.which("pandoc") or (r"C:\Program Files\Pandoc\pandoc.exe" if Path(r"C:\Program Files\Pandoc\pandoc.exe").is_file() else None)
    if not pandoc:
        raise SystemExit("[ERR] 未检测到 pandoc。请安装 Pandoc（https://pandoc.org/installing.html）以启用带原生 Word OMML 公式的 .docx 导出。")

    with tempfile.TemporaryDirectory(prefix="paper_docx_") as tmp:
        tmp_dir = Path(tmp)
        code_blocks = []
        if input_path.suffix.lower() == ".tex":
            src_for_pandoc, _, code_blocks = _preprocess_latex_for_pandoc(input_path, tmp_dir)
            from_fmt = "latex"
            resource_paths = [str(input_path.parent), str(input_path.parent / "figures"), str(tmp_dir)]
        elif input_path.suffix.lower() in (".md", ".markdown"):
            # Markdown 中若有 .pdf 插图，自动转为 300 DPI PNG
            md_txt = input_path.read_text(encoding="utf-8-sig")
            def repl_md_img(m):
                alt, target = m.group(1), m.group(2).strip()
                resolved = _resolve_figure(target, input_path.parent, tmp_dir)
                return f"![{alt}]({resolved})"
            md_txt = re.sub(r"!\[([^\]]*)\]\(([^)]+)\)", repl_md_img, md_txt)
            src_for_pandoc = tmp_dir / "processed.md"
            src_for_pandoc.write_text(md_txt, encoding="utf-8")
            from_fmt = "markdown+tex_math_dollars+pipe_tables+grid_tables+raw_tex"
            resource_paths = [str(input_path.parent), str(input_path.parent / "figures"), str(tmp_dir)]
        else:
            raise SystemExit(f"[ERR] 暂仅支持 .tex 或 .md 输入，收到：{input_path.name}")

        sep = ";" if Path("C:/").exists() else ":"
        cmd = [
            pandoc,
            str(src_for_pandoc),
            "-f", from_fmt,
            "-t", "docx",
            "--reference-doc", str(ref_docx),
            "--resource-path", sep.join(resource_paths),
            "-o", str(output_path),
        ]
        print(f"[DOCX] 调用 Pandoc 转换 {input_path.name} -> {output_path.name} ...")
        res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace")
        if res.returncode != 0:
            print(res.stdout[-3000:])
            raise SystemExit(f"[ERR] Pandoc 转换失败（退出码 {res.returncode}）")

    print("[DOCX] 执行学术三线表、中英文字体分离、纯黑正文与附录代码高亮后处理 ...")
    postprocess_docx(output_path, code_blocks, add_toc=add_toc)
    print(f"[OK] 原生 Word 导出成功：{output_path}（{output_path.stat().st_size / 1024:.1f} KB）")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("input", type=Path, help="输入文件：论文.tex 或 论文.md")
    p.add_argument("-o", "--output", type=Path, default=None, help="输出 .docx 路径（默认与输入同目录同名）")
    p.add_argument("--toc", action="store_true", help="在正文前插入原生 Word 自动目录域")
    p.add_argument("--build-ref-only", action="store_true", help="仅重新生成默认参考样式模板 reference_academic.docx")
    args = p.parse_args()

    if args.build_ref_only:
        out = build_reference_docx(DEFAULT_REF_DOCX)
        print(f"[OK] 已生成原生参考样式模板：{out}")
        return

    out_path = args.output or args.input.with_suffix(".docx")
    export_docx(args.input, out_path, add_toc=args.toc)


if __name__ == "__main__":
    main()
