"""LaTeX table bodies for the paper, written to paper/tables/ so the numbers cannot drift from results/.

tab_items.tex     the 24 condition items: definition, support, fire rate when the item is true  (Table in Methods)
tab_regions.tex   cells, rows and fire rate per province                                       (Appendix B)
tab_years.tex     weeks, rows and fire rate per year                                           (Appendix B)
tab_features.tex  range of the 20 numeric features                                             (Appendix B)
tab_sens.tex      cards under the ten alternative settings                                     (Results)
Needs results/item_support.csv, dataset_regions.csv, dataset_years.csv, dataset_features.csv (run items.py and
dataset_stats.py first).   Run: python make_tables_tex.py
"""
import pandas as pd
from config import RESULTS, ROOT

OUT = ROOT / "paper" / "tables"

DEF = {  # item code -> (group label, English definition)
    "HUJAN30_SANGAT_RENDAH": ("Rain", "30-day rain below 50~mm"),
    "HUJAN30_RENDAH": ("", "30-day rain 50--120~mm"),
    "HUJAN30_NORMAL": ("", "30-day rain at least 120~mm"),
    "HUJAN7_SANGAT_RENDAH": ("", "7-day rain below 5~mm"),
    "HUJAN90_RENDAH": ("", "90-day rain in the driest 25\\% (at most 515~mm)"),
    "KERING_7_13HARI": ("Dry spell", "7--13 consecutive days below 1~mm"),
    "KERING_PANJANG": ("", "14 or more consecutive days below 1~mm"),
    "TERBAKAR_7HARI": ("Fire in the cell", "hotspot in the cell in the last 7 days"),
    "TERBAKAR_8_30HARI": ("", "last hotspot 8--30 days ago"),
    "SENYAP_30HARI": ("", "no hotspot for 30 days (``quiet'')"),
    "HOTSPOT_7HARI_TINGGI": ("", "many hotspots: at least 3 in the last 7 days"),
    "RIWAYAT_API_TINGGI": ("", "fire-prone: top 25\\% share of fire days in 3 years"),
    "PERNAH_TERBAKAR_BULAN_INI": ("", "burned in the same calendar month of an earlier year"),
    "TETANGGA_TERBAKAR_7HARI": ("Fire nearby", "hotspot in a neighbouring cell in the last 7 days"),
    "TETANGGA_TERBAKAR_30HARI": ("", "neighbour hotspot 8--30 days ago, none in the last 7"),
    "GAMBUT_TINGGI": ("Peat", "peat probability above the cell median (0.37)"),
    "MUSIM_KEMARAU": ("Season", "dry season, June--October"),
    "MUSIM_HUJAN": ("", "wet season, November--March"),
    "MUSIM_PERALIHAN": ("", "transition, April--May"),
    "EL_NINO": ("ENSO", "El Ni\\~no (ONI at least 0.5)"),
    "LA_NINA": ("", "La Ni\\~na (ONI at most $-0.5$)"),
    "ENSO_NETRAL": ("", "neutral ENSO"),
    "PULAU_SUMATRA": ("Island", "cell in Sumatra"),
    "PULAU_KALIMANTAN": ("", "cell in Kalimantan"),
}
GROUP_ORDER = ["Rain", "Dry spell", "Fire in the cell", "Fire nearby", "Peat", "Season", "ENSO", "Island"]


def items_table():
    s = pd.read_csv(RESULTS / "item_support.csv").set_index("item")
    lines = []
    for code, (grp, text) in DEF.items():
        if grp and lines:
            lines.append(r"\addlinespace[2pt]")
        lines.append(f"{grp} & {text} & {s.loc[code, 'support_all'] * 100:.1f} & {s.loc[code, 'fire_rate_when_true'] * 100:.1f} \\\\")
    (OUT / "tab_items.tex").write_text("\n".join(lines) + "\n", encoding="utf-8")


def regions_table():
    r = pd.read_csv(RESULTS / "dataset_regions.csv")
    lines = []
    for isl, g in r.groupby("island", sort=True):
        for k, (_, x) in enumerate(g.iterrows()):
            lines.append(f"{isl if k == 0 else ''} & {x.province} & {int(x.cells)} & {int(x.rows):,} & {x.fire_rate_pct:.1f} \\\\".replace(",", "{,}"))
        lines.append(r"\addlinespace[2pt]")
    lines.append(f"\\midrule\nTotal &  & {int(r.cells.sum())} & {int(r.rows.sum()):,} & 21.0 \\\\".replace(",", "{,}"))
    (OUT / "tab_regions.tex").write_text("\n".join(lines) + "\n", encoding="utf-8")


def years_table():
    y = pd.read_csv(RESULTS / "dataset_years.csv")
    half = (len(y) + 1) // 2
    a, b = y.iloc[:half].reset_index(drop=True), y.iloc[half:].reset_index(drop=True)
    lines = []
    for k in range(half):
        l = f"{int(a.year[k])} & {int(a.weeks[k])} & {int(a.rows[k]):,} & {a.fire_rate_pct[k]:.1f}".replace(",", "{,}")
        if k < len(b):
            l += f" & {int(b.year[k])} & {int(b.weeks[k])} & {int(b.rows[k]):,} & {b.fire_rate_pct[k]:.1f}".replace(",", "{,}")
        else:
            l += " & & & &"
        lines.append(l + " \\\\")
    (OUT / "tab_years.tex").write_text("\n".join(lines) + "\n", encoding="utf-8")


NAMES = {"peat": "Peat probability of the cell", "month_sin": "Month, sine", "month_cos": "Month, cosine",
         "oni": "ONI (season centred 2 months before $t$)", "rain_7d": "Rain, last 7 days (mm)", "rain_14d": "Rain, last 14 days (mm)",
         "rain_30d": "Rain, last 30 days (mm)", "rain_60d": "Rain, last 60 days (mm)", "rain_90d": "Rain, last 90 days (mm)",
         "dry_days": "Current run of days below 1~mm (days, cap 120)", "hot_7d": "Hotspots in the cell, last 7 days",
         "hot_14d": "Hotspots in the cell, last 14 days", "hot_30d": "Hotspots in the cell, last 30 days",
         "hot_90d": "Hotspots in the cell, last 90 days", "hot_365d": "Hotspots in the cell, last 365 days",
         "hot_nbr_7d": "Hotspots in the 8 neighbours, last 7 days", "hot_nbr_14d": "Hotspots in the 8 neighbours, last 14 days",
         "hot_nbr_30d": "Hotspots in the 8 neighbours, last 30 days", "days_since_fire": "Days since the last hotspot (cap 1,000)",
         "fire_day_share_3y": "Share of days with a hotspot, last 3 years"}


def features_table():
    f = pd.read_csv(RESULTS / "dataset_features.csv", index_col=0)
    fmt = lambda v: (f"{(0.0 if abs(v) < 0.005 else v):,.0f}" if abs(v) >= 100 else f"{(0.0 if abs(v) < 0.005 else v):.2f}" if abs(v) < 10 else f"{v:.1f}").replace(",", "{,}")
    lines = [f"{NAMES[k]} & {fmt(r['min'])} & {fmt(r['50%'])} & {fmt(r['mean'])} & {fmt(r['max'])} & {r['share_zero'] * 100:.0f} \\\\" for k, r in f.iterrows()]
    (OUT / "tab_features.tex").write_text("\n".join(lines) + "\n", encoding="utf-8")


SENS_NAMES = {"baseline": "Baseline (paper settings)", "rain30 edges 40/100 mm": "30-day rain edges 40/100~mm",
              "rain30 edges 60/140 mm": "30-day rain edges 60/140~mm", "rain7 below 3 mm": "7-day rain below 3~mm",
              "rain90 driest 20%": r"90-day rain driest 20\%", "many hotspots = 3 or more": "``Many hotspots'' = 3 or more",
              "fire history top 33%": r"Fire history top 33\%", "dry spells 5 and 10 days": "Dry spells of 5 and 10 days",
              "minimum support x2": "Minimum support doubled", "minimum support x0.5": "Minimum support halved",
              "lift cutoff 2.0": "Lift cutoff 2.0"}


def sens_table():
    d = pd.read_csv(RESULTS / "sensitivity_settings.csv")
    f, q = d[d.rule_set == "fire"].set_index("setting"), d[d.rule_set == "quiet"].set_index("setting")
    lines = []
    for k, name in SENS_NAMES.items():
        a, b = f.loc[k], q.loc[k]
        lines.append(f"{name} & {int(a.rules_kept)} & {a.precision * 100:.1f} & {a.recall * 100:.1f} & {int(a.card_rules_same_as_baseline)} "
                     f"& {int(b.rules_kept)} & {b.precision * 100:.1f} & {b.recall * 100:.1f} & {int(b.card_rules_same_as_baseline)} \\\\")
        if k == "baseline":
            lines.append(r"\midrule")
    (OUT / "tab_sens.tex").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    items_table(); regions_table(); years_table(); features_table(); sens_table()
    # The bottom rule lives in each file: a row ending the \input file followed by \bottomrule in the paper breaks LaTeX.
    for p in OUT.glob("tab_*.tex"):
        t = p.read_text(encoding="utf-8").rstrip("\n")
        if not t.endswith("\\bottomrule"):
            p.write_text(t + "\n\\bottomrule\n", encoding="utf-8")
    print("written", *sorted(p.name for p in OUT.glob("*.tex")))


if __name__ == "__main__":
    main()
