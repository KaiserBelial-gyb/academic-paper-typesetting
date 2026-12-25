#!/usr/bin/env python3
"""论文封面字体诊断、封面与正文无损合并、以及插入独立页面（如成员分工页）并自动顺延页码工具。"""
import argparse
from pathlib import Path

try:
    import pymupdf as fitz
except ImportError:
    import fitz


def cmd_inspect(args):
    """解析原 PDF 指定页（默认第 1 页）的全部真实嵌入字体、字号与坐标，避免重排封面时改错字体。"""
    doc = fitz.open(args.pdf)
    p = doc[args.page - 1]
    print(f"=== {args.pdf.name} 第 {args.page} 页（尺寸 {p.rect.width:.1f} x {p.rect.height:.1f} pt）===")
    print("嵌入字体列表：", [(f[3], f[4]) for f in p.get_fonts()])
    for b in p.get_text("dict")["blocks"]:
        for l in b.get("lines", []):
            for s in l["spans"]:
                t = s["text"].strip()
                if t:
                    print(f"  {s['font']:28s} | {s['size']:5.1f}pt | orig={[round(v,1) for v in s['origin']]} | {t!r}")
    if args.extract_images:
        out_dir = Path(args.extract_images)
        out_dir.mkdir(parents=True, exist_ok=True)
        for idx, img in enumerate(p.get_images(full=True), 1):
            xref = img[0]
            base = doc.extract_image(xref)
            out_img = out_dir / f"cover_img_{idx}.{base['ext']}"
            out_img.write_bytes(base["image"])
            print(f"[IMG] 已无损提取图片 -> {out_img} ({base['width']}x{base['height']})")
    doc.close()


def cmd_merge(args):
    """将封面 PDF 与正文 PDF 无损合并为完整版 PDF。"""
    cov = fitz.open(args.cover)
    body = fitz.open(args.body)
    out = fitz.open()
    out.insert_pdf(cov)
    out.insert_pdf(body)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    out.save(args.output, deflate=True, garbage=3)
    total = len(out)
    out.close()
    cov.close()
    body.close()
    print(f"[OK] 合并完成：{args.output}（共 {total} 页，{args.output.stat().st_size / 1024:.1f} KB）")


def cmd_insert(args):
    """在论文 PDF 指定页后插入独立页面（如成员分工页），并自动擦除重绘后续页脚页码。"""
    body = fitz.open(args.body)
    ins = fitz.open(args.insert_pdf)
    ins_count = len(ins)
    after_idx = args.after_page  # 1-indexed: after_page=27 表示插在第 27 页之后，成为第 28 页

    # 自动测量原后续页面底部的页码坐标与字号
    sample_idx = min(after_idx, len(body) - 1)
    y_origin, font_size = 809.4, 12.0
    for b in body[sample_idx].get_text("dict")["blocks"]:
        for l in b.get("lines", []):
            for s in l["spans"]:
                if s["bbox"][1] > body[sample_idx].rect.height - 70 and s["text"].strip().isdigit():
                    y_origin = s["origin"][1]
                    font_size = s["size"]
                    break

    times_ttf = Path(r"C:\Windows\Fonts\times.ttf")
    font_file = str(times_ttf) if times_ttf.is_file() else None
    font_obj = fitz.Font(fontfile=font_file) if font_file else fitz.Font("tiro")

    if not args.no_renumber:
        for idx in range(after_idx, len(body)):
            page = body[idx]
            new_num = str(idx + 1 + ins_count)
            # 擦除底部居中区域旧页码
            cx = page.rect.width / 2.0
            redact_rect = fitz.Rect(cx - 24, y_origin - font_size - 2, cx + 24, y_origin + 6)
            page.add_redact_annot(redact_rect, fill=(1, 1, 1))
            page.apply_redactions()
            tw = font_obj.text_length(new_num, fontsize=font_size)
            x = (page.rect.width - tw) / 2.0
            if font_file:
                page.insert_text((x, y_origin), new_num, fontname="timesnewroman", fontfile=font_file, fontsize=font_size, color=(0, 0, 0))
            else:
                page.insert_text((x, y_origin), new_num, fontname="tiro", fontsize=font_size, color=(0, 0, 0))

    out = fitz.open()
    if after_idx > 0:
        out.insert_pdf(body, from_page=0, to_page=after_idx - 1)
    out.insert_pdf(ins)
    if after_idx < len(body):
        out.insert_pdf(body, from_page=after_idx, to_page=len(body) - 1)

    args.output.parent.mkdir(parents=True, exist_ok=True)
    out.save(args.output, deflate=True, garbage=3)
    print(f"[OK] 已在第 {after_idx} 页后插入 {ins_count} 页并输出：{args.output}（共 {len(out)} 页）")
    out.close()
    body.close()
    ins.close()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="cmd", required=True)

    p1 = sub.add_parser("inspect", help="检测原 PDF 封面的真实字体、字号和坐标")
    p1.add_argument("pdf", type=Path)
    p1.add_argument("--page", type=int, default=1)
    p1.add_argument("--extract-images", default="", help="可选：提取封面内嵌校徽/图片到该目录")
    p1.set_defaults(func=cmd_inspect)

    p2 = sub.add_parser("merge", help="合并封面 PDF 与正文 PDF")
    p2.add_argument("cover", type=Path)
    p2.add_argument("body", type=Path)
    p2.add_argument("-o", "--output", type=Path, required=True)
    p2.set_defaults(func=cmd_merge)

    p3 = sub.add_parser("insert", help="在指定页后插入独立页面并自动重排后续页码")
    p3.add_argument("body", type=Path, help="原论文 PDF")
    p3.add_argument("insert_pdf", type=Path, help="待插入的单页或多页 PDF")
    p3.add_argument("--after-page", type=int, required=True, help="插在第几页之后（1 起始）")
    p3.add_argument("--no-renumber", action="store_true", help="跳过自动重排后续页码")
    p3.add_argument("-o", "--output", type=Path, required=True)
    p3.set_defaults(func=cmd_insert)

    args = p.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
