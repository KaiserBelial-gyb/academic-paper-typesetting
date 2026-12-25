#!/usr/bin/env python3
"""一键初始化中文学术论文 / 数学建模 / 课程设计 LaTeX 项目（基于论文模板 增强版）。"""
import argparse
import re
import shutil
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parents[1]
TEMPLATE_DIR = SKILL_ROOT / "resources" / "paper_template"


def init_project(out_dir: Path, title: str, toc: bool, colorprint: bool, mode: str, force: bool):
    if out_dir.exists() and any(out_dir.iterdir()) and not force:
        raise SystemExit(f"目标目录非空：{out_dir}（如需覆盖请追加 --force）")
    out_dir.mkdir(parents=True, exist_ok=True)

    for item in TEMPLATE_DIR.iterdir():
        if item.name == "reference_academic.docx":
            continue
        dst = out_dir / item.name
        if item.is_dir():
            shutil.copytree(item, dst, dirs_exist_ok=True)
        else:
            shutil.copy2(item, dst)

    (out_dir / "figures").mkdir(exist_ok=True)
    (out_dir / "code").mkdir(exist_ok=True)

    main_tex = out_dir / "论文.tex"
    text = main_tex.read_text(encoding="utf-8")

    # 1. 类选项（黑白纯黑链接 vs 彩色链接）
    cls_opt = "withoutpreface,colorprint" if colorprint else "withoutpreface,bwprint"
    text = re.sub(r"\\documentclass\[[^\]]*\]\{format\}", rf"\\documentclass[{cls_opt}]{{format}}", text, count=1)

    # 2. 论文题目
    text = re.sub(r"\\title\{[^{}]*\}", lambda _: f"\\title{{{title}}}", text, count=1)

    # 3. 目录开关
    toc_cmd = r"\ShowTOCtrue" if toc else r"\ShowTOCfalse"
    text = re.sub(r"\\ShowTOC(?:true|false)", lambda _: toc_cmd, text, count=1)

    # 4. 实验报告模式：默认隐藏参考文献入口
    if mode == "lab":
        text = text.replace(r"\input{9.参考文献.tex}", r"% 实验报告默认不输出参考文献（如需启用请取消注释）" + "\n% \\input{9.参考文献.tex}")

    main_tex.write_text(text, encoding="utf-8")
    print(f"[OK] 已初始化论文项目：{out_dir}")
    print(f"     题目：{title}")
    print(f"     目录：{'开启 (\\ShowTOCtrue)' if toc else '关闭 (\\ShowTOCfalse)'} | 模式：{mode} | 链接：{'彩色' if colorprint else '纯黑 bwprint'}")
    print(f"     下一步：编辑分章 .tex 文件，用 scripts/pub_plot_kit.py 生成矢量图到 figures/，再运行 scripts/build_and_audit.py 编译检查。")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("out_dir", type=Path, help="输出项目目录路径")
    p.add_argument("--title", default="论文题目", help="论文标题")
    p.add_argument("--toc", dest="toc", action="store_true", default=True, help="开启目录（默认开启）")
    p.add_argument("--no-toc", dest="toc", action="store_false", help="关闭目录，摘要页起连续阿拉伯数字编页")
    p.add_argument("--colorprint", action="store_true", help="使用彩色超链接（默认纯黑 bwprint）")
    p.add_argument("--mode", choices=["paper", "course", "lab"], default="paper", help="文档类型：paper(论文)/course(课设)/lab(实验报告)")
    p.add_argument("--force", action="store_true", help="允许写入非空目录")
    args = p.parse_args()
    init_project(args.out_dir.resolve(), args.title, args.toc, args.colorprint, args.mode, args.force)


if __name__ == "__main__":
    main()
