#!/usr/bin/env python3
"""自动编译 XeLaTeX 论文、运行源码/日志检查、检测异常大面积空白并渲染巡检缩略图。"""
import argparse
import os
import shutil
import subprocess
import sys
from pathlib import Path


def find_xelatex() -> str:
    """自动查找 xelatex 可执行文件（优先 PATH，其次标准 TeX Live / MiKTeX 安装路径）。"""
    exe = shutil.which("xelatex")
    if exe:
        return exe
    candidates = [
        Path(r"C:\texlive\2026\bin\windows\xelatex.exe"),
        Path(r"C:\texlive\2025\bin\windows\xelatex.exe"),
        Path(r"C:\texlive\2024\bin\windows\xelatex.exe"),
        Path(r"C:\Program Files\MiKTeX\miktex\bin\x64\xelatex.exe"),
        Path("/Library/TeX/texbin/xelatex"),
    ]
    for c in candidates:
        if c.is_file():
            return str(c)
    raise SystemExit("[ERR] 未找到 xelatex，请安装 TeX Live 或 MiKTeX 并将 xelatex 加入系统 PATH。")


def run_xelatex(project_dir: Path, main_tex: str, passes: int = 2) -> None:
    xelatex = find_xelatex()
    print(f"[BUILD] 使用编译器：{xelatex}")
    cmd = [xelatex, "-interaction=nonstopmode", "-halt-on-error", "-file-line-error", main_tex]
    for i in range(1, passes + 1):
        print(f"[BUILD] 第 {i}/{passes} 遍编译 {main_tex} ...")
        res = subprocess.run(cmd, cwd=project_dir, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace")
        if res.returncode != 0:
            print(res.stdout[-3500:])
            raise SystemExit(f"[ERR] 第 {i} 遍编译失败（退出码 {res.returncode}）")
    # 检查日志是否要求再编一遍
    log_path = project_dir / (Path(main_tex).stem + ".log")
    if log_path.is_file():
        log_txt = log_path.read_text(encoding="utf-8", errors="replace")
        if "Rerun to get" in log_txt or "Label(s) may have changed" in log_txt:
            print("[BUILD] 日志提示引用/目录变动，追加第 3 遍编译 ...")
            res = subprocess.run(cmd, cwd=project_dir, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace")
            if res.returncode != 0:
                print(res.stdout[-3500:])
                raise SystemExit("[ERR] 第 3 遍编译失败")


def audit_pdf(pdf_path: Path, preview_dir: Path | None, render_pages: str, white_thresh: float = 0.92):
    """使用 PyMuPDF 统计页数、检测疑似大面积空白页，并渲染巡检 PNG。"""
    try:
        import pymupdf as fitz
    except ImportError:
        try:
            import fitz
        except ImportError:
            print("[WARN] 未安装 pymupdf，跳过 PDF 空白页检测与缩略图渲染（pip install pymupdf 可启用）。")
            return

    doc = fitz.open(pdf_path)
    total = len(doc)
    print(f"[AUDIT] 输出 PDF：{pdf_path.name} | 总页数：{total} 页 | 大小：{pdf_path.stat().st_size / 1024:.1f} KB")

    sparse_pages = []
    for idx in range(total):
        page = doc[idx]
        pix = page.get_pixmap(dpi=72, colorspace=fitz.csGRAY)
        raw = pix.samples
        # 统计近似纯白像素比例（灰度 > 245）
        white_ratio = sum(1 for b in raw if b > 245) / max(len(raw), 1)
        if white_ratio >= white_thresh and idx not in (0, total - 1):
            sparse_pages.append((idx + 1, white_ratio))

    if sparse_pages:
        print("[WARN] 以下中间页空白比例偏高（建议检查是否出现大图翻页导致的大面积留白）：")
        for pno, ratio in sparse_pages:
            print(f"       - 第 {pno} 页：空白占比 {ratio * 100:.1f}%")
    else:
        print("[OK] 中间页版面充实度良好，未检测到异常大面积空白页。")

    if preview_dir is not None:
        preview_dir.mkdir(parents=True, exist_ok=True)
        if render_pages == "all":
            targets = list(range(total))
        else:
            # 抽检关键页：首页、目录/正文首尾、中间代表页及所有稀疏页
            cand = {0, 1, 2, total // 3, (2 * total) // 3, max(0, total - 2), max(0, total - 1)}
            cand.update(p - 1 for p, _ in sparse_pages)
            targets = sorted(i for i in cand if 0 <= i < total)
        for i in targets:
            out_png = preview_dir / f"p_{i + 1:02d}.png"
            doc[i].get_pixmap(dpi=140).save(out_png)
        print(f"[PREVIEW] 已渲染 {len(targets)} 页巡检图至：{preview_dir}")
    doc.close()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("project_dir", type=Path, help="论文项目根目录（包含 论文.tex 与 format.cls）")
    p.add_argument("--main", default="论文.tex", help="主 .tex 文件名（默认 论文.tex）")
    p.add_argument("--passes", type=int, default=2, help="默认编译遍数（默认 2，必要时自动补编第 3 遍）")
    p.add_argument("--final", action="store_true", help="按交稿模式运行 tools/check.py（禁止残留 FillIn/TODO）")
    p.add_argument("--render", choices=["key", "all", "none"], default="key", help="渲染巡检图范围")
    p.add_argument("--clean-aux", action="store_true", help="编译成功后清理 .aux/.out/.toc/.xdv 等中间文件")
    args = p.parse_args()

    proj = args.project_dir.resolve()
    run_xelatex(proj, args.main, args.passes)

    check_py = proj / "tools" / "check.py"
    if check_py.is_file():
        cmd = [sys.executable, str(check_py), "--main", args.main]
        if args.final:
            cmd.append("--final")
        print(f"[CHECK] 运行 {check_py.name} ...")
        res = subprocess.run(cmd, cwd=proj)
        if res.returncode != 0:
            raise SystemExit(f"[ERR] {check_py.name} 检查未通过，请按提示修复后重新编译。")

    pdf_path = proj / (Path(args.main).stem + ".pdf")
    preview_dir = None if args.render == "none" else (proj / "preview")
    audit_pdf(pdf_path, preview_dir, args.render)

    if args.clean_aux:
        stem = Path(args.main).stem
        for ext in (".aux", ".out", ".toc", ".xdv", ".fls", ".fdb_latexmk", ".synctex.gz"):
            f = proj / (stem + ext)
            if f.is_file():
                f.unlink()
        print("[CLEAN] 已清理 LaTeX 中间辅助文件。")


if __name__ == "__main__":
    main()
