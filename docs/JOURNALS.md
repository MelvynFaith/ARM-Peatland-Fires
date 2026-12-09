# Journal shortlist (no article fee, Scopus-indexed), researched 4 December 2026

Goal: publish the paper with no author fees. Faculty rule: Scopus indexing is enough, no minimum quartile. No deadline.

Method: candidates from DOAJ (no-APC filter, 409 journals in computing, engineering and environment) plus known hybrid titles. Scopus coverage and quartile from the Scimago journal pages (quartile is the best quartile of the latest year, per subject category). Fee policy from each journal's own page where it could be reached, otherwise from DOAJ and publisher pages. Recent issues read for topic fit.

Lesson: lists of "free Indonesian Scopus journals" are out of date. Checked against the journals' own pages, JISEBI (author-paid since 2024) and IJAIN (USD 555) now charge. Also excluded for fees: ComSIS (EUR 400), Information Technology and Control (EUR 1000), International Journal of Computers, Communications and Control (EUR 900), Baltic Journal of Modern Computing (EUR 1000), Advances in Electrical and Computer Engineering (EUR 300), Journal of Ecological Engineering (about USD 330), Geographia Technica (processing fee). Fully open access with APC: Ecological Informatics (from 2024, about USD 2,200), International Journal of Wildland Fire (about USD 2,700 or more).

## Confirmed no fee

| Journal | Scimago | Model | Fit with this paper |
|---|---|---|---|
| iForest (SISEF, Italy) | Q2 (SJR 0.513) | Diamond: submission and publication free, own site | Forest science. Recent issues have wildfire papers (post-fire soil, burn-severity drivers with machine learning, Sep 2026). Peatland and rule mining are a stretch, but wildfire plus ML is in scope. |
| International Journal of Interactive Multimedia and AI (IJIMAI) | Q2 (SJR 0.678) | No APC or submission charge, own submissions page | Recent issue (vol 10 no 2, 2026): federated learning, graph networks, LLMs, video. Heavier and more AI-focused than this paper. |
| Acta Informatica Pragensia | Q2 (SJR 0.454) | Diamond OA (DOAJ no APC, journal homepage says diamond) | Applied informatics (retail stock prediction, AutoML, sentiment). Environmental topic is unusual there. |
| Revista de Teledetección | Q3 (SJR 0.215) | Diamond, journal page: no fees for authors or readers | Image-based remote sensing (Sentinel, InSAR, UAV). Tabular rule mining is a weaker fit. |
| Journal of Universal Computer Science | Q3 (SJR 0.308) | Diamond (consortium-funded, no submission or publication fee) | General computer science. Weak fit. |
| Journal of Information and Organizational Sciences | Q3 (SJR 0.239) | No APC (own site, DOAJ) | Recent issue is organisational and technology-adoption surveys. Poor fit. |

## Free through the subscription route (hybrid; fee only if open access is chosen)

| Journal | Scimago | Fit |
|---|---|---|
| Earth Science Informatics (Springer) | Q1 (SJR 0.761) | Geoscience informatics. Recent papers: seismology, groundwater, soil carbon, deep learning. Good topic family, high bar. Optional OA about EUR 2,890. |
| Knowledge and Information Systems (Springer) | Q1 (SJR 0.869) | Data mining core. High novelty bar. |
| Environmental Monitoring and Assessment (Springer) | Q2 (SJR 0.832) | Monitoring of natural resources and forests. Subscription route free. |
| Natural Hazards (Springer) | Q1 (SJR 1.018) | Wildfire papers appear (for example ML susceptibility, Germany 2025). High bar. |
| Journal of Environmental Informatics (ISEIS) | Q1 on Scimago (SJR 1.426; check) | Best scope match (systems science and IT for environmental management). Optional OA USD 3,000; USD 150 per page over 15 pages, so keep the paper within 15 pages in that journal's format. Fee text from a search snippet, not confirmed on the journal page. |

## Not confirmed

- Studies in Informatics and Control (Q3): no fee found in listings, no official statement reached.
- Journal of Environmental Informatics fee terms: confirm with jei@iseis.org before submitting.
- Springer hybrid status and current APC: confirm on the journal's Springer page.

## Decision notes

See the chat summary. Before submitting anywhere: confirm Scopus status on the Scopus source list, read the journal's own fee page, and reformat to the journal's template (this draft uses the generic Elsevier `elsarticle` class).

---

# Second research round (4 December 2026), UNFINISHED: paused because the usage limit is nearly used up

Method: topic scan of Crossref (where do papers on wildfire, hotspots and rule mining appear), DOAJ fee status, Scimago quartile (SJR 2025, best quartile), Springer journal pages (publishing model, first-decision time), journal author pages. Raw scripts and data were in the session scratchpad (not saved in the repo). Treat every number as needing a recheck on the journal's own page before submission.

## Springer hybrid journals (free if open access is not chosen; each journal page says "Publishing model: Hybrid")

| Journal | Scimago | Springer first decision (median) | Fit by title scan since 2021 (fire titles, of which with model words) | Note |
|---|---|---|---|---|
| Earth Science Informatics | Q1 (SJR 0.761) | 7 days | 28 / 13 | Machine-learning forest-fire papers appear. Best topic family, high bar. |
| Modeling Earth Systems and Environment | Q1 (SJR 0.668) | 10 days | 20 / 10 | Has an El Nino and IOD land and forest fire paper on Indonesia. |
| Environmental Monitoring and Assessment | Q2 (SJR 0.832) | 10 days | 51 / 8 | Its guidelines say there are no page charges under the normal (subscription) route; average article about 9,000 words. |
| Fire Technology | Q2 (SJR 0.604) | 46 days | 675 / 81 | Many building-fire papers; wildfire share unclear. |
| Natural Hazards | Q1 (SJR 1.018) | 20 days | 160 / 64 | High bar. |
| Environmental Science and Pollution Research | Q1 (SJR 0.909) | 16 days | 93 / 12 | Broad. |
| Journal of Forestry Research | Q1 (SJR 0.946) | not shown | 33 / 7 | Hybrid per its page. |
| Environmental Modeling and Assessment | Q2 | 15 days | 5 / 2 | Weak fit. |
| Journal of the Indian Society of Remote Sensing | Q2 | 20 days | 25 / 8 | Hybrid. |
| Spatial Information Research | Q2 | 10 days | 12 / 2 | Weak fit. |
| Knowledge and Information Systems | Q1 | 12 days | 1 / 0 | Data mining core, no fire. |
| Applied Intelligence | Q2 | 45 days | 14 / 3 | |
| Soft Computing | Q2 | 275 days (very slow) | n/a | Avoid. |

## No fee, confirmed on the journal's own pages

| Journal | Scimago | Notes |
|---|---|---|
| iForest | Q2 (SJR 0.513), coverage 2008-2026 | No submission or publication charge. No length limit, abstract up to 350 words, Word or similar, no footnotes (the equal-contribution footnote must move to the Acknowledgements, where author contributions are allowed), English only. 19 fire titles since 2021, 5 with model words. |
| Mires and Peat | Q2 (SJR 0.460), coverage shown 2015-2025 (check that Scopus still indexes it) | IMCG page: no subscriptions and no publication charges. Scope is peatland science, management, climate. Almost no machine-learning papers (about 1 since 2021), so a data-mining paper is a stretch. |
| Journal of Tropical Forest Science (FRIM, Malaysia) | Q3 (SJR 0.265) | Site states no fee for submitting or publishing. Limit 6,000 words including figures, tables and equations; abstract under 200 words; Word only; sections introduction, materials and methods, results and discussion. The current paper would need a large cut. Has a GIS and random-forest forest-fire susceptibility paper. |
| IJIMAI, Acta Informatica Pragensia, Revista de Teledeteccion, J.UCS, JIOS | see the first table above | Scimago coverage for several ends 2025; recheck Scopus. |

## Excluded because of fees (found this round)
Journal of Information and Communication Technology (UUM): USD 300 or MYR 1,000 since 2023, although DOAJ still says no APC (DOAJ is outdated in places). Biodiversitas USD 400. Forest and Society USD 400. Science and Technology Indonesia USD 300. Forum Geografi USD 450. Journal of ICT Research and Applications USD 150. Jurnal Manajemen Hutan Tropika IDR 1,000,000. Journal of Engineering Science and Technology USD 300. International Journal of Digital Earth, Geocarto International, Geomatics Natural Hazards and Risk (open access, about USD 2,800-3,300). Silva Fennica EUR 900. Journal of Forest Science (Czech) EUR 565. Revista Arvore (BRL 400). Open Geosciences EUR 1,300. Egyptian Journal of Remote Sensing and Space Sciences USD 1,650. Environmental Research Communications about USD 2,200. Intelligent Data Analysis: a 2025 library list shows a flat publication charge of USD 450 (unconfirmed). Arabian Journal of Geosciences: Scopus coverage ends 2022 (discontinued). Indonesian Journal of Geography: not found in Scimago.

## Not done yet (resume here)
- DOAJ no-APC forestry and geo journals still need a Scimago quartile and a Scopus check: Forest Systems, Croatian Journal of Forest Engineering, Central European Forestry Journal, Cerne, Annals of Forest Research, Annals of Silvicultural Research, Geodesy and Cartography, Computer Science (AGH), Geodetski vestnik.
- Elsevier subscription-route journals not checked for fees or page limits: Environmental Modelling and Software (Q1), Forest Ecology and Management (Q1), Fire Safety Journal (Q1), Expert Systems with Applications (Q1).
- Inderscience data-mining journals (IJDMMM Q4, IJBIDM Q3) and Intelligent Data Analysis: fee policy not confirmed.
- Scopus source list not downloaded (needs the user's permission); acceptance rates and review times only known for Springer journals.

## Preliminary ranking (to be confirmed)
1. iForest: free, no length limit, Q2, wildfire plus machine learning is in scope; audience is forest science, so add a short forest-fire context and a province map.
2. Earth Science Informatics (Q1, hybrid): closest topic family and fast first decision, but a high bar and likely rejection risk.
3. Modeling Earth Systems and Environment (Q1, hybrid): has an Indonesian fire precedent.
4. Environmental Monitoring and Assessment (Q2, hybrid).
5. Fallback for Q3-Q4: Journal of Tropical Forest Science (needs a cut to 6,000 words).
Rule from the user: submit to one journal at a time.

# Third research round (4 December 2026): Q3-Q4 computer-science and informatics journals

User decision: target Q3-Q4, and consider computer-science journals (the contribution is a method and a validation protocol, not fire science). No fee at all.

## Method
1. DOAJ API: every journal with `has_apc:false` in 20 subject terms (computer science, IT, AI, software, mathematics, environment, forestry, and others), English only: 1,330 journals, 824 after a keyword filter.
2. Scimago (SJR 2025): downloaded the category lists (CS subcategories, ecology, forestry, earth science, statistics, maths, decision sciences) from a loaded Scimago tab, matched by ISSN. 218 of the 824 matched; 139 are Q3 or Q4.
3. Journals outside DOAJ but known to be free (Acta Polytechnica Hungarica, Computing and Informatics, Studies in Informatics and Control, Informatica) were checked by title.
4. Fee check on each journal's own page (text search for fee, charge, APC), not on aggregators.
Caveat: Scimago data stops at 2025 and shows Scopus coverage years. A live check on the Scopus Sources list (Excel download) was NOT done because a download needs the user's permission.

## Confirmed no fee on the journal's own page, and Scopus-indexed per Scimago
| Journal | Quartile (SJR 2025) | Fee evidence | Scope fit | Notes |
|---|---|---|---|---|
| Acta Polytechnica Hungarica (Obuda Univ.) | Q2 (SJR 0.403), coverage 2004-2026 | Submission page: "There is no publication fee." | Applied engineering and informatics | 12-20 pages (paper is 23), official template, EasyChair, institutional emails only, review 8-10 months |
| Foundations of Computing and Decision Sciences (Poznan UT) | Q3 (0.249), 2012-2025 | Own Guide for Authors lists no fee; DOAJ: no APC | Computing + decision sciences; accepts applied ML papers (recent issues) | Submit by email to fcds@cs.put.poznan.pl; own site says nothing on fees beyond a free print copy, so ask the editor once |
| Journal of Universal Computer Science (J.UCS) | Q3 (0.308), 1996-2025 | About page: "free-of-charge policy for both authors and readers" (special-issue organisers may pay) | General computer science | Diamond OA, CC BY 4.0 since 2025 |
| Journal of Data Science (Renmin Univ.) | Q3 (0.309), 2020-2025 | OA policy page: "Funded by the School of Statistics ... there are no Article Processing Charges" | Statistics and data science | Needs LaTeX (we have it) and a code reproducibility check (we have code); good for the bootstrap material |
| Journal of Information and Organizational Sciences (Zagreb) | Q3, covered to 2025 | About page: no submission or publication fees, no APCs | Information systems, applied | Business-flavoured scope |
| Informatica (Slovenia) | Q3 (0.257), 1995-2025 | Fees page: no mandatory APC. Normal (11 months) and Fast Track (5 months) tiers are free; Ultra-Fast costs EUR 700 (do not choose it) | General informatics, AI | Slow first decision |
| Computer Science (AGH, Krakow) | Q4 per Scimago (0.209), 2017-2025; own site says Q3 | Authors page: "There is no publication fee" | General and applied CS, desk-rejects out-of-scope | Bans AI-generated text beyond language correction |
| Inteligencia Artificial (IBERAMIA) | Q3 (0.302), 2012-2026 | Submissions page: several statements of no fees for publication or editing | Artificial intelligence | AI-focused; ARM is a weaker fit |
| Complex Systems Informatics and Modeling Quarterly (Riga TU) | Q3 (0.293), 2019-2025 | Submissions page: "No charges are collected" | Informatics, modeling | |
| Journal of the Brazilian Computer Society | Q4 (0.183), 2000-2025 | About page: "free of charge for both authors and readers" (SBC reserves the right to charge non-members for platform use; that wording is about readers) | General CS | Lowest quartile; slow? not checked |

## Excluded after checking (fee found)
- Computing and Informatics (Slovak Academy of Sciences): EUR 250 publication fee on the submissions page (an aggregator said no APC; it is wrong).
- Studies in Informatics and Control: APC plus a fee above 10 pages (own APC page).
- Computer Science and Information Systems (ComSIS, Q2): EUR 400 publication fee.
- e-Informatica Software Engineering Journal: "The publication fee is ..." on the authors guide.
- Journal of ICT (UUM): USD 300 international, MYR 1,000 Malaysian, despite the DOAJ "no APC" flag.
- International Journal of Applied Mathematics and Computer Science: DOAJ lists up to EUR 900.
- Advances in Electrical and Computer Engineering: DOAJ lists an APC.
- Int. J. Computers, Communications and Control: charges (earlier finding).
- Malaysian Journal of Computer Science: has a publication-charge page; treated as paid.

## Not checked or inconclusive
- Information & Media (Vilnius, Q3, diamond OA): free, but scope is media and information science, a poor fit.
- Jordanian Journal of Computers and Information Technology (Q3), CLEI Electronic Journal (Q4), Journal of Computer Science and Technology (La Plata, Q4), Machine Graphics and Vision (Q4), Enterprise Modelling and Information Systems Architectures (Q3): pages did not load or fee statements not read. DOAJ says no APC for all of them.

## Ranking for this paper (Q3-Q4, no fee, applied rule mining with validation)
1. Foundations of Computing and Decision Sciences (Q3): decision sciences fits rule-based decision support; accepts applied ML; email submission.
2. Journal of Data Science (Q3): statistics framing suits the bootstrap and validation material; LaTeX and reproducibility are already met. Risk: the reviewers may want more statistical novelty.
3. Acta Polytechnica Hungarica (Q2, bonus quartile): free and stronger than Q3, but a 12-20 page limit (needs a cut of about 5 pages) and 8-10 months of review.
4. Journal of Universal Computer Science (Q3): free, general scope.
5. Journal of Information and Organizational Sciences (Q3): free, fine fit if the paper is framed as decision support.
6. Informatica (Q3, Normal tier): free but slow (11 months median first decision).
7. Computer Science AGH (Q4): free; Q3 or Q4 depending on source, so a safe but weakest quartile.
Rule from the user: submit to one journal at a time.

## Open questions before choosing
- Scopus status is from Scimago (coverage to 2025). Confirm each shortlisted journal on the Scopus Sources list before submitting (needs the user to approve a download or to look it up in Scopus).
- Ask FCDS and J.UCS editors in one line whether any author fee applies (FCDS's own pages are silent).
- Check word, page and abstract limits of the chosen journal before reformatting.

## Candidate list from the team (5 December 2026), verified

Candidates given by the user; the lecturer picks. Checked 5 December 2026 on Scimago (same-origin fetch), each journal's own pages, and article dates.

| Journal | Scimago (SJR 2025) | Scopus coverage (Scimago) | Fee | Speed evidence | Limits and notes |
|---|---|---|---|---|---|
| Journal of Data Science (Renmin Univ., ISSN 1680-743X) | Q3 (0.309) | 2020-2025 | None: "no Article Processing Charges" (open-access policy page) | Official target: first technical response within 6 weeks. Four recent articles, received to published: about 7.5, 3.5, 4.5 and 6 months | LaTeX PDF required; no page limit found. Not the same journal as "Journal of Data Science and Intelligent Systems" (Bon View), which a name search returns |
| Foundations of Computing and Decision Sciences (Poznan UT, on Sciendo) | Q3 (0.249) | 2012-2025 | No fee stated on its Guide for Authors; no statement either way on APC (see earlier open question) | No official timing. Four 2026 papers: submitted to accepted 59-189 days (median about 165), to published about 3 to 8.5 months | Email submission; double-blind |
| Computer Science (AGH Univ. Press) | Q3 (0.209) | 2017-2025 | None: "We do not apply any Article Processing Charges" | No official timing, no received/accepted dates on article pages; continuous publication since 2025 | 15-20 pages, abstract at most 150 words, Overleaf template required (otherwise desk-rejected) |
| Acta Polytechnica Hungarica (Obuda Univ.) | Q2 (0.403) | 2004-2026 | None: "no publication fee" | Official: "Review process may take about 8-10 months" | 12-20 pages |
| Journal of the Brazilian Computer Society (SBC) | Q4 (0.183) | 2000-2025 | None: diamond open access, free for authors and readers | No current timing. 57 articles from the Springer era (2020-2021): received to accepted median 245 days (quartiles 163-349) | One author must offer to review up to two papers; no survey papers |

Speed order on the evidence: Journal of Data Science, then FCDS, then JBCS (old data) and Acta Polytechnica Hungarica (about 8-10 months); Computer Science (AGH) unknown.

Scopus: Scimago takes its data from Scopus, and all five show coverage through 2025 or 2026, so none looks discontinued. A live check on the Scopus Sources list was not done (needs a download; ask the user first).
