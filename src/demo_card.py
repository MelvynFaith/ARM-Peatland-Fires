"""Demo: apply the two rule cards to the newest week (the last day of data, which has no label yet).

Uses the same bin edges (results/bin_edges.json) and the same make_items() as the evaluation, so a cell is
flagged only when every item of a card rule is true. The fire card applies to all cells; the quiet card applies
only to cells with no hotspot in the last 30 days (SENYAP_30HARI), like in the evaluation.

Input:  data/forecast_features.parquet, data/samples.parquet (for the seasonal history), data/cells.parquet,
        results/rule_card_fire.csv, results/rule_card_quiet.csv, results/bin_edges.json
Output: results/demo_latest_week.csv (one row per flagged cell and rule set) and a summary per province.
This is a demonstration, not an evaluation: the week has no label, and the end of the data is near-real-time.
Run:    python demo_card.py
"""
import json
import pandas as pd
from config import DATA, RESULTS
from items import make_items


def seasonal_flag(fc, samples):
    """PERNAH_TERBAKAR_BULAN_INI for the new rows: the cell burned in the same calendar month of an earlier year."""
    s = samples.assign(month=samples.week.dt.month, burned=samples.hot_7d > 0)
    s = s[s.year < fc.week.dt.year.iloc[0]]
    ever = s.groupby(["j", "i", "month"]).burned.max().rename("seasonal_hist").reset_index()
    m = fc.assign(month=fc.week.dt.month).merge(ever, on=["j", "i", "month"], how="left")
    return m.seasonal_hist.fillna(False).astype(bool).to_numpy()


def main():
    fc = pd.read_parquet(DATA / "forecast_features.parquet")
    fc = fc[fc.week == fc.week.max()].reset_index(drop=True)
    samples = pd.read_parquet(DATA / "samples.parquet")
    fc["seasonal_hist"] = seasonal_flag(fc, samples)
    items = make_items(fc, json.loads((RESULTS / "bin_edges.json").read_text()))
    cells = pd.read_parquet(DATA / "cells.parquet")[["j", "i", "lon", "lat"]]
    week = fc.week.iloc[0]

    rows = []
    for which, subset in (("fire", items.index == items.index), ("quiet", items.SENYAP_30HARI.to_numpy())):
        card = pd.read_csv(RESULTS / f"rule_card_{which}.csv")
        hit = pd.DataFrame({r.rule_id: items[r.antecedent.split(" & ")].all(axis=1) & subset for r in card.itertuples()})
        flagged = hit.any(axis=1)
        out = fc.loc[flagged, ["j", "i", "province", "island", "hot_7d", "rain_7d", "rain_30d"]].copy()
        out.insert(0, "rule_set", which)
        out["n_rules"] = hit[flagged].sum(axis=1)
        out["rules"] = hit[flagged].apply(lambda r: " ".join(r.index[r]), axis=1)
        rows.append(out)
        print(f"{which}: {int(flagged.sum())} of {int(subset.sum())} cells flagged")
    res = pd.concat(rows).merge(cells, on=["j", "i"], how="left")
    res.insert(0, "week", week.date())
    res.sort_values(["rule_set", "n_rules"], ascending=[True, False]).to_csv(RESULTS / "demo_latest_week.csv", index=False)
    print("week", week.date())
    print(res.pivot_table(index="province", columns="rule_set", values="j", aggfunc="count", fill_value=0).to_string())


if __name__ == "__main__":
    main()
