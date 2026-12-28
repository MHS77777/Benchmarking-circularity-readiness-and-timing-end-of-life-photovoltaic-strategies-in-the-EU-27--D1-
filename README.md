# Will Europe's circular economy be ready for its solar waste wave?

**Benchmarking circularity readiness and timing end-of-life photovoltaic strategies in the EU-27 with dynamic fuzzy soft sets**

Code, frozen input data, processed panels, model outputs and documentation for the article by Muhammad Haris Saeed, Muhammad Saeed, Sadaf Ul Hassan, Muhammad Salman Habib, Mehran Ullah and Zeshan Aslam Khan, under review at *Renewable and Sustainable Energy Reviews* (special issue *Embedding Circular Practices into Renewable and Sustainable Energy Production and Management*; manuscript RSER-D-26-08753).

**Version 2.0.0 (December 2026)** accompanies the first revision of the manuscript. It contains the pipeline of the first submission unchanged in its computations, the analyses added in revision, the plan in which those analyses were specified before they were run, and the log of departures from that plan. `CHANGELOG.md` lists what changed since version 1.1.0 (October 2026).

## Reproduce everything

```bash
pip install -r requirements.txt
bash reproduce.sh
```

`reproduce.sh` regenerates every result from the public data frozen in `data/raw/`; no network access or credentials are needed. It runs the pipeline of the first submission, then the Revision 1 analyses, their figures and tables, and finally `code/rev1_verify.py`, which compares the 1,171 values of the revision's summary files with the reference run and stops with an error if any differs by more than a relative 1e-6. The whole run took 66 seconds on a two-core machine (Python 3.13; exact package versions in `requirements-lock.txt`).

`notebooks/Revision1_Colab.ipynb` does the same in Google Colab; it clones this repository.

## What the study does

| Layer | Question | Method |
|---|---|---|
| **A** | How circular is each member state, when the monitoring framework itself was revised in 2023? | Dynamic fuzzy soft set (DFSS) over 20 series of the Eurostat circular economy monitoring framework, windows 2012, 2016, 2020 and 2023, with the set of active indicators changing between windows; decomposition of score changes into exit, within-set and entry terms |
| **B** | When does each member state's photovoltaic end-of-life wave arrive, and how large is it? | Weibull cohort model with the early-loss and regular-loss curves of IRENA/IEA-PVPS (2016); mixture weight fitted to Eurostat collection statistics (71 country-years); Monte Carlo bands |
| **Coupling** | Where is readiness lowest relative to urgency? | Readiness gap G = urgency × (1 − readiness); rank probabilities over joint draws and over 72 alternative forms of the index |
| **C** | Which end-of-life strategy ranks first for each country group and decade? | DFSS over seven strategies, nine criteria and three horizons; institutional criteria from public statistics; joint sensitivity analysis |

## What the reviewers asked for, and where it is

| Item | Location |
|---|---|
| Code for Layers A to C | `code/layer_a.py`, `layer_b.py`, `layer_c_proxies.py`, `layer_c.py` (first submission); `code/rev1_layer_a.py`, `rev1_layer_b.py`, `rev1_coupling.py`, `rev1_layer_c.py` (analyses N1 to N18 of the revision) |
| Processed Eurostat extracts | `data/*.csv` and `data/*.json` (indicator panel by year and by window, active sets, PV capacity, population, PV-panel WEEE collected and put on the market); the API responses they are built from are in `data/raw/` |
| Monte Carlo seeds | Fixed in the code (table below); the draws themselves are stored in `results/rev1/B_N8_draws_common.npz` and `B_N8_draws_independent.npz` |
| Analysis plan and its hash | `analysis_plan/analysis_plan_R1.md` and `analysis_plan_R1.sha256` (SHA-256 `e6c8b0fb…f551aff4`, recorded before any revision code was run) |
| Departures from the plan | `deviations_log.md` |
| Model outputs | `results/` (first submission), `results/rev1/` (revision); `results/rev1/RESULTS_R1.md` is the report written by the code |

### Random seeds

| Step | Where | Seed |
|---|---|---|
| Layer A: k-means clustering of score trajectories (50 starts) and its bootstrap stability | `layer_a.py`, `cluster_trajectories` | 0 |
| Layer B: Monte Carlo of the first submission (600 draws) | `layer_b.py`, `monte_carlo` | 1 |
| Layer C: ±20 % perturbation of the first submission | `layer_c.py` | 0 |
| Revision 1, every stochastic step | `rev1_common.py` | 20261215 plus a fixed offset: bootstrap of the mixture weight (N6) +6; Monte Carlo (N8) +8 with common parameters and +108 with parameters drawn by state; joint draws of Layer C (N16) +16; single-source runs +160 to +164 |
| Revision 1: k-means in the archetype analysis (N13) | `rev1_coupling.py` | 0 |
| Horizontal jitter of points in Supplement Figure S6 | `rev1_supplement.py` | 1 |

## Headline results

All values are written by the code to `results/rev1/RESULTS_R1.md`.

| Result | Value |
|---|---|
| Share of the absolute change in window scores between 2020 and 2023 that comes from indicators leaving or entering the active set | 69.9 % (order-averaged three-term decomposition); 68.7 % (sequential); 64.7 % (two-term form of the first submission) |
| Agreement of simpler aggregations with the DFSS global ranking (Kendall tau-b) | pooled composite 0.98; retrospective full-panel composite 0.71; listwise composite 0.86 |
| Mixture weight of the early-loss curve | 0.18 (bootstrap 95 % interval 0.06–0.35; leave-one-country-out 0.14–0.21) |
| EU-27 cumulative end-of-life module mass | 1.4, 7.2 and 20.9 Mt by 2030, 2040 and 2050; 10th to 90th percentile of 5,000 draws 0.9–2.1, 5.4–9.8 and 16.9–26.2 Mt |
| Largest readiness gap | Greece first in 185,000 of 185,000 joint draws; Greece, Bulgaria and Cyprus are the top three in 72.4 % of them; Greece first in 69 % of 72 alternative forms of the index |
| First-ranked strategy | repair and refurbishment in 85–88 % of joint draws for 2026–30 and 71–76 % for 2031–40; high-value recycling in 94–96 % for 2041–50 |

## Repository layout

```
reproduce.sh            one command: first-submission pipeline, Revision 1 analyses, check against the reference run
requirements.txt        minimum package versions;  requirements-lock.txt: versions of the run that verified this release
code/                   Python scripts (see "Pipeline")
data/                   processed panels and active indicator sets
data/raw/               frozen Eurostat (JSON-stat) and World Bank API responses, retrieved 20 October 2026
results/                outputs of the first-submission pipeline (CSV, JSON)
results/rev1/           outputs of the Revision 1 analyses, including RESULTS_R1.md, CLAIMS_R1.md, figs/ and tables/
results/rev1_reference/ summary files of the reference run, read by code/rev1_verify.py
figs/                   figures of the first-submission pipeline (fig1 to fig13)
manuscript/tables/      LaTeX tables written by code/make_tables.py
manuscript/figs/        the same figures under the numbering of the first submission (Figure_1 to Figure_11)
workbooks/              LayerA/B/C_results.xlsx: the result tables as spreadsheets
analysis_plan/          analysis plan for the revision and its SHA-256
deviations_log.md       departures from the plan and implementation choices where the plan was silent
colab_verification.md   outcome of the authors' independent re-run in Google Colab
literature/             protocol and archived records of the literature searches reported in Supplement S6
supplementary/          Delphi questionnaire and Google Forms builder of the optional expert track (not used in the article)
notebooks/              Google Colab notebook
docs/first_submission/  analysis notes and build record of the first submission (October 2026), unchanged
CHANGELOG.md            changes since version 1.1.0
MANIFEST.sha256         SHA-256 of every file in the repository
```

Every file in `data/` (outside `raw/`), `results/` (outside `rev1_reference/`), `figs/`, `manuscript/` and `workbooks/` is written by `reproduce.sh`. In the run that verified this release, all 13 processed data files, all 45 result files of the first submission, all 39 result files of the revision and all 19 LaTeX tables were byte-identical to the versions deposited earlier. The figure files in the article were rendered earlier from the same code and results; they show the same content as the files here and can differ from them by a few pixels of text rendering or margin.

## Pipeline

| Script | Produces |
|---|---|
| `eurostat.py` | JSON-stat client with on-disk cache (`data/raw/`) |
| `build_panel.py` | indicator panel, three-year windows, availability table, active sets S1 and S2 |
| `fetch_layer_b_data.py` | PV capacity, population, PV-panel WEEE collected and put on the market |
| `layer_a.py` | DFSS scores and ranks, four simpler aggregations, two-term decomposition, clustering, 36-specification sensitivity |
| `layer_b.py` | cohort masses, Weibull mixture, fit of the mixture weight, Monte Carlo, wave timing, readiness gap and archetypes |
| `layer_c_proxies.py` | institutional capacities from WEEE and governance statistics; requirement matrix; fuzzy feasibilities |
| `layer_c.py` | strategy matrices per archetype and horizon, DFSS local and global scores, fuzzy TOPSIS |
| `synthesis.py`, `figures_a.py`, `figures_b.py`, `figures_c.py`, `make_tables.py`, `build_workbooks.py` | synthesis table, figures, LaTeX tables, workbooks |
| `rev1_layer_a.py` | N1 three-term decomposition; N2 fixed reference; N3 alternative windows; N4 confidence mappings; N5 simpler aggregations |
| `rev1_layer_b.py` | N6 mixture weight (bootstrap, variants, fit statistics); N7 collection ramp; N8 Monte Carlo; N9 mass per MW; N10 deployment and onset definitions |
| `rev1_coupling.py` | N12 72 forms of the index; N13 joint uncertainty and archetype stability; N14 relation between readiness and capacity |
| `rev1_layer_c.py` | N15 conventional methods; N16 joint and single-source draws and targeted tests; N17 Bulgarian collection rate; N18 treatment pathways only |
| `rev1_report.py`, `rev1_claims.py` | `RESULTS_R1.md` and `CLAIMS_R1.md` (statements of the first submission that the revision changes) |
| `rev1_run_all.py`, `rev1_verify.py` | run N1 to N18 in order; compare with the reference run |
| `rev1_figures.py`, `rev1_tables.py`, `rev1_supplement.py` | figures of the revised article (including N11, the arisings figure with the Monte Carlo band), its LaTeX tables, and Supplement Figure S6 |
| `ingest_forms.py`, `questionnaire.js` | optional expert track (Delphi responses to Layer C); not used in the article |

`data/expert_ratings_PLACEHOLDER.csv` and `data/expert_ratings_TEMPLATE.csv` show the input format of the optional expert track. No result reads them.

## Figures and tables of the revised article

| In the article | File | Written by |
|---|---|---|
| Fig. 1 (framework) | `results/rev1/figs/Figure_R1_flowchart.png` | `rev1_figures.py` |
| Fig. 2 (window ranks) | `manuscript/figs/Figure_2.png` (= `figs/fig2_bump_S2.png`) | `figures_a.py` |
| Fig. 3 (decomposition) | `results/rev1/figs/Figure_R1_decomposition.png` | `rev1_figures.py` |
| Fig. 4 (model against collection data) | `manuscript/figs/Figure_6.png` (= `figs/fig9_validation.png`) | `figures_b.py` |
| Fig. 5 (EU-27 arisings) | `results/rev1/figs/Figure_R1_wave.png` | `rev1_figures.py` |
| Fig. 6 (arisings by member state) | `manuscript/figs/Figure_8.png` (= `figs/fig8_country_waves.png`) | `figures_b.py` |
| Fig. 7 (urgency, readiness, gap) | `results/rev1/figs/Figure_R1_gap.png` | `rev1_figures.py` |
| Fig. 8 (strategy rank probabilities) | `results/rev1/figs/Figure_R1_strategy.png` | `rev1_figures.py` |
| Table 3 (indicator panel) | `results/rev1/tables/tabR_indicators.tex` | `rev1_tables.py` |
| Table 4 (DFSS scores) | `manuscript/tables/tab2_dfss.tex` | `make_tables.py` |
| Table 5 (decomposition) | `results/rev1/tables/tabR_decomposition.tex` | `rev1_tables.py` |
| Table 6 (results without the DFSS) | `results/rev1/tables/tabR_without_dfss.tex` | `rev1_tables.py` |
| Table 7 (wave by member state) | `results/rev1/tables/tabR_wave.tex` | `rev1_tables.py` |
| Table 8 (readiness gap) | `results/rev1/tables/tabR_gap.tex` | `rev1_tables.py` |
| Table 9 (strategy ranks) | `results/rev1/tables/tabR_activation.tex` | `rev1_tables.py` |
| Table 10 (robustness summary) | values from `results/rev1/RESULTS_R1.md` | `rev1_report.py` |
| Table 12 (comparison with IRENA/IEA-PVPS) | `results/rev1/tables/tabR_compare.tex` | `rev1_tables.py` |
| Supplement Figs S1 to S5 | `manuscript/figs/fig6_sensitivity_S2.png`, `fig13_fuzzy_scores.png`, `Figure_1.png`, `Figure_4.png`, `Figure_5.png` | `figures_a.py`, `figures_c.py` |
| Supplement Fig. S6, Table S3 | `results/rev1/figs/Figure_S_residuals.png`, `results/rev1/tables/tabS_decomposition_full.tex` | `rev1_supplement.py`, `rev1_tables.py` |

Tables 1, 2 and 11 of the article are text tables (literature, design summary, policy actions) and involve no computation.

## Data sources

- Eurostat: circular economy monitoring framework (`cei_*`), net PV capacity (`nrg_inf_epcrw`), population (`tps00001`), WEEE statistics (`env_waselee`, Annex I scope 2016–2018; `env_waseleeos`, open scope 2019–2024).
- World Bank Worldwide Governance Indicators (`GOV_WGI_RQ.EST`, `GOV_WGI_RL.EST`, 2021–2023).
- IRENA and IEA-PVPS (2016): Weibull shape parameters, mass-per-watt factors, module composition.
- Literature values of the quantified strategy criteria: comments in `code/layer_c.py` and Section S2.4 of the article's Supplement.

Delete `data/raw/` to refresh from the live APIs; the clients fall back to the network automatically. Results will then follow the data as published on that day.

## Software and use of AI tools

All analyses are in Python (pandas, NumPy, SciPy, scikit-learn, Matplotlib). The declaration of the article reads:

> During the preparation of this work the authors used Claude (Anthropic) to assist in drafting and structuring the manuscript, in planning and coding the analyses, in checking the consistency of numerical values between the text, tables and figures, and in searching the literature and formatting the reference list. After using this tool, the authors reviewed and edited all content, verified every data source, computation and result against the underlying inputs and model outputs, and take full responsibility for the content of the publication. No AI tool was used to generate or alter data, or to create or modify any image: all figures are plotted directly from the model outputs by the deposited code.

The authors re-ran the revision analyses independently; the outcome is recorded in `colab_verification.md`.

## Citation and licence

Please cite the article once published and this repository (version 2.0.0); `CITATION.cff` holds the metadata. A DOI-registered archive of the repository will follow on acceptance of the article.

Code: MIT (see `LICENSE`). Data: reused under the [Eurostat](https://ec.europa.eu/eurostat/about-us/policies/copyright) and [World Bank](https://www.worldbank.org/en/about/legal/terms-of-use-for-datasets) open-data terms.
