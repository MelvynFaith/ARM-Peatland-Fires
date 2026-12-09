"""Three analyses planned before the paper is final (docs/STATUS.md). Rules and success criteria were fixed first.

1. Validation split. Bins and rules from 2012-2019, the card selected on 2020-2022, tested ONCE on 2023-2026.
   Second design: everything (bins, rules, card) learned on 2012-2022, tested on 2023-2026.
   Note: 2023-2026 was already inside the pooled 2020-2026 evaluation, so it is not a fully hidden test set.
2. Sensitivity. Ten alternative settings (bin edges, minimum support, lift cutoff). A card rule is robust when a
   near-identical rule (Jaccard >= 0.8 on the mining rows) is in the card in at least 80% of the settings.
3. ML baseline. Logistic regression and gradient boosting on the same Boolean items (plus gradient boosting on the
   raw numeric features as an upper bound), trained on 2012-2019, hyperparameters chosen on 2020-2022, flagging the
   same share of rows as the card.

Output: results/validation_split*.csv, results/sensitivity*.csv, results/ml_baseline.csv, results/validation_extra.md
Run:    python validate_extra.py
"""
import json
import numpy as np, pandas as pd
from mlxtend.frequent_patterns import fpgrowth
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, roc_auc_score
from config import DATA, RESULTS, SEED, MINE_YEARS
from items import ITEMS, TARGET, make_items, seasonal_history
from mine import as_dict, class_rules, MIN_LIFT, MIN_IMPROVEMENT, SETTINGS, QUIET_CONSTANT, MAX_LEN
from evaluate_rules import block_bootstrap, rule_mask, flag_scores, tree_rules, measures

CARD_SIZE, MAX_JACCARD, SAME_RULE_JACCARD, ROBUST_SHARE = 10, 0.7, 0.8, 0.8
TRAIN_VAL = list(range(2012, 2023))      # 2012-2022
VAL, TEST = [2020, 2021, 2022], [2023, 2024, 2025, 2026]
HOLDOUT = list(range(2020, 2027))
FEAT = ["rain_7d", "rain_30d", "rain_90d", "dry_days", "hot_7d", "hot_30d", "hot_nbr_7d", "hot_nbr_30d",
        "fire_day_share_3y", "peat", "oni"]
SINGLE = {"fire": "TERBAKAR_7HARI", "quiet": "TETANGGA_TERBAKAR_7HARI"}


# ------------------------------------------------------------------------------------------------ building blocks
def load_base():
    df = pd.read_parquet(DATA / "samples.parquet")
    df = df.dropna(subset=FEAT + ["y"]).drop_duplicates(["week", "j", "i"]).reset_index(drop=True)
    df["seasonal_hist"] = seasonal_history(df)
    return df


def edges(df, years, q90=0.25, qfire=0.75, **over):
    """Same recipe as items.bin_edges, but with the learning years and the quantiles as arguments."""
    tr = df[df.year.isin(years)]
    cells = tr.drop_duplicates(["j", "i"])
    e = {"rain30_very_low_mm": 50.0, "rain30_low_mm": 120.0, "rain7_very_low_mm": 5.0,
         "rain90_low_mm": float(tr.rain_90d.quantile(q90)), "dry_days_week": 7, "dry_days_long": 14,
         "hot7_high": max(float(tr.loc[tr.hot_7d > 0, "hot_7d"].median()), 2.0),
         "fire_share_high": max(float(tr.fire_day_share_3y.quantile(qfire)),
                                float(tr.loc[tr.fire_day_share_3y > 0, "fire_day_share_3y"].min())),
         "peat_high": float(cells.peat.median()), "oni_el_nino": 0.5, "oni_la_nina": -0.5,
         "dry_season_months": [6, 7, 8, 9, 10], "wet_season_months": [11, 12, 1, 2, 3]}
    e.update(over)
    return e


def population(df, it, which):
    """Rows of the rule set: all rows (fire) or cells with no hotspot for 30 days (quiet)."""
    m = it.SENYAP_30HARI.to_numpy() if which == "quiet" else np.ones(len(it), bool)
    return {"it": it[m].reset_index(drop=True), "y": df.y.to_numpy()[m].astype(bool), "year": df.year.to_numpy()[m],
            "week": df.week[m].reset_index(drop=True), "rows": np.flatnonzero(m)}


def mine(pop, mine_years, which, min_sup, min_lift=MIN_LIFT):
    """Class rules X -> fire next week on the rows of pop whose year is in mine_years."""
    sel = np.isin(pop["year"], mine_years)
    cols = [c for c in ITEMS if not (which == "quiet" and c in QUIET_CONSTANT)]
    X = pop["it"].loc[sel, cols].reset_index(drop=True)
    freq = as_dict(fpgrowth(X, min_support=min_sup, use_colnames=True, max_len=MAX_LEN))
    rules, _ = class_rules(freq)
    return rules[(rules.lift >= min_lift) & (rules.improvement >= MIN_IMPROVEMENT)].reset_index(drop=True)


def masks_of(pop, rules):
    return [rule_mask(pop["it"], a) for a in rules.antecedent]


def jaccard(a, b):
    return (a & b).sum() / max((a | b).sum(), 1)


def pick(rules, masks, score, idx, eligible=None, size=CARD_SIZE):
    """Greedy card: best score first, skip a rule that contains a chosen antecedent or overlaps a chosen rule by
    more than MAX_JACCARD on the rows idx (same recipe as evaluate_rules.pick_card)."""
    score = np.nan_to_num(np.asarray(score, float), nan=-1.0)
    order = np.lexsort((-rules.support.to_numpy(), -score))
    chosen = []
    for k in order:
        if eligible is not None and not eligible[k]:
            continue
        a, mk = set(rules.antecedent[k].split(" & ")), masks[k][idx]
        if any(set(rules.antecedent[c].split(" & ")) <= a or jaccard(mk, masks[c][idx]) > MAX_JACCARD for c in chosen):
            continue
        chosen.append(k)
        if len(chosen) == size:
            break
    return chosen


def card_flag(masks, chosen, n):
    f = np.zeros(n, bool)
    for k in chosen:
        f |= masks[k]
    return f


def lift_of(m, y):
    return measures(m, y)["lift"]


def boot(masks, y, week, idx):
    """95% block-bootstrap lower and upper lift of every rule on the rows idx."""
    wk = pd.factorize(week[idx])[0]
    _, _, lo, hi = block_bootstrap([m[idx] for m in masks], y[idx], wk)
    return lo, hi


def tree_flag(pop, train_mask, cols):
    """Depth-4 tree on the Boolean items; flag leaves whose training lift is at least MIN_LIFT."""
    clf, _, leaf, _ = tree_rules(pop["it"].assign(y=pop["y"].astype(int)), train_mask, cols)
    y = pop["y"]
    base = y[train_mask].mean()
    good = [n for n in np.unique(leaf[train_mask]) if y[train_mask & (leaf == n)].mean() / base >= MIN_LIFT]
    return np.isin(leaf, good)


def score_row(flag, y, idx):
    return {k: float(v) for k, v in flag_scores(flag[idx], y[idx]).items()}


# ---------------------------------------------------------------------------------------- 1. validation split
def validation_split(df, it_base, e_base):
    e22 = edges(df, TRAIN_VAL)
    it22 = make_items(df, e22)[ITEMS]
    summary, test_rows, rule_rows = [], [], []
    for which, min_sup in SETTINGS.items():
        pb, p22 = population(df, it_base, which), population(df, it22, which)
        y, yr, wk = pb["y"], pb["year"], pb["week"]
        i_tr, i_val, i_te, i_trval = (np.isin(yr, MINE_YEARS), np.isin(yr, VAL), np.isin(yr, TEST), np.isin(yr, TRAIN_VAL))
        cols = [c for c in ITEMS if c != TARGET and not (which == "quiet" and c in QUIET_CONSTANT)]

        # design 0 (as in the paper) and design A: rules from 2012-2019, card chosen on 2020-2022
        rules = mine(pb, MINE_YEARS, which, min_sup)
        masks = masks_of(pb, rules)
        l_tr = np.array([lift_of(m[i_tr], y[i_tr]) for m in masks])
        l_val = np.array([lift_of(m[i_val], y[i_val]) for m in masks])
        l_te = np.array([lift_of(m[i_te], y[i_te]) for m in masks])
        val_lo, _ = boot(masks, y, wk, i_val)
        te_lo, te_hi = boot(masks, y, wk, i_te)
        pass_val = (l_val >= MIN_LIFT) & (val_lo > 1)
        stable_te = (l_te >= MIN_LIFT) & (te_lo > 1)
        card0 = pick(rules, masks, l_tr, i_tr)
        cardA = pick(rules, masks, l_val, i_trval, eligible=pass_val)
        summary.append({"rule_set": which, "design": "A: rules 2012-2019, validated on 2020-2022",
                        "rules_mined": len(rules), "rules_selected": int(pass_val.sum()),
                        "selected_stable_on_2023_2026": int((pass_val & stable_te).sum()),
                        "share_stable": float((pass_val & stable_te).sum() / max(pass_val.sum(), 1)),
                        "median_lift_train": float(np.median(l_tr[pass_val])) if pass_val.any() else np.nan,
                        "median_lift_test": float(np.median(l_te[pass_val])) if pass_val.any() else np.nan})
        summary.append({"rule_set": which, "design": "0: rules 2012-2019, no validation step (all rules)",
                        "rules_mined": len(rules), "rules_selected": len(rules),
                        "selected_stable_on_2023_2026": int(stable_te.sum()), "share_stable": float(stable_te.mean()),
                        "median_lift_train": float(np.median(l_tr)), "median_lift_test": float(np.median(l_te))})
        for name, ch in (("0: card chosen on 2012-2019", card0), ("A: card chosen on 2020-2022", cardA)):
            for k in ch:
                rule_rows.append({"rule_set": which, "design": name, "antecedent": rules.antecedent[k],
                                  "lift_2012-2019": l_tr[k], "lift_2020-2022": l_val[k], "lift_2023-2026": l_te[k],
                                  "lift_2023-2026_ci_low": te_lo[k], "lift_2023-2026_ci_high": te_hi[k]})

        # design B: bins, rules and card all learned on 2012-2022
        rules2 = mine(p22, TRAIN_VAL, which, min_sup)
        masks2 = masks_of(p22, rules2)
        l2_tr = np.array([lift_of(m[i_trval], y[i_trval]) for m in masks2])
        l2_te = np.array([lift_of(m[i_te], y[i_te]) for m in masks2])
        lo2, hi2 = boot(masks2, y, wk, i_te)
        stable2 = (l2_te >= MIN_LIFT) & (lo2 > 1)
        cardB = pick(rules2, masks2, l2_tr, i_trval)
        summary.append({"rule_set": which, "design": "B: bins and rules from 2012-2022",
                        "rules_mined": len(rules2), "rules_selected": len(rules2),
                        "selected_stable_on_2023_2026": int(stable2.sum()), "share_stable": float(stable2.mean()),
                        "median_lift_train": float(np.median(l2_tr)), "median_lift_test": float(np.median(l2_te))})
        for k in cardB:
            rule_rows.append({"rule_set": which, "design": "B: card from 2012-2022 bins and rules",
                              "antecedent": rules2.antecedent[k], "lift_2012-2019": np.nan, "lift_2020-2022": np.nan,
                              "lift_2023-2026": l2_te[k], "lift_2023-2026_ci_low": lo2[k], "lift_2023-2026_ci_high": hi2[k]})

        # cards and baselines on 2023-2026 (read once)
        n = len(y)
        flags = {"Card 0 (chosen on 2012-2019)": card_flag(masks, card0, n),
                 "Card A (chosen on 2020-2022)": card_flag(masks, cardA, n),
                 "Card B (2012-2022 bins and rules)": card_flag(masks2, cardB, n),
                 f"Single item {SINGLE[which]}": pb["it"][SINGLE[which]].to_numpy(),
                 "Decision tree (2012-2022)": tree_flag(p22, i_trval, cols)}
        for name, f in flags.items():
            test_rows.append({"rule_set": which, "method": name, **score_row(f, y, i_te)})
            if name.startswith("Card"):
                test_rows.append({"rule_set": which, "method": "Random, same share as " + name.split(" (")[0],
                                  "flagged_share": f[i_te].mean(), "precision": y[i_te].mean(),
                                  "recall": f[i_te].mean(), "lift": 1.0})
        print(f"[validation] {which}: A selected {pass_val.sum()} rules, stable {int((pass_val & stable_te).sum())}; "
              f"B mined {len(rules2)}, stable {int(stable2.sum())}", flush=True)
    pd.DataFrame(summary).to_csv(RESULTS / "validation_split_rules.csv", index=False)
    pd.DataFrame(test_rows).to_csv(RESULTS / "validation_split_test.csv", index=False)
    pd.DataFrame(rule_rows).to_csv(RESULTS / "validation_split_card_rules.csv", index=False)
    return pd.DataFrame(summary), pd.DataFrame(test_rows)


# ------------------------------------------------------------------------------------------- 2. sensitivity
SENS = [("rain30 edges 40/100 mm", dict(rain30_very_low_mm=40.0, rain30_low_mm=100.0), 1, MIN_LIFT),
        ("rain30 edges 60/140 mm", dict(rain30_very_low_mm=60.0, rain30_low_mm=140.0), 1, MIN_LIFT),
        ("rain7 below 3 mm", dict(rain7_very_low_mm=3.0), 1, MIN_LIFT),
        ("rain90 driest 20%", dict(q90=0.20), 1, MIN_LIFT),
        ("many hotspots = 3 or more", dict(hot7_high=3.0), 1, MIN_LIFT),
        ("fire history top 33%", dict(qfire=0.67), 1, MIN_LIFT),
        ("dry spells 5 and 10 days", dict(dry_days_week=5, dry_days_long=10), 1, MIN_LIFT),
        ("minimum support x2", {}, 2.0, MIN_LIFT),
        ("minimum support x0.5", {}, 0.5, MIN_LIFT),
        ("lift cutoff 2.0", {}, 1, 2.0)]


def sensitivity(df, it_base):
    settings_rows, rule_rows = [], []
    base_info = {}
    for which, min_sup in SETTINGS.items():
        pb = population(df, it_base, which)
        y, yr = pb["y"], pb["year"]
        i_tr, i_ho = np.isin(yr, MINE_YEARS), np.isin(yr, HOLDOUT)
        rules = mine(pb, MINE_YEARS, which, min_sup)
        masks = masks_of(pb, rules)
        card = pick(rules, masks, np.array([lift_of(m[i_tr], y[i_tr]) for m in masks]), i_tr)
        ref = pd.read_csv(RESULTS / f"rule_card_{which}.csv")
        assert set(rules.antecedent[card]) == set(ref.antecedent), "baseline card differs from results/rule_card"
        base_info[which] = (rules, masks, card, i_tr, i_ho)
        f = card_flag(masks, card, len(y))
        settings_rows.append({"rule_set": which, "setting": "baseline", "rules_kept": len(rules),
                              **score_row(f, y, i_ho), "card_rules_same_as_baseline": CARD_SIZE})
    presence = {w: {k: [] for k in base_info[w][2]} for w in SETTINGS}
    recovered = {w: {k: [] for k in base_info[w][2]} for w in SETTINGS}
    for name, over, sup_mult, min_lift in SENS:
        over = dict(over)
        q = {k: over.pop(k) for k in ("q90", "qfire") if k in over}
        it_s = make_items(df, edges(df, MINE_YEARS, **q, **over))[ITEMS]
        for which, min_sup in SETTINGS.items():
            rules0, masks0, card0, i_tr, i_ho = base_info[which]
            ps = population(df, it_s, which)
            y = ps["y"]
            rules = mine(ps, MINE_YEARS, which, min_sup * sup_mult, min_lift)
            masks = masks_of(ps, rules)
            card = pick(rules, masks, np.array([lift_of(m[i_tr], y[i_tr]) for m in masks]), i_tr)
            f = card_flag(masks, card, len(y))
            same = 0
            for k in card0:
                in_card = any(jaccard(masks0[k][i_tr], masks[c][i_tr]) >= SAME_RULE_JACCARD for c in card)
                in_set = any(jaccard(masks0[k][i_tr], m[i_tr]) >= SAME_RULE_JACCARD for m in masks)
                presence[which][k].append(in_card); recovered[which][k].append(in_set)
                same += in_card
            settings_rows.append({"rule_set": which, "setting": name, "rules_kept": len(rules),
                                  **score_row(f, y, i_ho), "card_rules_same_as_baseline": same})
            print(f"[sensitivity] {name:28s} {which:5s} kept {len(rules):4d}  precision "
                  f"{settings_rows[-1]['precision']:.3f} recall {settings_rows[-1]['recall']:.3f} "
                  f"card rules kept {same}/10", flush=True)
    for which in SETTINGS:
        rules0 = base_info[which][0]
        for k in base_info[which][2]:
            pc, rc = np.mean(presence[which][k]), np.mean(recovered[which][k])
            rule_rows.append({"rule_set": which, "antecedent": rules0.antecedent[k],
                              "settings_in_card": int(sum(presence[which][k])), "settings_total": len(SENS),
                              "share_in_card": pc, "share_in_rule_set": rc, "robust": bool(pc >= ROBUST_SHARE)})
    s, r = pd.DataFrame(settings_rows), pd.DataFrame(rule_rows)
    s.to_csv(RESULTS / "sensitivity_settings.csv", index=False)
    r.to_csv(RESULTS / "sensitivity_card_rules.csv", index=False)
    return s, r


# -------------------------------------------------------------------------------------------- 3. ML baseline
def fit_best(kind, Xtr, ytr, Xva, yva):
    grids = {"logreg": [dict(C=c) for c in (0.01, 0.1, 1.0, 10.0)],
             "gbm": [dict(max_depth=d, learning_rate=lr) for d in (3, 5) for lr in (0.05, 0.1)]}[kind]
    best = (-1, None)
    for g in grids:
        m = (LogisticRegression(max_iter=2000, **g) if kind == "logreg"
             else HistGradientBoostingClassifier(max_iter=200, random_state=SEED, **g)).fit(Xtr, ytr)
        ap = average_precision_score(yva, m.predict_proba(Xva)[:, 1])
        if ap > best[0]:
            best = (ap, m, g)
    return best[1], best[2]


def top_share(score, share):
    k = int(round(share * len(score)))
    f = np.zeros(len(score), bool)
    f[np.argsort(-score, kind="stable")[:k]] = True
    return f


def ml_baseline(df, it_base):
    rows = []
    num = df[FEAT].copy()
    num["month"] = df.week.dt.month
    num["sumatra"] = (df.island == "Sumatra").astype(int)
    for which, min_sup in SETTINGS.items():
        pb = population(df, it_base, which)
        y, yr = pb["y"], pb["year"]
        cols = [c for c in ITEMS if c != TARGET and not (which == "quiet" and c in QUIET_CONSTANT)]
        Xi = pb["it"][cols].to_numpy(dtype=np.uint8)
        Xn = num.to_numpy()[pb["rows"]]
        i_tr, i_val = np.isin(yr, MINE_YEARS), np.isin(yr, VAL)
        rules = mine(pb, MINE_YEARS, which, min_sup)
        masks = masks_of(pb, rules)
        card = pick(rules, masks, np.array([lift_of(m[i_tr], y[i_tr]) for m in masks]), i_tr)
        flags = {"ARM rule card": card_flag(masks, card, len(y)), "Single item": pb["it"][SINGLE[which]].to_numpy()}
        models = {}
        for label, kind, X in (("Logistic regression (items)", "logreg", Xi), ("Gradient boosting (items)", "gbm", Xi),
                               ("Gradient boosting (numeric features)", "gbm", Xn)):
            m, g = fit_best(kind, X[i_tr], y[i_tr], X[i_val], y[i_val])
            models[label] = m.predict_proba(X)[:, 1]
            print(f"[ml] {which} {label}: {g}", flush=True)
        for period, years in (("2020-2026", HOLDOUT), ("2023-2026", TEST)):
            idx = np.isin(yr, years)
            for ref_name in ("ARM rule card", "Single item"):
                share = flags[ref_name][idx].mean()
                for method, f in flags.items():
                    rows.append({"rule_set": which, "period": period, "matched_share_of": ref_name,
                                 "method": method, "auc": np.nan, "avg_precision": np.nan, **score_row(f, y, idx)})
                for label, sc in models.items():
                    f = top_share(sc[idx], share)
                    full = np.zeros(len(y), bool); full[np.flatnonzero(idx)[f]] = True
                    rows.append({"rule_set": which, "period": period, "matched_share_of": ref_name, "method": label,
                                 "auc": roc_auc_score(y[idx], sc[idx]), "avg_precision": average_precision_score(y[idx], sc[idx]),
                                 **score_row(full, y, idx)})
    out = pd.DataFrame(rows).drop_duplicates(["rule_set", "period", "matched_share_of", "method"], keep="first")
    out.to_csv(RESULTS / "ml_baseline.csv", index=False)
    return out


# ------------------------------------------------------------------------------------------------------- main
def md(df, fmt=3):
    d = df.copy()
    for c in d.columns:
        if d[c].dtype.kind == "f":
            d[c] = d[c].map(lambda v: "" if pd.isna(v) else f"{v:.{fmt}f}")
    return ("| " + " | ".join(map(str, d.columns)) + " |\n|" + "---|" * len(d.columns) + "\n"
            + "".join("| " + " | ".join(map(str, r)) + " |\n" for r in d.itertuples(index=False)))


def main():
    df = load_base()
    e_base = edges(df, MINE_YEARS)
    it_base = make_items(df, e_base)[ITEMS]
    tx = pd.read_parquet(DATA / "transactions.parquet")
    assert len(tx) == len(df) and all((tx[c].to_numpy() == it_base[c].to_numpy()).all() for c in ITEMS), \
        "rebuilt items differ from data/transactions.parquet"
    print("items identical to data/transactions.parquet", flush=True)
    v_sum, v_test = validation_split(df, it_base, e_base)
    s_set, s_rules = sensitivity(df, it_base)
    ml = ml_baseline(df, it_base)
    text = ["# Extra analyses (generated by validate_extra.py)\n", "\n## 1. Validation split: rules\n", md(v_sum),
            "\n## 1. Validation split: cards on 2023-2026\n", md(v_test),
            "\n## 2. Sensitivity: settings (card scores on 2020-2026)\n", md(s_set),
            "\n## 2. Sensitivity: baseline card rules\n", md(s_rules),
            "\n## 3. ML baseline\n", md(ml)]
    (RESULTS / "validation_extra.md").write_text("".join(text), encoding="utf-8")
    print("".join(text))


if __name__ == "__main__":
    main()
