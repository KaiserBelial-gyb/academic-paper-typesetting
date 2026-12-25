#!/usr/bin/env python3
"""出版级中文学术矢量图绘制工具库（Matplotlib）。

核心规范：
1. 英文、数字、公式标签统一使用 Times New Roman；中文统一使用宋体（SimSun）。
2. 坐标轴线、刻度线、刻度标签与轴标题全部采用纯黑 #000000，打印与屏幕阅读均清晰锐利。
3. 图例默认无底框（frameon=False），位置自然不遮挡数据曲线。
4. 导出 100% 矢量 PDF（pdf.fonttype=42），同时可选输出 200 DPI PNG 以便快速肉眼巡检。
"""
from pathlib import Path
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties, fontManager

# 推荐学术配色（色盲友好、Nature / Okabe-Ito 风格，克制耐看）
PALETTE = {
    "navy": "#1B4F72",
    "teal": "#117A65",
    "amber": "#B9770E",
    "crimson": "#A93226",
    "slate": "#566573",
    "indigo": "#5B2C6F",
    "sky": "#2E86C1",
    "coral": "#D35400",
    "sage": "#1E8449",
    "gray_grid": "#D5D8DC",
}
PALETTE_LIST = [
    "#1B4F72", "#A93226", "#117A65", "#B9770E",
    "#5B2C6F", "#2E86C1", "#D35400", "#566573",
]

SKILL_ROOT = Path(__file__).resolve().parents[1]
BUNDLED_FONTS = SKILL_ROOT / "resources" / "paper_template" / "fonts"


def _register_bundled_fonts():
    """确保即便在精简环境中也能加载宋体（SimSun）。"""
    simsun = BUNDLED_FONTS / "simsun.ttc"
    if simsun.is_file():
        try:
            fontManager.addfont(str(simsun))
        except Exception:
            pass


def zh_font(size: float = 10.5, weight: str = "normal") -> FontProperties:
    """返回指定字号的宋体 FontProperties，适合局部精细标注。"""
    simsun = BUNDLED_FONTS / "simsun.ttc"
    if simsun.is_file():
        return FontProperties(fname=str(simsun), size=size, weight=weight)
    return FontProperties(family=["SimSun", "Songti SC", "Noto Serif CJK SC"], size=size, weight=weight)


def en_font(size: float = 10.5, weight: str = "normal") -> FontProperties:
    """返回指定字号的 Times New Roman FontProperties。"""
    return FontProperties(family=["Times New Roman", "Liberation Serif", "DejaVu Serif"], size=size, weight=weight)


def _pick_available_fonts(candidates: list[str]) -> list[str]:
    """仅保留本机已注册的字体，彻底避免 Matplotlib findfont 刷屏警告。"""
    installed = {f.name for f in fontManager.ttflist}
    chosen = [name for name in candidates if name in installed]
    return chosen or ["DejaVu Serif"]


def setup_academic_style(base_size: float = 10.5):
    """一键配置出版级学术绘图全局 rcParams（Times New Roman + 宋体双语零警告混排）。"""
    _register_bundled_fonts()
    serif_stack = _pick_available_fonts([
        "Times New Roman", "Liberation Serif", "SimSun", "Songti SC", "Noto Serif CJK SC", "DejaVu Serif"
    ])
    zh_only = _pick_available_fonts(["SimSun", "Songti SC", "Noto Serif CJK SC", "Microsoft YaHei"])
    en_only = _pick_available_fonts(["Times New Roman", "Liberation Serif", "DejaVu Serif"])
    zh_rm = zh_only[0] if zh_only else serif_stack[0]
    en_it = f"{en_only[0]}:italic"
    en_bf = f"{en_only[0]}:bold"

    mpl.rcParams.update({
        # 双语混排字体栈：西文/数字优先 Times New Roman，中文逐字回退宋体 SimSun
        "font.family": serif_stack,
        "font.serif": serif_stack,
        "font.sans-serif": serif_stack,
        # 数学公式采用与 Times New Roman 完美匹配的 STIX；提示：含中文标签优先用 Unicode 符号（如 α, β, φ）避免 mathtext 回退缺字
        "mathtext.fontset": "stix",
        "axes.unicode_minus": False,

        # 字号层次（正常排版下清晰易读，不臃肿也不发虚）
        "font.size": base_size,
        "axes.titlesize": base_size + 1.0,
        "axes.labelsize": base_size,
        "xtick.labelsize": base_size - 0.8,
        "ytick.labelsize": base_size - 0.8,
        "legend.fontsize": base_size - 0.8,

        # 坐标轴与文字全部纯黑 #000000
        "text.color": "#000000",
        "axes.edgecolor": "#000000",
        "axes.labelcolor": "#000000",
        "axes.titlecolor": "#000000",
        "xtick.color": "#000000",
        "ytick.color": "#000000",
        "axes.linewidth": 0.9,

        # 简洁脊线与柔和网格
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.grid": True,
        "grid.color": "#D5D8DC",
        "grid.linestyle": "--",
        "grid.linewidth": 0.6,
        "grid.alpha": 0.65,
        "axes.axisbelow": True,

        # 刻度朝内、清晰锐利
        "xtick.direction": "in",
        "ytick.direction": "in",
        "xtick.major.width": 0.85,
        "ytick.major.width": 0.85,
        "xtick.major.size": 4.0,
        "ytick.major.size": 4.0,

        # 图例默认无底框、自然排布
        "legend.frameon": False,
        "legend.borderaxespad": 0.5,
        "legend.handlelength": 1.8,

        # 矢量 PDF 真字体嵌入（避免 Type 3 位图字形）
        "pdf.fonttype": 42,
        "ps.fonttype": 42,
        "svg.fonttype": "none",
        "figure.facecolor": "#FFFFFF",
        "axes.facecolor": "#FFFFFF",
        "savefig.facecolor": "#FFFFFF",
        "savefig.dpi": 300,
    })


def style_axes(ax, grid_axis: str = "y", box: bool = False):
    """对单个子图执行统一纯黑轴线与轻量网格整理。"""
    ax.spines["top"].set_visible(box)
    ax.spines["right"].set_visible(box)
    for side in ("left", "bottom", "top", "right"):
        ax.spines[side].set_color("#000000")
        ax.spines[side].set_linewidth(0.9)
    ax.tick_params(colors="#000000", which="both")
    if grid_axis:
        ax.grid(True, axis=grid_axis, linestyle="--", linewidth=0.6, color="#D5D8DC", alpha=0.7)
    else:
        ax.grid(False)
    return ax


def clean_legend(ax, loc: str = "best", ncol: int = 1, bbox_to_anchor=None, **kwargs):
    """无底框、纯黑文字的自然图例。"""
    kw = dict(frameon=False, loc=loc, ncol=ncol, handlelength=1.8, columnspacing=1.2)
    if bbox_to_anchor is not None:
        kw["bbox_to_anchor"] = bbox_to_anchor
    kw.update(kwargs)
    leg = ax.legend(**kw)
    if leg is not None:
        for txt in leg.get_texts():
            txt.set_color("#000000")
    return leg


def save_vector_fig(fig, pdf_path, preview_png: bool = True, pad_inches: float = 0.06):
    """保存纯矢量 PDF（供论文插入），并可选同步输出预览 PNG 供肉眼检查。"""
    pdf_path = Path(pdf_path)
    pdf_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(pdf_path, format="pdf", bbox_inches="tight", pad_inches=pad_inches)
    if preview_png:
        png_path = pdf_path.with_suffix(".png")
        fig.savefig(png_path, format="png", dpi=200, bbox_inches="tight", pad_inches=pad_inches)
    plt.close(fig)
    print(f"[FIG] Saved vector PDF -> {pdf_path}")
    return pdf_path


if __name__ == "__main__":
    # 自检示例：生成一张双子图测试图（折线置信带 + 龙卷风敏感性图）
    import numpy as np

    setup_academic_style()
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9.2, 3.6))
    x = np.linspace(0, 10, 80)
    y1 = 100 * np.exp(-0.22 * x) + 12
    y2 = 100 * np.exp(-0.34 * x) + 12
    ax1.plot(x, y1, color=PALETTE["navy"], lw=2.0, label="基准方案 (Baseline)")
    ax1.fill_between(x, y1 * 0.92, y1 * 1.08, color=PALETTE["navy"], alpha=0.14)
    ax1.plot(x, y2, color=PALETTE["crimson"], lw=2.0, ls="--", label="优化方案 (Optimized)")
    ax1.set_xlabel("迭代阶段 / 天数 (t)")
    ax1.set_ylabel("系统综合成本 (元)")
    ax1.set_title("(a) 方案成本衰减对比", pad=8)
    style_axes(ax1, grid_axis="both")
    clean_legend(ax1, loc="upper right")

    labels = ["参数 β₀", "衰减率 k", "隔离率 α", "滞后因子 φ"]
    low = np.array([-18.4, -12.0, -16.1, -9.8])
    high = np.array([24.5, 19.6, 21.3, 14.2])
    y_pos = np.arange(len(labels))
    ax2.barh(y_pos, high, height=0.52, color=PALETTE["amber"], alpha=0.88, label="参数 +20%")
    ax2.barh(y_pos, low, height=0.52, color=PALETTE["teal"], alpha=0.88, label="参数 -20%")
    ax2.axvline(0, color="#000000", lw=0.9)
    ax2.set_yticks(y_pos)
    ax2.set_yticklabels(labels)
    ax2.set_xlabel("目标值相对变化率 (%)")
    ax2.set_title("(b) 核心参数龙卷风敏感性", pad=8)
    style_axes(ax2, grid_axis="x")
    clean_legend(ax2, loc="lower right")

    fig.tight_layout(w_pad=2.2)
    out = Path("pub_plot_kit_selftest.pdf")
    save_vector_fig(fig, out, preview_png=True)
