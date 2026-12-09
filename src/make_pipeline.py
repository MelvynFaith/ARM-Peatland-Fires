"""Pipeline figure for the Methods section, (12 steps, vertical layout).

fig5_pipeline_vertical.png  one column of twelve boxes, read top to bottom (Figure 1 in Methods)
Numbers come from results/ and data/ so they follow a new pipeline run.
Run: python make_pipeline.py   (also called by make_figures.py)
"""
import json
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
from config import DATA, RESULTS, ROOT

OUT = ROOT / "paper" / "figures"
BLUE, ORANGE, PURPLE, GREY, INK, MUTE = "#257de0", "#f47230", "#7b4fb0", "#bdbdbd", "#191919", "#555555"
PHASE = {"Preprocessing": BLUE, "Mining": ORANGE, "Evaluation": PURPLE}


def steps():
    ov = pd.read_csv(RESULTS / "data_overview.csv").set_index("measure").value
    n = int(ov["transactions"])
    return [
        ("Preprocessing", "Acquire data",
         ["NASA FIRMS VIIRS 375 m", "CHIRPS daily rain, 0.25°", "Peat-ML peat map", "NOAA ONI El Niño index", "Jan 2012 to Oct 2026"]),
        ("Preprocessing", "Clean data",
         ["vegetation fires only", "drop low confidence", "NRT: drop static sources", "drop weeks with outages", "(57 outage days, 63 weeks)"]),
        ("Preprocessing", "Select cells",
         ["0.25° grid cells", "Sumatra and Kalimantan", "peat probability >= 0.10", "413 cells, 13 provinces"]),
        ("Preprocessing", "Weekly table",
         ["cell x week, 7-day step", "20 numeric features", "(data up to day t)", "label: hotspot in t+1..t+7", f"{n:,} rows, 0 missing"]),
        ("Preprocessing", "Discretise",
         ["25 Boolean items", "physical thresholds, or", "quantiles, 2012-2019 only", "exclusive bins in a group"]),
        ("Mining", "Time split",
         ["mining 2012-2019", "validation 2020-2022", "test 2023-2026", "fire set: all cells", "quiet set: no hotspot 30 d"]),
        ("Mining", "Itemsets",
         ["Apriori, FP-Growth, ECLAT", "min. support 1% (fire), 0.5% (quiet)", "at most 5 items", "identical output checked"]),
        ("Mining", "Rules, filter",
         ["items -> hotspot next 7 d", "lift at least 1.5", "improvement at least 0.01", "stable on 2020-2026"]),
        ("Evaluation", "Select card",
         ["greedy: 10 rules by lift", "Jaccard overlap at most 0.7", "one card per rule set"]),
        ("Evaluation", "Evaluate",
         ["precision, recall, lift", "vs random, one item, tree,", "logistic regression,", "gradient boosting", "95% bootstrap intervals"]),
        ("Evaluation", "Robustness",
         ["validation split 2023-26", "10 bin/threshold settings", "regions left out", "2026 El Niño season"]),
        ("Evaluation", "Rule cards",
         ["10 fire rules", "10 quiet rules", "readable if-then lines", "run weekly, free data"]),
    ]


def box(ax, x, y, w, h, phase, title, k, last=False):
    col = PHASE[phase]
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.0,rounding_size=0.06",
                                fc="#f2f7fe" if last else "#f7f7f7", ec=col, lw=1.8 if last else 1.2))
    return col


def vertical(S):
    bw, h, gap = 5.6, 0.6, 0.12
    H = len(S) * h + (len(S) - 1) * gap + 0.45
    fig, ax = plt.subplots(figsize=(bw + 0.05, H))
    ax.set_xlim(-0.02, bw + 0.03); ax.set_ylim(0, H); ax.axis("off")
    ys = []
    for k, (phase, title, lines) in enumerate(S):
        y = H - 0.45 - (k + 1) * h - k * gap
        ys.append(y)
        col = box(ax, 0, y, bw, h, phase, title, k, last=k == len(S) - 1)
        ax.text(0.12, y + h / 2, f"{k + 1}", ha="left", va="center", fontsize=11, weight="bold", color=col)
        ax.text(0.5 if k >= 9 else 0.42, y + h / 2, title, ha="left", va="center", fontsize=9.6, weight="bold", color=INK)
        ax.plot([1.82, 1.82], [y + 0.07, y + h - 0.07], color=col, lw=1.0)
        ax.text(1.92, y + h / 2, "\n".join(_wrap(lines, 3, 44)), ha="left", va="center", fontsize=7.8, color=MUTE, linespacing=1.4)
    st = dict(arrowstyle="-|>", color=MUTE, lw=1.2, shrinkA=0, shrinkB=0)
    for k in range(len(S) - 1):
        ax.annotate("", xy=(bw / 2, ys[k + 1] + h), xytext=(bw / 2, ys[k]), arrowprops=st)
    lx = 0.0
    for name, col in PHASE.items():
        ax.add_patch(FancyBboxPatch((lx, H - 0.28), 0.2, 0.16, boxstyle="round,pad=0,rounding_size=0.03", fc="white", ec=col, lw=1.6))
        ax.text(lx + 0.28, H - 0.2, name, ha="left", va="center", fontsize=8.4, color=INK)
        lx += 1.75
    fig.savefig(OUT / "fig5_pipeline_vertical.png", dpi=250, bbox_inches="tight", pad_inches=0.04); plt.close(fig)


def _wrap(lines, n, limit=66):
    """Join detail lines with semicolons into n rows of at most `limit` characters (limit grows until it fits)."""
    while True:
        rows, cur = [], ""
        for t in lines:
            if cur and len(cur) + 2 + len(t) > limit:
                rows.append(cur); cur = t
            else:
                cur = t if not cur else cur + (" " if cur.endswith(",") else "; ") + t
        rows.append(cur)
        if len(rows) <= n:
            return rows
        limit += 2


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    S = steps()
    vertical(S)
    print("written fig5_pipeline_vertical.png")


if __name__ == "__main__":
    main()
