"""Separate out-of-sample test on the 2026 El Nino season (docs/STATUS.md, next step 1).

Fixed before running:
- Rules, cards, trees and models are the ones already built from 2012-2019 (card 0, tuning on 2020-2022 for card A and
  the ML models). Nothing is refit on 2026.
- 2026 is split by data quality: 'final' weeks (Jan-Jul, standard-processing archive) and 'nrt' weeks (20 Aug-15 Oct,
  near-real-time hotspots with an approximate flare filter). The El Nino dry season is only in the NRT part, so
  that part is read together with its caveat.
- Comparators: 2020-2025 as a whole, the dry season Aug-Oct of 2020-2025, and Aug-Oct 2023 (the last El Nino dry
  season with archive data).
- Same flagged share for the ML models as the card, per period (as in validate_extra.py).

Output: results/test_2026.csv, results/test_2026_card_rules.csv, results/test_2026_fire_rate.csv, results/test_2026.md
Run:    python test_2026.py
"""
import numpy as np, pandas as pd
from sklearn.metrics import roc_auc_score
from config import DATA, RESULTS, MINE_YEARS
from items import ITEMS, TARGET, make_items
from mine import SETTINGS, QUIET_CONSTANT, MIN_LIFT
import validate_extra as V

PERIODS = ["2020-2025", "2020-2025 Aug-Oct", "2023 Aug-Oct", "2026 all", "2026 final (Jan-Jul)", "2026 NRT (Aug-Oct)"]


def period_masks(pop, quality):
    yr, mo = pop["year"], pop["week"].dt.month.to_numpy()
    dry = np.isin(mo, [8, 9, 10])
    q = quality[pop["rows"]]
    return {"2020-2025": np.isin(yr, range(2020, 2026)), "2020-2025 Aug-Oct": np.isin(yr, range(2020, 2026)) & dry,
            "2023 Aug-Oct": (yr == 2023) & dry, "2026 all": yr == 2026,
            "2026 final (Jan-Jul)": (yr == 2026) & (q == "final"), "2026 NRT (Aug-Oct)": (yr == 2026) & (q == "nrt")}


def fire_rate_table(df):
    """Fire rate by year for Aug-Oct, to put the 2026 NRT rate in context."""
    d = df[df.week.dt.month.isin([8, 9, 10])]
    t = d.groupby("year").agg(weeks=("week", "nunique"), fire_rate=("y", "mean"),
                              hot_7d_share=("hot_7d", lambda s: float((s > 0).mean())),
                              quality=("quality", lambda s: "nrt" if (s == "nrt").all() else "final")).reset_index()
    return t


def main():
    df = V.load_base()
    it_base = make_items(df, V.edges(df, MINE_YEARS))[ITEMS]
    quality = df.quality.to_numpy()
    fr = fire_rate_table(df)
    fr.to_csv(RESULTS / "test_2026_fire_rate.csv", index=False)
    print(fr.to_string(index=False), flush=True)

    num = df[V.FEAT].copy()
    num["month"] = df.week.dt.month
    num["sumatra"] = (df.island == "Sumatra").astype(int)
    rows, rule_rows, stab_rows = [], [], []
    for which, min_sup in SETTINGS.items():
        pb = V.population(df, it_base, which)
        y, yr, wk = pb["y"], pb["year"], pb["week"]
        pm = period_masks(pb, quality)
        i_tr, i_val, i_trval = np.isin(yr, MINE_YEARS), np.isin(yr, V.VAL), np.isin(yr, V.TRAIN_VAL)
        cols = [c for c in ITEMS if c != TARGET and not (which == "quiet" and c in QUIET_CONSTANT)]
        rules = V.mine(pb, MINE_YEARS, which, min_sup)
        masks = V.masks_of(pb, rules)
        l_tr = np.array([V.lift_of(m[i_tr], y[i_tr]) for m in masks])
        l_val = np.array([V.lift_of(m[i_val], y[i_val]) for m in masks])
        val_lo, _ = V.boot(masks, y, wk, i_val)
        card0 = V.pick(rules, masks, l_tr, i_tr)
        cardA = V.pick(rules, masks, l_val, i_trval, eligible=(l_val >= MIN_LIFT) & (val_lo > 1))
        n = len(y)
        flags = {"Card 0 (chosen on 2012-2019)": V.card_flag(masks, card0, n),
                 "Card A (chosen on 2020-2022)": V.card_flag(masks, cardA, n),
                 f"Single item {V.SINGLE[which]}": pb["it"][V.SINGLE[which]].to_numpy(),
                 "Decision tree (2012-2022)": V.tree_flag(V.population(df, make_items(df, V.edges(df, V.TRAIN_VAL))[ITEMS],
                                                                       which), i_trval, cols)}
        Xi = pb["it"][cols].to_numpy(dtype=np.uint8)
        Xn = num.to_numpy()[pb["rows"]]
        scores = {}
        for label, kind, X in (("Logistic regression (items)", "logreg", Xi), ("Gradient boosting (items)", "gbm", Xi),
                               ("Gradient boosting (numeric features)", "gbm", Xn)):
            m, _ = V.fit_best(kind, X[i_tr], y[i_tr], X[i_val], y[i_val])
            scores[label] = m.predict_proba(X)[:, 1]
        card_ref = "Card 0 (chosen on 2012-2019)"
        for period in PERIODS:
            idx = pm[period]
            if idx.sum() == 0:
                continue
            base = {"rule_set": which, "period": period, "rows": int(idx.sum()), "weeks": int(wk[idx].nunique()),
                    "base_rate": float(y[idx].mean())}
            for name, f in flags.items():
                rows.append({**base, "method": name, "auc": np.nan, **V.score_row(f, y, idx)})
            share = flags[card_ref][idx].mean()
            for label, sc in scores.items():
                f = V.top_share(sc[idx], share)
                full = np.zeros(n, bool)
                full[np.flatnonzero(idx)[f]] = True
                auc = roc_auc_score(y[idx], sc[idx]) if 0 < y[idx].sum() < idx.sum() else np.nan
                rows.append({**base, "method": label + " at card-0 share", "auc": auc, **V.score_row(full, y, idx)})
            rows.append({**base, "method": "Random, same share as card 0", "auc": np.nan, "flagged_share": share,
                         "precision": float(y[idx].mean()), "recall": float(share), "lift": 1.0})

        # rule-level check: every mined rule, and every card-0 rule, on the 2026 parts
        for period in ("2026 final (Jan-Jul)", "2026 NRT (Aug-Oct)", "2026 all"):
            idx = pm[period]
            lift = np.array([V.lift_of(m[idx], y[idx]) for m in masks])
            lo, hi = V.boot(masks, y, wk, idx)
            support_rows = np.array([m[idx].sum() for m in masks])
            ok = (lift >= MIN_LIFT) & (lo > 1)
            seen = support_rows >= 30
            stab_rows.append({"rule_set": which, "period": period, "rules": len(rules),
                              "rules_with_30_rows": int(seen.sum()),
                              "lift_at_least_1.5_all": int((lift >= MIN_LIFT).sum()),
                              "lift_at_least_1.5_among_seen": int(((lift >= MIN_LIFT) & seen).sum()),
                              "stable_lower_ci_above_1_among_seen": int((ok & seen).sum()),
                              "median_lift_among_seen": float(np.nanmedian(lift[seen])) if seen.any() else np.nan})
            if period == "2026 NRT (Aug-Oct)":
                for k in card0:
                    rule_rows.append({"rule_set": which, "period": period, "antecedent": rules.antecedent[k],
                                      "rows_flagged": int(support_rows[k]), "lift_2012-2019": l_tr[k],
                                      "lift_2026_nrt": lift[k], "ci_low": lo[k], "ci_high": hi[k]})
        print(f"[2026] {which} done", flush=True)

    out = pd.DataFrame(rows)
    out.to_csv(RESULTS / "test_2026.csv", index=False)
    pd.DataFrame(rule_rows).to_csv(RESULTS / "test_2026_card_rules.csv", index=False)
    stab = pd.DataFrame(stab_rows)
    stab.to_csv(RESULTS / "test_2026_rule_stability.csv", index=False)
    show = out[out.method.str.startswith(("Card", "Single", "Decision", "Gradient boosting (numeric", "Logistic", "Random"))]
    text = ["# 2026 El Nino test (generated by test_2026.py)\n", "\n## Aug-Oct fire rate by year\n", V.md(fr),
            "\n## Methods by period\n", V.md(show), "\n## Rule stability on 2026 parts\n", V.md(stab),
            "\n## Card-0 rules on 2026 NRT\n", V.md(pd.DataFrame(rule_rows))]
    (RESULTS / "test_2026.md").write_text("".join(text), encoding="utf-8")
    print("".join(text))


if __name__ == "__main__":
    main()
