"""95% intervals for the headline estimates (docs/STATUS.md, improvement 1).

Block bootstrap over weeks (1,000 resamples, seed 42), as for the rule lifts: whole weeks are resampled, so neighbouring
cells and consecutive weeks are not treated as independent. For every method the flagged rows, true positives, positives
and rows are summed per week, and the same resamples are used for every method, which gives paired differences.
Nothing is refitted: cards, tree and models are the ones of validate_extra.py (trained 2012-2019, tuned 2020-2022).

Periods: 2020-2026 (paper card, baselines, ML at the card's flagged share), 2023-2026 (card A, chosen on 2020-2022),
2026 near-real-time weeks.
Output: results/ci_headline.csv, results/ci_headline_diff.csv
Run:    python ci_headline.py
"""
import numpy as np, pandas as pd
from config import RESULTS, MINE_YEARS, SEED
from items import ITEMS, TARGET, make_items
from mine import SETTINGS, QUIET_CONSTANT, MIN_LIFT
import validate_extra as V

B = 1000


def weekly(f, y, wk_codes, n_wk):
    return np.array([np.bincount(wk_codes, weights=w, minlength=n_wk)
                     for w in (np.ones(len(y)), f.astype(float), (f & y).astype(float), y.astype(float))])


def boot_counts(n_wk, rng):
    return rng.multinomial(n_wk, np.ones(n_wk) / n_wk, size=B)


def stats(tot):
    n, fl, tp, pos = tot
    with np.errstate(divide="ignore", invalid="ignore"):
        prec = np.where(fl > 0, tp / fl, np.nan)
        rec = tp / pos
        lift = prec / (pos / n)
    return prec, rec, lift, fl / n


def ci(a):
    return float(np.nanpercentile(a, 2.5)), float(np.nanpercentile(a, 97.5))


def main():
    df = V.load_base()
    it_base = V.make_items(df, V.edges(df, MINE_YEARS))[ITEMS]
    quality = df.quality.to_numpy()
    num = df[V.FEAT].copy()
    num["month"] = df.week.dt.month
    num["sumatra"] = (df.island == "Sumatra").astype(int)
    rows, diffs = [], []
    for which, min_sup in SETTINGS.items():
        pb = V.population(df, it_base, which)
        y, yr, wk = pb["y"], pb["year"], pb["week"]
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
        f_card0, f_cardA = V.card_flag(masks, card0, n), V.card_flag(masks, cardA, n)
        f_single = pb["it"][V.SINGLE[which]].to_numpy()
        f_tree = V.tree_flag(pb, i_tr, cols)       # depth-4 tree on 2012-2019, as in the main comparison
        Xi = pb["it"][cols].to_numpy(dtype=np.uint8)
        Xn = num.to_numpy()[pb["rows"]]
        scores = {}
        for label, kind, X in (("Logistic regression (items)", "logreg", Xi), ("Gradient boosting (items)", "gbm", Xi),
                               ("Gradient boosting (numeric)", "gbm", Xn)):
            m, _ = V.fit_best(kind, X[i_tr], y[i_tr], X[i_val], y[i_val])
            scores[label] = m.predict_proba(X)[:, 1]
        qual = quality[pb["rows"]]
        periods = {"2020-2026": (np.isin(yr, V.HOLDOUT), "Card 0"), "2023-2026": (np.isin(yr, V.TEST), "Card A"),
                   "2026 NRT (Aug-Oct)": ((yr == 2026) & (qual == "nrt"), "Card 0")}
        for period, (idx, cname) in periods.items():
            wcode, uniq = pd.factorize(wk[idx])
            n_wk = len(uniq)
            rng = np.random.default_rng(SEED)
            cnt = boot_counts(n_wk, rng)
            yy = y[idx]
            f_ref = (f_cardA if cname == "Card A" else f_card0)
            share = f_ref[idx].mean()
            methods = {cname: f_ref[idx], "Single item": f_single[idx], "Decision tree (2012-2019)": f_tree[idx]}
            for label, sc in scores.items():
                methods[label + " at card share"] = V.top_share(sc[idx], share)
            point, draws = {}, {}
            for name, f in methods.items():
                w = weekly(f, yy, wcode, n_wk)
                p_pt, r_pt, l_pt, s_pt = stats(w.sum(axis=1))
                p_b, r_b, l_b, s_b = stats((cnt @ w.T).T)
                point[name], draws[name] = (p_pt, r_pt, l_pt, s_pt), (p_b, r_b, l_b, s_b)
                rows.append({"rule_set": which, "period": period, "method": name, "weeks": n_wk, "rows": int(idx.sum()),
                             "flagged_share": float(s_pt), "precision": float(p_pt), "precision_lo": ci(p_b)[0],
                             "precision_hi": ci(p_b)[1], "recall": float(r_pt), "recall_lo": ci(r_b)[0],
                             "recall_hi": ci(r_b)[1], "lift": float(l_pt), "lift_lo": ci(l_b)[0], "lift_hi": ci(l_b)[1]})
            for name in methods:
                if name == cname:
                    continue
                for k, label in ((0, "precision"), (1, "recall")):
                    d = draws[cname][k] - draws[name][k]
                    lo, hi = ci(d)
                    diffs.append({"rule_set": which, "period": period, "card": cname, "versus": name, "measure": label,
                                  "difference": float(point[cname][k] - point[name][k]), "lo": lo, "hi": hi,
                                  "interval_excludes_zero": bool(lo > 0 or hi < 0)})
        print(f"[ci] {which} done", flush=True)
    pd.DataFrame(rows).to_csv(RESULTS / "ci_headline.csv", index=False)
    pd.DataFrame(diffs).to_csv(RESULTS / "ci_headline_diff.csv", index=False)


if __name__ == "__main__":
    main()
