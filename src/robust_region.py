"""Two further checks, criteria fixed before running (docs/STATUS.md).

A. Support-stable card. The card of the paper loses most of its rules when the minimum support changes. Here the card
   is chosen only from rules that are present in at least 80% (8 of 10) of the sensitivity settings, where "present"
   means the setting's rule set holds a rule with a Jaccard overlap >= 0.8 on the mining rows. Everything else is the
   same (greedy by lift on 2012-2019, Jaccard limit 0.7). Compared with the paper's card on 2020-2026 and 2023-2026.
   Success: precision within 3 points of the paper's card, so that the card can be called stable at no cost.

B. Leave-one-region-out. For each of the 13 provinces (and for each of the 2 islands), bin edges, rules, card and tree
   are learned from the other regions on 2012-2019 only, then applied to the held-out region on 2020-2026 (unseen in
   space and time). Compared with the paper's card (learned on all regions) on the same rows, the single item and the
   tree. Success: pooled precision of the held-out card within 5 points of the paper's card, and the card at least as
   precise as the single item in most regions.

Output: results/robust_card.csv, robust_card_rules.csv, region_holdout.csv, region_holdout_pooled.csv, robust_region.md
Run:    python robust_region.py
"""
import numpy as np, pandas as pd
from config import RESULTS, MINE_YEARS
from items import ITEMS, TARGET, make_items
from mine import SETTINGS, QUIET_CONSTANT
import validate_extra as V

POP_COUNT = np.array([bin(i).count("1") for i in range(256)], dtype=np.uint16)


def packed(m):
    return np.packbits(m)


def jac_packed(a, b, na, nb):
    if min(na, nb) < 0.8 * max(na, nb):
        return 0.0
    inter = int(POP_COUNT[a & b].sum())
    return inter / max(na + nb - inter, 1)


# ------------------------------------------------------------------------------------------------ A. stable card
def stable_card(df, it_base):
    out_rows, rule_rows = [], []
    for which, min_sup in SETTINGS.items():
        pb = V.population(df, it_base, which)
        y, yr = pb["y"], pb["year"]
        i_tr, i_ho, i_te = np.isin(yr, MINE_YEARS), np.isin(yr, V.HOLDOUT), np.isin(yr, V.TEST)
        rules = V.mine(pb, MINE_YEARS, which, min_sup)
        masks = V.masks_of(pb, rules)
        l_tr = np.array([V.lift_of(m[i_tr], y[i_tr]) for m in masks])
        card0 = V.pick(rules, masks, l_tr, i_tr)
        pk0 = [packed(m[i_tr]) for m in masks]
        n0 = np.array([m[i_tr].sum() for m in masks])
        present = np.zeros(len(rules), int)
        for name, over, sup_mult, min_lift in V.SENS:
            over = dict(over)
            q = {k: over.pop(k) for k in ("q90", "qfire") if k in over}
            it_s = make_items(df, V.edges(df, MINE_YEARS, **q, **over))[ITEMS]
            ps = V.population(df, it_s, which)
            rs = V.mine(ps, MINE_YEARS, which, min_sup * sup_mult, min_lift)
            ms = V.masks_of(ps, rs)
            pks = [packed(m[i_tr]) for m in ms]
            ns = np.array([m[i_tr].sum() for m in ms])
            for k in range(len(rules)):
                if any(jac_packed(pk0[k], pks[c], n0[k], ns[c]) >= V.SAME_RULE_JACCARD for c in range(len(ms))):
                    present[k] += 1
            print(f"[stable] {which} {name} done", flush=True)
        robust = present >= 8
        card_s = V.pick(rules, masks, l_tr, i_tr, eligible=robust)
        n = len(y)
        flags = {"Paper card (chosen on 2012-2019)": V.card_flag(masks, card0, n),
                 "Support-stable card": V.card_flag(masks, card_s, n),
                 f"Single item {V.SINGLE[which]}": pb["it"][V.SINGLE[which]].to_numpy()}
        for period, idx in (("2020-2026", i_ho), ("2023-2026", i_te)):
            for name, f in flags.items():
                out_rows.append({"rule_set": which, "period": period, "method": name,
                                 "rules_in_pool": int(robust.sum()) if name.startswith("Support") else len(rules),
                                 **V.score_row(f, y, idx)})
        for label, ch in (("paper card", card0), ("support-stable card", card_s)):
            for k in ch:
                rule_rows.append({"rule_set": which, "card": label, "antecedent": rules.antecedent[k],
                                  "support": rules.support[k], "settings_present": int(present[k]),
                                  "lift_2012-2019": l_tr[k]})
        print(f"[stable] {which}: {int(robust.sum())} of {len(rules)} rules present in >= 8 of 10 settings; "
              f"{len(set(card0) & set(card_s))} card rules shared", flush=True)
    return pd.DataFrame(out_rows), pd.DataFrame(rule_rows)


# ------------------------------------------------------------------------------------- B. leave-one-region-out
def region_holdout(df):
    folds = [("province", p) for p in sorted(df.province.unique())] + [("island", i) for i in sorted(df.island.unique())]
    rows = []
    e_all = V.edges(df, MINE_YEARS)
    it_all = make_items(df, e_all)[ITEMS]
    paper_flags, pa_rows = {}, {}
    for which, min_sup in SETTINGS.items():
        pa = V.population(df, it_all, which)
        tr = np.isin(pa["year"], MINE_YEARS)
        ra = V.mine(pa, MINE_YEARS, which, min_sup)
        ma = V.masks_of(pa, ra)
        la = np.array([V.lift_of(m[tr], pa["y"][tr]) for m in ma])
        paper_flags[which] = V.card_flag(ma, V.pick(ra, ma, la, tr), len(pa["y"]))
        pa_rows[which] = pa["rows"]
    for level, name in folds:
        held = (df[level] == name).to_numpy()
        e = V.edges(df[~held], MINE_YEARS)
        it = make_items(df, e)[ITEMS]
        n_cells = df[held].drop_duplicates(["j", "i"]).shape[0]
        for which, min_sup in SETTINGS.items():
            p = V.population(df, it, which)
            y, yr = p["y"], p["year"]
            held_p = held[p["rows"]]
            i_tr = np.isin(yr, MINE_YEARS) & ~held_p
            i_te = np.isin(yr, V.HOLDOUT) & held_p
            if i_te.sum() == 0 or y[i_te].sum() == 0:
                continue
            cols = [c for c in ITEMS if c != TARGET and not (which == "quiet" and c in QUIET_CONSTANT)]
            # rules and card from the other regions only
            sel = i_tr
            rules = V.mine({**p, "it": p["it"][sel].reset_index(drop=True), "y": y[sel], "year": yr[sel]}, MINE_YEARS,
                           which, min_sup)
            masks = V.masks_of(p, rules)
            l_tr = np.array([V.lift_of(m[sel], y[sel]) for m in masks])
            card = V.pick(rules, masks, l_tr, sel)
            n = len(y)
            f_card = V.card_flag(masks, card, n)
            f_paper = paper_flags[which]
            assert (pa_rows[which] == p["rows"]).all()
            f_single = p["it"][V.SINGLE[which]].to_numpy()
            f_tree = V.tree_flag({**p, "it": p["it"], "y": y}, i_tr, cols)
            for method, f in (("Card from other regions", f_card), ("Paper card (all regions)", f_paper),
                              (f"Single item {V.SINGLE[which]}", f_single), ("Decision tree (other regions)", f_tree)):
                rows.append({"level": level, "region": name, "cells": n_cells, "rule_set": which, "method": method,
                             "rows": int(i_te.sum()), "positives": int(y[i_te].sum()), "base_rate": float(y[i_te].mean()),
                             "flagged": int(f[i_te].sum()), "tp": int((f[i_te] & y[i_te]).sum()),
                             **V.score_row(f, y, i_te)})
        print(f"[region] {level} {name}: done ({n_cells} cells)", flush=True)
    r = pd.DataFrame(rows)
    pooled = []
    for (level, which, method), g in r.groupby(["level", "rule_set", "method"]):
        pooled.append({"level": level, "rule_set": which, "method": method, "regions": len(g), "rows": g.rows.sum(),
                       "base_rate": float((g.base_rate * g.rows).sum() / g.rows.sum()),
                       "flagged_share": float(g.flagged.sum() / g.rows.sum()),
                       "precision": float(g.tp.sum() / max(g.flagged.sum(), 1)),
                       "recall": float(g.tp.sum() / g.positives.sum()),
                       "precision_min_region": float(g.precision.min()), "precision_max_region": float(g.precision.max())})
    return r, pd.DataFrame(pooled)


def main():
    df = V.load_base()
    it_base = make_items(df, V.edges(df, MINE_YEARS))[ITEMS]
    s_out, s_rules = stable_card(df, it_base)
    s_out.to_csv(RESULTS / "robust_card.csv", index=False)
    s_rules.to_csv(RESULTS / "robust_card_rules.csv", index=False)
    r, pooled = region_holdout(df)
    r.to_csv(RESULTS / "region_holdout.csv", index=False)
    pooled.to_csv(RESULTS / "region_holdout_pooled.csv", index=False)
    text = ["# Support-stable card and leave-one-region-out (generated by robust_region.py)\n", "\n## A. Cards\n",
            V.md(s_out), "\n## A. Card rules\n", V.md(s_rules), "\n## B. Pooled over held-out regions\n", V.md(pooled),
            "\n## B. By region\n", V.md(r)]
    (RESULTS / "robust_region.md").write_text("".join(text), encoding="utf-8")
    print("".join(text[:6]))


if __name__ == "__main__":
    main()
