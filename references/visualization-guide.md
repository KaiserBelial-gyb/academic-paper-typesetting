# Publication-Grade Academic Visualization Guide

## Mandatory Visual Rules
1. **Pure Vector Output**: Save every plot via `save_vector_fig(fig, "figures/figX_name.pdf", preview_png=True)` with `pdf.fonttype = 42` so PDF text remains crisp selectable vectors at any zoom.
2. **Bilingual Typography**:
   - English letters, axis numbers, units, and math symbols: `Times New Roman` + `stix` mathtext.
   - Chinese titles, axis labels, annotations, and legends: `SimSun` (宋体).
   - Font size sweet spot: base `10.0–10.5 pt` (ticks/legend `9.2–9.8 pt`, subplot title `11.0–11.5 pt`) at figure width `6.2–9.5 inches` so scaled text inside an A4 column (`~15 cm`) stays crisp and balanced.
3. **Pure Black Axes (`#000000`)**: Spines, ticks, tick labels, axis labels, and legend text must be `#000000` (never washed-out gray axes). Only subtle background grid lines use light gray (`#D5D8DC`, dashed, `alpha=0.65`).
4. **Natural, Borderless Legends**: Always use `frameon=False`. Place inside natural empty whitespace of the data region, or cleanly centered above a multi-panel figure (`bbox_to_anchor=(0.5, 1.03)`). Never allow legends to cover curves, bars, or peak markers.
5. **Zero Generic Flowcharts**: Avoid decorative "box → arrow → box" flowcharts unless explicitly required. Every figure must carry quantitative or structural analytical information.

## Non-Repetitive Chart Selection Matrix
Never fill a paper with 6 identical line or bar charts. Vary visual encodings based on the insight:

| Analytical Purpose | Recommended Chart Archetype | Avoid |
|---|---|---|
| Spatial/network layout, routing, ring/graph topology | Custom geometric map / node-edge topology with scaled edge weights & depot/node markers | Plain text table of coordinates |
| Directional / cyclic / angular metrics | Polar rose / radar / radial distance plot | Ordinary vertical bar chart |
| Multi-vehicle / multi-machine scheduling | Horizontal Gantt chart with utilization bars & annotated trip loads | Long schedule text dump |
| Cost breakdown + item-level structure | Paired Waterfall chart + Annotated Heatmap | Two separate bar charts |
| Two-parameter interaction / optimization landscape | 3D Response Surface (`plot_surface`) with projected contour map (`contourf`) | Single 2D slice only |
| Parameter sensitivity analysis | Diverging Tornado chart (sorted by impact magnitude, ±% symmetric bars) | Unsorted clustered bars |
| Before/after or baseline vs. perturbation robustness | Dumbbell (Cleveland dot) plot with delta callouts | Overlapping bars |
| Multi-objective trade-off (cost vs. risk / load / time) | Pareto frontier scatter with bubble size / color encoding + efficiency annotations | Uncorrelated dual-axis clutter |
| Model fit + residuals / uncertainty | Two-panel Fit + 95% Confidence Band alongside Residual Time Series / 1:1 Scatter | Raw line plot without residual check |

## Recommended Academic Palette (`pub_plot_kit.PALETTE`)
- Primary navy `#1B4F72`, secondary crimson `#A93226`, emerald teal `#117A65`, warm amber `#B9770E`, muted indigo `#5B2C6F`, slate `#566573`.
- Use at most 3–4 main colors per figure; highlight the winning/optimal solution with higher saturation or thicker stroke while keeping baselines muted.

## Pre-Insertion Inspection Checklist
Inspect every `.png` preview visually (using an image viewer or your file-reading tool) before inserting into LaTeX/Word:
- [ ] No Chinese "tofu" boxes (`□□`) or broken minus signs.
- [ ] Legend has no box border and overlaps zero data points/lines.
- [ ] Subfigure labels `(a)`, `(b)` and axis units are complete and match body text.
- [ ] All axes/ticks/labels are crisp `#000000` black.
