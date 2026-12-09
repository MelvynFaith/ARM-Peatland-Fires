# Status

Last updated: 2 December 2026.

## Course requirements

Data Mining course project, topic association rule mining (ARM). Weekly plan from the lecturer:

| Week | Requirement | Status |
|---|---|---|
| 10 | Find a dataset. Show the data, its characteristics, the BOD (Business Objective Determination) and the algorithms (more than one suggested) | Done, see [RESEARCH.md](RESEARCH.md) and [DATA.md](DATA.md) |
| 11 to 12 | Code: preprocessing, mining, evaluation | Done. Run on the real data, results in `results/` |
| 13 | Report 1 | Done: Indonesian docx in `docs/`, English progress report in [REPORT.md](REPORT.md) |
| 14 | Extra experiments, if requested | Not started (extinction rules, CBA-style classifier) |
| 15 | Article in Indonesian, IMRAD structure | Not started |
| 16 | Presentation | Dropped from the plan (5 Dec 2026, user decision) |

## Decisions made

- **Data.** Reuse the SIGAP Gambut weekly peat-cell dataset. It is built from public satellite and climate data, not from Kaggle.
- **Direction.** Two rule sets with a 7-day lead time:
  - ignition rules on quiet cells (no hotspot in 30 days);
  - extinction rules on burning cells (hotspot in the last 7 days).

  The reasons and the novelty are in RESEARCH.md, sections 2 and 3.
- **Algorithms.** Apriori and FP-Growth, plus ECLAT.
- **Splits.** Mine on 2012 to 2019, tune on 2020 to 2022, test once on 2023 to 2026 (`config.py`).
- **Output.** A rule card of about 10 ignition and 10 extinction rules, each tested against a baseline, then applied to the latest week as a demo.

## Done

- Research, novelty and BOD: `docs/RESEARCH.md`.
- Data pipeline copied into `src/`, documented in `docs/DATA.md`. It has not been run in this repo yet.

## Next steps (week 11)

1. Build the data. Set `FIRMS_MAP_KEY`, then run the pipeline (README). Check the row count and positive rate against DATA.md.
2. Item building, `src/items.py` (planned):
   - discretise features into items, with bin edges from 2012 to 2019 only;
   - add seasonal history per cell and month;
   - make the quiet and burning subsets.
3. Mining, `src/mine.py` (planned): Apriori, FP-Growth and ECLAT, keeping only rules whose consequent is `API_BARU` or `PADAM`. Record run time and memory at minimum support 5%, 2%, 1% and 0.5%. Add `mlxtend` to `requirements.txt`.
4. Evaluation, `src/evaluate_rules.py` (planned):
   - per-rule lift relative to the subset, the improvement over sub-rules, lift per year, and block-bootstrap intervals;
   - the rule card against random and seasonal-history baselines;
   - the El Niño versus normal contrast.

## Open questions

- Do the success thresholds in RESEARCH.md section 4 (holdout lift at least 1.5, support at least 0.5%) match the lecturer's expectations?
- Does the course allow reusing the competition project's data pipeline, and how should AI assistance be disclosed? The report should state both.
- Team (from the Report 1 cover): Elizabeth Yulita Abadi, Jap Robertus Kurniawan Setiabudi, Efraim Melvyn Rafelino Lahai (Kelompok 2).

## Week 11 progress (7 November 2026)

Full write-up: [REPORT.md](REPORT.md).

- **Code added:** `src/items.py` (preprocessing into 25 items), `src/mine.py` (Apriori, FP-Growth, ECLAT, class rules, benchmark), `src/evaluate_rules.py` (holdout and per-year lift, block bootstrap, El Niño contrast, rule card versus baselines, decision tree), `tests/smoke_test.py`.
- **BOD followed:** the week 11 BOD from the team: rules ending in "fire next week" on all cells, plus quiet cells for new ignitions (question 4). Extinction rules from RESEARCH.md are left for week 14.
- **Splits used:** mine on 2012 to 2019, holdout 2020 to 2026, also reported as 2020-2022 and 2023-2026 (`evaluate_rules.py`).
- **Data:** FIRMS, Peat-ML, ONI and boundaries downloaded. CHIRPS is blocked by a server outage on `data.chc.ucsb.edu`. Pipeline fixes are listed in DATA.md, "Week 11 changes to the pipeline".
- **Verified:** smoke test passes, the three algorithms give identical itemsets, Apriori runs with `low_memory=True` (the default needed too much RAM).
- **Next:** run the pipeline when CHIRPS is back and fill REPORT.md sections 7.2 to 7.6 from `results/summary.md`.

## Week 12 to 13 progress (2 December 2026)

- **Data:** CHIRPS was re-read from the CHC server once it was back. The 2026 file now ends on 31 October 2026, so the last weeks have real rain. The dataset was rebuilt: still 286,622 transactions, 413 cells, 20.98% positive.
- **Results:** `results/` is complete and committed. Headline numbers: fire rule set 340 rules, 313 (92%) stable; quiet rule set 35 rules, 32 (91%) stable; the fire card has 93.1% precision and 14.7% recall against 47.0% and 46.0% for the single item `TERBAKAR_7HARI`. Full tables in `results/summary.md`, discussion in REPORT.md section 7.
- **Demo:** `src/demo_card.py` applies the cards to the week of 27 October 2026 (`results/demo_latest_week.csv`): 54 fire cells and 40 quiet cells flagged.
- **Report 1:** `docs/Laporan Data Mining Week 10 - 13 (Kelompok 2 - ARM).docx`. Its numbers were produced before the rain fix. Differences after the rebuild: fire card precision 92.8% became 93.1% and recall 13.6% became 14.7% (flagged share 2.0% to 2.1%); median holdout lift 5.00 became 4.95; Q001 17.4% became 17.3%; demo fire cells 35 became 54.
- **Next (week 14):** extinction rules (consequent: fire stops), CBA-style classifier from the card, optional ERA5 humidity.

## Pre-final analyses (decided 2 December 2026, RUN 4 December 2026)

Code: `src/validate_extra.py` (about 1.5 minutes). Outputs: `results/validation_split_*.csv`, `results/sensitivity_*.csv`, `results/ml_baseline.csv`, `results/validation_extra.md`. Paper: sections 2.4 and 3.5 to 3.7, Tables 3 and 4. Results as found:

- **Validation split:** fire 229 of 232 validated rules stable on 2023-2026 (98.7%), quiet 25 of 26. Card chosen on 2020-2022: precision 93.3%, recall 23.0%, lift 5.29 on 2023-2026. Re-mined on 2012-2022: 316 of 327 fire rules stable, 26 of 26 quiet. Quiet card (12.5% precision) equals the decision tree (12.8%).
- **Sensitivity:** card accuracy stable in 8 of 10 settings (fire precision 91.9-93.5%). Doubling or halving the minimum support changes the card (only 2-3 of 10 rules stay). Under the criterion fixed in advance (80% of settings), only 4 of 10 fire and 6 of 10 quiet card rules are robust. Reported as found.
- **ML baseline:** at the same flagged share, logistic regression and gradient boosting on the same items match the card (fire 93.6% against 93.1% precision; quiet 11.2-11.4% against 11.0%). Gradient boosting on numeric features is better on quiet (13.7%, lift 2.43 against 1.95). So the card claims readability at no accuracy cost on these items, not best accuracy.

Original plan, kept for the record:

Goal: answer the first questions a reviewer will ask. About 2 hours of work. Rules are fixed before running, so nothing is tuned after seeing the answer.

| Step | Question | Method | Success criterion (fixed in advance) |
|---|---|---|---|
| 1. Validation split | Do rules chosen on 2012-2019 and tuned on 2020-2022 hold on 2023-2026? | Choose the card and thresholds on 2012-2022 only. Report 2023-2026 once. New code and a results table. | Report as found. Note that 2023-2026 was already seen in the pooled 2020-2026 evaluation. |
| 2. Sensitivity | Do the rules depend on the bin choices? | Re-run items, mine and evaluate with about 8 to 10 alternative settings (bin edges, minimum support, lift cutoff). Count how many of the 10 card rules survive. | A rule is robust if it stays in the card, or has a near-identical replacement, in at least 80% of settings. |
| 3. ML baseline | Does the readable card lose much accuracy? | Logistic regression and gradient boosting on the same features, trained on 2012-2019 (selection on 2020-2022), same flagged share as the card. | Report precision, recall and lift next to the card. If the card loses a lot, the paper claims readability, not accuracy. |
| 4. Write-up | Fit into the paper | Update REPORT.md section 7, STATUS.md and the paper draft. | |

Not planned: extinction rules and the CBA-style classifier. Extinction rules would need renaming to "hotspot cessation" (no hotspot does not mean the fire is out). The CBA classifier adds little over the card against baselines.

## 2026 El Nino season test (RUN 4 December 2026)

Script `src/test_2026.py`; outputs `results/test_2026.csv`, `test_2026_card_rules.csv`, `test_2026_rule_stability.csv`, `test_2026_fire_rate.csv`, `test_2026.md`. Nothing refitted on 2026. 2026 = 14 archive weeks (Jan-Jul) + 9 NRT weeks (20 Aug-15 Oct). Not a fresh hold-out: 2026 was already in the pooled 2020-2026 evaluation. Paper: new subsection "The 2026 El Nino season" (Table 5), plus one sentence each in abstract, methods, discussion, limitations, conclusion. Paper is now 17 pages.

- Context: Aug-Oct fire rate 2026 = 58.7%; archive years: 2012 59.8%, 2014 56.7%, 2015 69.0%, 2019 58.9%, 2023 43.6%, 2024 30.4%, 2020-2022 and 2025 7-16%. So the NRT rate is plausible (not proof; the flare-filter artefact is not excluded). This softens the old "59% fire rate" caveat.
- Fire card on 2026 NRT: precision 97.0%, recall 69.1%, flags 41.8% of rows, lift 1.65 (cap 1.70 at base rate 58.7%). Single item 86.3/88.4; tree 84.5/91.2; LR and GB items 97.3 at card share. Jan-Jul archive: card flags only 44 of 5,782 rows, precision 61.4% (2020-2025: 88.2%); too few rows.
- Quiet card on 2026 NRT: 13.9% precision vs base 9.9%, flags 59.5%; single item 13.7, tree 13.6, no gain. Jan-Jul: 15.5% vs 8.9% (lift 1.74), tree 17.3%. Only 4 of 10 quiet card rules have bootstrap lower bound > 1 on NRT; three rules with lift 2.7-3.3 in 2012-2019 have lift ~0.9 (each under 100 rows).
- Rule stability on all 2026 weeks (rules with >= 30 flagged rows): fire 288 of 309 (93%), quiet 18 of 27. On NRT alone the lift criterion is uninformative for fire (cap 1.70).
- Honest read: the fire card holds in the extreme season but is then a broad flag; the quiet card is useless at the peak. This does not make the paper "ride on" the event; it is a consistency check. Q2 odds unchanged.

## Support-stable card and leave-one-region-out (RUN 4 December 2026)

Script `src/robust_region.py`; outputs `results/robust_card*.csv`, `region_holdout*.csv`, `robust_region.md`. Criteria fixed before running. Paper: two new subsections (tables 5 and 6) before the 2026 section; abstract, methods, discussion, limitations, conclusion updated. Paper is now 20 pages.

- Support-stable card (pool = rules present in >= 8 of 10 sensitivity settings; 290 of 340 fire, 28 of 35 quiet; 8 of 10 card rules shared with the paper card): criterion "within 3 points precision" NOT met. Fire 2020-2026: 88.4% precision, 19.1% recall, 2.9% flagged (paper card 93.1 / 14.7 / 2.1); 2023-2026: 89.2 vs 94.5. Quiet: 9.4% precision, 23.4% flagged (paper card 11.0 / 16.8; single item 8.7). Stability costs about 5 points (fire) and 1.6 (quiet). Reported as found; the original card stays the main one. Insight: the rules are recoverable across settings, the greedy selection is what is unstable.
- Leave-one-region-out (rules, bins, card, tree learned without the region on 2012-2019, tested on region 2020-2026): fire provinces pooled 91.1% precision, 16.3% recall (paper card 93.1 / 14.7; single 47.0; tree 49.5); beats single item in all 11 provinces where it flags (Aceh and N. Sumatra: no flags); islands 94.7% (Kalimantan, rules from Sumatra) and 93.0% (Sumatra). Quiet provinces pooled 11.8% (paper 11.0, tree 11.0, single 8.7), beats single item in 12 of 13; islands: Kalimantan 12.8% = paper card, but Sumatra (rules from Kalimantan) 7.0%, lift 1.35, below single item 7.8% and tree 9.0%. Quiet rules do not transfer Kalimantan to Sumatra. Border cells make the province test less strict than the island test.
- Both checks reported honestly: first costs precision, second mostly supports the fire card and exposes a limit of quiet rules. Net effect on Q2 odds: small positive (answers the two obvious reviewer questions: spatial transfer and rule stability).

## Polish round: intervals, literature, abstract, Table 2 (4 December 2026)

Script `src/ci_headline.py` (block bootstrap over weeks, 1,000 resamples, seed 42, same resamples for all methods so differences are paired); outputs `results/ci_headline.csv`, `ci_headline_diff.csv`. Paper: new subsection "Uncertainty of the headline estimates" with Table 5 (CI table); 17 new references, all checked against Crossref (and abstracts via OpenAlex), bibliography re-ordered by first citation (31 references); abstract cut from 328 to about 255 words; Table 2 (fire card examples) narrowed to fit. Paper is now 23 pages.

- Fire card 2020-2026: precision 93.1% (90.0-95.0), recall 14.7% (9.2-20.4). Card minus single item +46.1 pts (42.4-49.9); minus tree +46.4 (42.6-50.3); minus LR or GB on items about -0.5 pts, CI includes 0; GB numeric is 2.0 pts better (0.6-3.9).
- Quiet card: precision 11.0% (9.7-12.3), recall 32.8% (28.1-37.6). Card minus single item +2.2 (1.4-3.0); minus tree -0.2 (-0.6 to +0.2), so "on par with the tree" is now supported; GB numeric 2.7 pts better (1.9-3.5). 2026 NRT: quiet card vs single item +0.3 (-0.4 to +0.8), fire card vs single +10.7 (8.5-13.4).
- New references: Agrawal 1993, Page 2002, Page and Hooijer 2016, Gaveau 2014, Koplitz 2016, Field 2009, Wotton 2009, Usup and Hayasaka 2023, Hayasaka 2023, Sitanggang and Ismail 2011, Jain 2020, Dong 2024, Roberts 2017, Rudin 2019, Bayardo and Agrawal 1999, Tan 2004, Tansey 2008. Claims attached to them were limited to what titles and abstracts say. The Tansey page numbers were not verified, so the entry uses the DOI.
- Caveat: tool quirk found. In bash heredocs a double backslash is collapsed to one, which broke one LaTeX table row (`\\`). For LaTeX edits use the Edit tool or write the script with the Write tool.

## Paper (week 14 to 15)

- Draft 2 (English, Elsevier `elsarticle` class, generic and not tied to a journal): `paper/main.tex`, built to `paper/main.pdf`. No placeholders. The three validation steps above are listed as future work and as limitations in the paper.
- Figures: `paper/figures/`, made by `src/make_figures.py` from `data/` and `results/`.
- Open: the target journal (the template must match it), length limit, and the lecturer's own format rules. Affiliation and the lecturer are in the author block; teammates' emails are not needed (corresponding author only).

Build the PDF: `cd paper`, then `pdflatex main.tex` twice (Elsevier `elsarticle`, MiKTeX installed per user on 2 December 2026). `paper/main.pdf` is draft 2 (English, 12 pages).

## Handoff (4 December 2026, end of session; replaces the 2 December handoff)

**Goal.** Publish the paper (association rule mining on Indonesian peatland fires) in a Scopus-indexed journal with NO article fee (the user cannot pay). Faculty rule: Scopus is enough, no minimum quartile (the lecturer thinks Q3 or Q4 is realistic). No deadline. Course: week 14-15 = paper, week 16 = presentation.

**State of the paper** (`paper/main.tex`, built `paper/main.pdf`, 15 pages, English, `elsarticle` generic class, builds without warnings):
- Authors in order: Efraim Melvyn Rafelino Lahai (first, with equal-contribution footnote), Elizabeth Yulita Abadi (equal contribution), Jap Robertus Kurniawan Setiabudi (equal contribution), Devi Dwi Purwanto (lecturer, last author, corresponding). The corresponding email is the literal text `BELUM` in the `cortext` line (the user asked for this until they have Devi's email; replace before any submission). Affiliation: Informatics Study Program, Faculty of Engineering, Widya Mandala Catholic University Surabaya. No AI-use statement (user's choice). No acknowledgements section (equal contribution is a footnote instead).
- Sections: introduction, methods (data, items, mining, evaluation, additional checks), results (algorithms, fire rules, quiet rules, cards vs baselines, validation 2023-2026, sensitivity, ML baseline, demo week), discussion with limitations, conclusion, data and code availability, 14 references.
- Figures: `paper/figures/`, rebuilt by `python src/make_figures.py`. Figure 1 is the six-box pipeline. All labels English.

**Analyses done** (`src/validate_extra.py`, ran 4 December 2026; outputs `results/validation_split_*.csv`, `results/sensitivity_*.csv`, `results/ml_baseline.csv`, `results/validation_extra.md`):
1. Validation split: 229 of 232 fire rules validated on 2020-2022 are stable on 2023-2026 (quiet 25 of 26). Validated card: 93.3% precision, 23.0% recall. Quiet card (12.5% precision) equals the decision tree (12.8%).
2. Sensitivity (10 settings): card accuracy stable in 8 of 10; changing the minimum support swaps most of the card. Under the preset 80% criterion only 4 of 10 fire and 6 of 10 quiet card rules are robust. Reported as found.
3. ML baseline: logistic regression and gradient boosting on the same items match the card at the same flagged share. Gradient boosting on numeric features is better on quiet (precision 13.7%, lift 2.43 against 1.95).

**Journal research** (`docs/JOURNALS.md`, committed): lists of "free Indonesian Scopus journals" are out of date. Excluded for fees: JISEBI, IJAIN, ComSIS, Information Technology and Control, IJCCC, Baltic J Modern Computing, Ecological Informatics, Intl J Wildland Fire, and others. Confirmed no fee: iForest (Q2), IJIMAI (Q2), Acta Informatica Pragensia (Q2), Revista de Teledetección (Q3), J.UCS (Q3), JIOS (Q3). Hybrid, free via the subscription route: Earth Science Informatics (Q1), KAIS (Q1), Environmental Monitoring and Assessment (Q2), Natural Hazards (Q1), Journal of Environmental Informatics (Q1 on Scimago; USD 150 per page over 15 pages; fee text not confirmed on the journal page). Topic fit: iForest is the most plausible Q2 (forest science, recent wildfire plus machine-learning papers); the others fit less.

**Honest assessment given to the user (4 December 2026):** the method is not new (applied study on open data), so Q2 is possible but more likely rejected than accepted; the lecturer's Q3-Q4 is a sound baseline. The paper does NOT really ride on new data from a real event: nearly all data is 2012-2022 and the 2026 El Niño season is only the tail (near-real-time rows have a 59% fire rate, an unverified caveat). Plan suggested: try one Q2 no-fee journal first (iForest; read its guide, it wants forestry and ecology relevance), submit to one journal at a time, fall back to a Q3-Q4 Scopus journal. An earlier remark that Q2 became "more realistic" after the extra checks was an overstatement, corrected in chat.

**Done after the previous handoff:** the 2026 El Nino season test, the support-stable card and the leave-one-region-out test (sections above). Paper rebuilt (now 23 pages after the polish round below). No cheap analyses are left; further work should wait for the target journal. NOTE: if Journal of Environmental Informatics is chosen, the paper is over its 15-page free limit in elsarticle format (check page count in its own template).

**Waiting on the user:** (1) (resolved: all cheap analyses done); (2) the target journal (read iForest's author guidelines first and confirm its fee and page limits; the paper then needs that journal's template); (3) (resolved 5 Dec 2026: corresponding-author email filled in the paper); (4) whether to push to GitHub (not pushed on purpose: the user wants the draft and figures kept out of the public repo for now); (5) whether Abadi and Setiabudi agree with the equal-contribution wording.

**Git:** local `main` is about 10 commits ahead of `origin/main` (latest adds `docs/JOURNALS.md`). The last push to origin was `687f594`. Never add Claude attribution to commits (see `CLAUDE.md`).

**Still open, lower priority:** the teammate's Report 1 docx (`docs/Laporan Data Mining Week 10 - 13 (Kelompok 2 - ARM).docx`) still has pre-rain-fix numbers (fire card 92.8% precision then, 93.1% now); Table 2 columns in the paper are narrow; the Arincy and Sitanggang study area and thresholds are unverified and kept out of the paper; `docs/RESEARCH.md` marks those thresholds as unverified.

**Tools and environment:** Python 3.14 venv at `D:\College\Semester 5\UAS\Data Mining\.venv`; MiKTeX in `C:\Users\Melvyn Faith\AppData\Local\Programs\MiKTeX\miktex\bin\x64` (run pdflatex twice in `paper/`). Pitfall: when scripting edits to `main.tex` from Python, use raw strings (a plain `"\f"` becomes a form feed). Scimago blocks scripted downloads (Cloudflare) but works through the Chrome extension tab with same-origin fetch; the Scopus source list was not downloaded (it would need the user's permission). The user prefers English everywhere and terse replies (`/caveman ultra`).

## Lecturer feedback round (5 December 2026)

Eight points from the lecturer, all applied to `paper/main.tex` (draft 3, 36 pages, builds with no errors or undefined references):

1. Keywords: none of the eight appears in the title.
2. Citations: numbered by first appearance; the bibliography was reordered to match (31 references, 1 to 31 in order of first citation).
3. Pipeline flow: Figure 1 in Methods, vertical layout only (12 steps, three phases), made by `src/make_pipeline.py`. A horizontal grid was drawn first and dropped at the user's request (5 Dec 2026). No icons or logos, on purpose: plain boxes with phase colours.
4. Introduction: Background, Research gap, Objectives and Novelty as subsections.
5. Dataset: Methods section 2.3 (rows, instances, columns, missing values, label balance, item table), plus Appendix B (per province, per year, per feature). Counts from `src/dataset_stats.py`; LaTeX tables from `src/make_tables_tex.py`.
6. Method steps: steps 1 to 12, each with exact parameters.
7. Proportions (words, floats excluded): Introduction 879, Methods 2,071, Results 2,546, Discussion 2,241, Conclusion 219.
8. Declarations: CRediT (BELUM placeholders), funding, competing interest, ethics, data and code availability. No AI-use statement, per the earlier decision.

Added to Results: rule-funnel table, six-rule tables for fire and quiet, ten-setting sensitivity table.
Found while checking: the sensitivity setting "many hotspots = 3 or more" equals the baseline (the learned edge is already 3), so nine settings really differ. Noted in the Table caption; the counts of "ten settings" in the text are unchanged.
To confirm with co-authors: funding and competing-interest wording, CRediT roles, equal-contribution wording.
