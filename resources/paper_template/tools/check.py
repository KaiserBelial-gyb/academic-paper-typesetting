"""只读检查 UTF-8 论文源码与 XeLaTeX 日志。Python 3.8+，仅用标准库。"""
import argparse
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--main", default="论文.tex", help="相对于项目根目录的主文件")
parser.add_argument("--build-dir", default=".", help="相对于项目根目录的 PDF 和日志目录")
parser.add_argument("--final", action="store_true", help="将未替换的占位项视为错误")
args = parser.parse_args()

source = (ROOT / args.main).resolve()
build = ROOT / args.build_dir
errors, fields, visited = [], [], set()
include = re.compile(r"\\(input|include|PaperFront|lstinputlisting)(?:\s*\[[^\]]*\])?\s*\{([^{}]+)\}")
field = re.compile(r"\\FillIn\s*\{|\\title\s*\{\s*论文题目\s*\}|(?<![A-Z])TODO\b|待补充|待填写")


def collect(path):
    if path in visited:
        return
    visited.add(path)
    try:
        name = path.relative_to(ROOT)
    except ValueError:
        errors.append(f"项目外的引用需手工确认 {path.name}")
        return
    if not path.is_file():
        errors.append(f"缺少文件 {name}")
        return
    if path.suffix.lower() != ".tex":
        # 外部代码只检查占位注释，不执行代码，也不解析其中的 TeX 命令。
        if path.suffix.lower() in {".py", ".m", ".r", ".cpp", ".c", ".jl"}:
            for line_no, line in enumerate(path.read_text(encoding="utf-8-sig", errors="replace").splitlines(), 1):
                if re.match(r"\s*(?:#|%|//)\s*TODO\b", line):
                    fields.append(f"{name}:{line_no}")
        return
    in_code = False
    for line_no, raw in enumerate(path.read_text(encoding="utf-8-sig").splitlines(), 1):
        line = re.split(r"(?<!\\)%", raw, maxsplit=1)[0]
        if re.search(r"\\begin\{(?:lstlisting|verbatim|tcode)\}", line):
            in_code = True
        if in_code:
            if re.search(r"\\end\{(?:lstlisting|verbatim|tcode)\}", line):
                in_code = False
            continue
        if field.search(line):
            fields.append(f"{name}:{line_no}")
        for macro, value in include.findall(line):
            if "\\" in value or "#" in value:
                continue
            if macro != "lstinputlisting" and not value.endswith(".tex"):
                value += ".tex"
            collect((ROOT / value).resolve())


collect(source)
for name in ("format.cls", "style/fonts.tex", "style/layout.tex", "style/objects.tex",
             "style/equations.tex", "style/basic-cjk.tex",
             "fonts/simsun.ttc", "fonts/simhei.ttf", "fonts/simkai.ttf", "fonts/simfang.ttf"):
    path = ROOT / name
    if path.is_file():
        visited.add(path)
    else:
        errors.append(f"缺少样式或字体 {name}")

log = build / (source.stem + ".log")
pdf = build / (source.stem + ".pdf")
if not pdf.is_file():
    errors.append(f"未找到 {pdf.name}，请先编译")
elif any(p.is_file() and p.stat().st_mtime > pdf.stat().st_mtime + 2 for p in visited):
    errors.append("源码或样式比 PDF 更新，请重新编译")
if not log.is_file():
    errors.append(f"未找到 {log.name}，请先编译，或指定 --build-dir")
else:
    content = log.read_text(encoding="utf-8", errors="replace")
    if "Output written on" not in content or "Fatal error occurred" in content:
        errors.append("日志中没有成功生成输出的记录")
    alert = re.compile(r"^!|^Missing character:|^Overfull \\[hv]box|^LaTeX Font Warning:|"
                       r"^Package balanceeq Warning:|^Class format Warning:|"
                       r"^LaTeX Warning:.*(?:undefined|multiply defined|Rerun|changed)|"
                       r"^Package (?:rerunfilecheck|hyperref) Warning:.*(?:Rerun|changed)|"
                       r"destination with the same identifier|multiply-defined labels", re.I)
    errors.extend(line.strip() for line in content.splitlines() if alert.search(line))

if args.final and source.name == "示例.tex":
    errors.append("示例使用假设数据。请检查实际论文入口")
if fields:
    print(f"仍含占位内容的源码行共 {len(fields)} 行")
    print("  " + "\n  ".join(fields[:8]))
    if len(fields) > 8:
        print("  其余位置可搜索 FillIn 或 TODO")
    if args.final:
        errors.append("交稿模式检测到未替换的占位内容")
if errors:
    print("\n".join("需处理  " + e for e in dict.fromkeys(errors)))
    sys.exit(1)
print(f"{source.name} 基础检查通过。仍需打开 PDF 核对分页、公式和图表。")
