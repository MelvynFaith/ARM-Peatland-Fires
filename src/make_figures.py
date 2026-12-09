"""Figures for the paper (paper/figures/*.png, 300 dpi, print-safe, English labels).

Colours: blue and orange for two series (colour-blind safe pair), grey for context. Every figure reads its numbers
from data/ or results/, so rerunning this script after a new pipeline run refreshes them.
Run: python make_figures.py
"""
import json
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from config import DATA, RESULTS, ROOT, EL_NINO_YEARS, BBOX
from make_pipeline import main as fig_flow  # pipeline figure, horizontal and vertical layouts

OUT = ROOT / "paper" / "figures"
BLUE, ORANGE, GREY, INK, MUTE = "#257de0", "#f47230", "#bdbdbd", "#191919", "#666666"
NL = chr(10)
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "axes.edgecolor": MUTE, "axes.labelcolor": INK,
                     "xtick.color": MUTE, "ytick.color": MUTE, "axes.spines.top": False, "axes.spines.right": False,
                     "savefig.dpi": 300, "savefig.bbox": "tight"})


def fig_area(s):
    """Study area: 413 peat cells coloured by the share of weeks followed by fire."""
    rate = s.groupby(["j", "i"]).y.mean().rename("rate").reset_index()
    cells = pd.read_parquet(DATA / "cells.parquet")[["j", "i", "lon", "lat"]].merge(rate, on=["j", "i"])
    fig, ax = plt.subplots(figsize=(6.4, 4.6))
    for f in json.loads((DATA / "ne_provinces.geojson").read_text(encoding="utf-8"))["features"]:
        g = f["geometry"]
        polys = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
        for p in polys:
            xy = np.array(p[0])
            if xy[:, 0].max() < BBOX[0] or xy[:, 0].min() > BBOX[2] or xy[:, 1].max() < BBOX[1] or xy[:, 1].min() > BBOX[3]:
                continue
            ax.fill(xy[:, 0], xy[:, 1], facecolor="#f2f2f2", edgecolor="#d0d0d0", linewidth=0.3)
    sc = ax.scatter(cells.lon, cells.lat, c=cells.rate * 100, s=26, marker="s", cmap="Blues", vmin=0, vmax=60,
                    edgecolor="white", linewidth=0.3)
    ax.set_xlim(BBOX[0], BBOX[2]); ax.set_ylim(BBOX[1], BBOX[3]); ax.set_aspect("equal")
    ax.set_xlabel("Longitude (°E)"); ax.set_ylabel("Latitude (°N)")
    cb = fig.colorbar(sc, ax=ax, shrink=0.7, pad=0.02)
    cb.set_label("Weeks followed by a hotspot (%)")
    fig.savefig(OUT / "fig1_area.png"); plt.close(fig)


def fig_timeseries(s):
    """Share of cells followed by fire, per week, with mining/holdout periods and El Nino seasons."""
    w = s.groupby("week").y.mean().mul(100)
    fig, ax = plt.subplots(figsize=(7.2, 3.2))
    ax.axvspan(pd.Timestamp("2012-01-01"), pd.Timestamp("2019-12-31"), color="#f2f2f2", zorder=0)
    ax.text(pd.Timestamp("2016-01-01"), 97, "mining years 2012-2019", ha="center", va="top", color=MUTE, fontsize=8)
    ax.text(pd.Timestamp("2023-07-01"), 97, "holdout 2020-2026", ha="center", va="top", color=MUTE, fontsize=8)
    for y in EL_NINO_YEARS:
        ax.axvspan(pd.Timestamp(f"{y}-06-01"), pd.Timestamp(f"{y}-10-31"), color=ORANGE, alpha=0.18, lw=0)
    gap = w.index.to_series().diff().dt.days.gt(7)
    for _, g in w.groupby(gap.cumsum()):   # break the line where weeks were dropped for satellite outages
        ax.plot(g.index, g.values, color=BLUE, lw=1.1, marker="o" if len(g) == 1 else None, ms=2)
    ax.set_ylim(0, 100); ax.set_ylabel("Cells with a hotspot" + NL + "next week (%)")
    ax.set_xlim(pd.Timestamp("2012-01-01"), pd.Timestamp("2026-12-31"))
    ax.text(pd.Timestamp("2015-09-01"), 88, "El Niño", color=ORANGE, ha="center", fontsize=7.5)
    ax.text(pd.Timestamp("2023-08-15"), 70, "El Niño", color=ORANGE, ha="center", fontsize=7.5)
    ax.text(pd.Timestamp("2026-06-20"), 80, "El Niño", color=ORANGE, ha="left", fontsize=7.5)
    fig.savefig(OUT / "fig2_timeseries.png"); plt.close(fig)


def fig_baselines():
    """Precision and recall of the rule card against baselines on 2020-2026."""
    c = pd.read_csv(RESULTS / "card_vs_baselines.csv")
    names = {"ARM rule card (10 rules)": "ARM rule card",
             "Decision tree, leaves with lift >= 1.5": "Decision tree",
             "Baseline: TERBAKAR_7HARI only": "Only HOT_7D",
             "Baseline: TETANGGA_TERBAKAR_7HARI only": "Only NBR_HOT_7D",
             "Random (same share as card)": "Random (same share)"}
    fig, axes = plt.subplots(1, 2, figsize=(7.6, 3.0))
    for ax, which, title in zip(axes, ("fire", "quiet"), ("Rule set fire (all cells)", "Rule set quiet (quiet cells)")):
        d = c[(c.rule_set == which) & c.method.isin(names)].copy()
        d["label"] = d.method.map(names)
        d = d.iloc[::-1]
        y = np.arange(len(d))
        ax.barh(y + 0.19, d.precision * 100, height=0.36, color=BLUE, label="Precision")
        ax.barh(y - 0.19, d.recall * 100, height=0.36, color=ORANGE, label="Recall")
        for yy, p, r in zip(y, d.precision * 100, d.recall * 100):
            ax.text(p + 1, yy + 0.19, f"{p:.0f}", va="center", fontsize=7.5, color=INK)
            ax.text(r + 1, yy - 0.19, f"{r:.0f}", va="center", fontsize=7.5, color=INK)
        ax.set_yticks(y); ax.set_yticklabels(d.label); ax.set_xlim(0, 108)
        ax.set_xlabel("%"); ax.set_title(title, loc="left", fontsize=9, color=INK)
    axes[0].legend(frameon=False, loc="lower right", fontsize=8)
    fig.tight_layout(); fig.savefig(OUT / "fig3_baselines.png"); plt.close(fig)


def fig_lift():
    """Lift of every rule on 2012-2019 against 2020-2026, with the bootstrap interval."""
    fig, axes = plt.subplots(1, 2, figsize=(7.2, 3.2))
    for ax, which, title in zip(axes, ("fire", "quiet"), ("Rule set fire", "Rule set quiet")):
        e = pd.read_csv(RESULTS / f"eval_rules_{which}.csv")
        e = e.dropna(subset=["lift_2020-2026"])
        col = np.where(e.stable, BLUE, ORANGE)
        ax.errorbar(e["lift_2012-2019"], e["lift_2020-2026"],
                    yerr=[e["lift_2020-2026"] - e["lift_2020-2026_ci_low"], e["lift_2020-2026_ci_high"] - e["lift_2020-2026"]],
                    fmt="none", ecolor="#d9d9d9", lw=0.6, zorder=1)
        ax.scatter(e["lift_2012-2019"], e["lift_2020-2026"], c=col, s=9, zorder=2, edgecolor="none")
        hi = max(e["lift_2012-2019"].max(), e["lift_2020-2026"].max()) * 1.05
        ax.plot([1, hi], [1, hi], color=MUTE, lw=0.7, ls="--")
        ax.axhline(1.5, color=GREY, lw=0.6)
        ax.set_xlabel("Lift 2012-2019"); ax.set_title(f"{title} ({len(e)} rules)", loc="left", fontsize=9, color=INK)
    axes[0].set_ylabel("Lift 2020-2026")
    axes[1].scatter([], [], c=BLUE, s=9, label="stable"); axes[1].scatter([], [], c=ORANGE, s=9, label="not stable")
    axes[1].legend(frameon=False, fontsize=8, loc="upper left")
    fig.tight_layout(); fig.savefig(OUT / "fig4_lift_train_holdout.png"); plt.close(fig)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    s = pd.read_parquet(DATA / "samples.parquet")
    fig_area(s); fig_timeseries(s); fig_baselines(); fig_lift(); fig_flow()
    print("written:", *sorted(p.name for p in OUT.glob("*.png")))


if __name__ == "__main__":
    main()
