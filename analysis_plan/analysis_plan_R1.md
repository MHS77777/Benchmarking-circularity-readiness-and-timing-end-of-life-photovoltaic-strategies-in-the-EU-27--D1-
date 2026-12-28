# Analysis plan for Revision 1 — RSER-D-26-08753

Version 1.0, 15 December 2026. Written before any revision code was run on outcome data. Its SHA-256 is recorded in `analysis_plan_R1.sha256`. Any later departure is entered in `deviations_log.md` with date and reason.

## 0. General rules

- **Primary specifications are those of the submitted manuscript** and are not changed, except where stated in N1, N8 and N13. All new analyses surround them.
- All numbers in the revised manuscript are read from files written by the code in `repo/code/rev1_*.py` to `repo/results/rev1/`. Nothing is typed in.
- Inputs are the frozen data of the submission (`repo/data`, retrieved 20 October 2026). No new data are downloaded.
- Random seed for every stochastic step: 20261215 (numpy `default_rng`), offset by a fixed integer per analysis.
- Rank agreement is Kendall's tau-b throughout. Ranks are descending in score, ties by average rank.
- Claims in the text follow the results under the rules in Section 6.

Notation: A_t active set in window t; P_t(u; S) the local score of state u in window t computed on indicator set S with the primary settings (reference normalisation, dimension-balanced weights, confidence on).

## 1. Layer A

**N1 Decomposition.** For consecutive windows t0 → t1 let R = A_t0 ∩ A_t1 (retained), X = A_t0 \ A_t1 (leaving), E = A_t1 \ A_t0 (entering).

- Three-term sequential form: exit = P_t0(R) − P_t0(A_t0); within = P_t1(R) − P_t0(R); entry = P_t1(A_t1) − P_t1(R). The three sum to P_t1(A_t1) − P_t0(A_t0).
- Order-averaged form: exit as above (a leaving indicator has no data at t1, so it can only be removed at t0 values). The remaining change is split between within and entry as the mean of the two orderings: (i) values first, within = P_t1(R) − P_t0(R), entry = P_t1(R ∪ E) − P_t1(R); (ii) entry first, entry = P_t0(R ∪ E) − P_t0(R), within = P_t1(R ∪ E) − P_t0(R ∪ E). Ordering (ii) needs the entering indicators at t0. It is feasible for 2020 → 2023 and not for 2016 → 2020 (food waste has no data in 2016), where only the sequential form is reported.
- Structural effect = exit + entry. Within-set effect = within.
- Aggregate structural share = Σ_u |structural| / (Σ_u |structural| + Σ_u |within|). Per-state share = |structural| / (|structural| + |within|); median and quartiles reported.
- **Headline statistic:** the aggregate structural share of the order-averaged three-term decomposition for 2020 → 2023 under the primary settings. Reported beside it: the submitted two-term value (exit carried in the value term) and the three-term sequential value. Also computed under equal-per-indicator weights.

**N2 Fixed-reference membership.** (a) Reference for each indicator = best value over all states and all four windows with data (maximum for benefit, minimum for cost), instead of the best value in each window. (b) Reference = 95th percentile within the window (benefit) or 5th percentile (cost), membership capped at 1. Reported: global ranks, tau-b with primary, N1 headline share under each.

**N3 Alternative windows.** A window is post-revision (2023 indicator set) if its first year is 2022 or later; otherwise the 2018 set, with food waste active when reported by at least 22 states. The 22-state threshold applies in every window. Variants: (a) single years 2012, 2016, 2020, 2023; (b) five windows 2011–13, 2014–16, 2017–19, 2020–22, 2023–24, equal window weights; (c) the primary windows with the year 2020 dropped from the third window. Reported: active-set sizes, tau-b of the global ranking with primary, structural share of the last transition (three-term sequential, comparable across variants).

**N4 Confidence mapping.** (a) every flagged observation 0.5; (b) break 0.95, provisional 0.95, estimated or definition differs 0.90, low reliability 0.75; imputed-cell confidence 0.10 and 0.50 in place of 0.25. Reported: tau-b with primary; number of imputed cells in the active sets.

**N5 Comparison with simpler aggregations.** For B1–B4 as submitted: global tau-b; per-window tau-b (B2, B3, B4); number of states moving three or more places globally and in the 2023 window; overlap of the top eight with the DFSS top eight.

## 2. Layer B

**N6 Estimating π.** Fit sample and estimator as submitted (71 country-years above 100 t, Hungary 2018 excluded, least squares in logs, grid of 201 values on [0, 1]).

- Interval: country-cluster bootstrap, 2,000 resamples of the 15 countries with replacement, percentile 95 % interval. Leave-one-country-out range.
- Fit statistics on the fit sample for the central, early-loss and regular-loss models: RMSE and MAE of log residuals, mean and median absolute percentage error, share of observations within a factor of two and of three. Also by reporting scope (2016–18; 2019–24) and by country.
- Variants of the estimate: Hungary 2018 included; thresholds of 50 t and 500 t; least squares in tonnes; each scope period alone; Poland excluded; countries with at least five qualifying years only.
- Supplement outputs: fit-sample table; residuals by year, fitted value and country.

**N7 Collection ramp.** π re-estimated on collected / c_y for assumed capture shares c_y: (a) constant 0.65; (b) linear from 0.40 in 2016 to 0.80 in 2024; (c) linear from 0.50 to 1.00. One free fit of (π, y0, s) with c_y = 1 / (1 + exp(−(y − y0)/s)), grid π ∈ [0, 1] step 0.01, y0 ∈ [2005, 2030] step 0.5, s ∈ [1, 10] step 0.5; reported with the range of π over all grid points whose squared error is within 5 % of the minimum, as a statement of identification.

**N8 Monte Carlo redesign (replaces the submitted design).** 5,000 draws. In each draw the central scenario is π·early + (1 − π)·regular with: π drawn from the N6 bootstrap distribution; η ~ Triangular(25, 30, 35) and mass multiplier ~ Triangular(0.85, 1, 1.15) as submitted; early and regular shape parameters each ~ Triangular(0.8α, α, 1.2α). The ±20 % range on the shape parameters is an assumption with no empirical basis claimed. Point estimates stay at π̂, η = 30 and the nominal shapes. Bands are p10–p90 as submitted; p2.5–p97.5 in the Supplement. Per draw: cumulative arisings by state to 2030, 2040, 2050 (continued deployment), annual EU series, and onset and midpoint from the 2024 stock.

- Variant: all five parameters drawn independently for each member state.
- One-at-a-time ranges: each parameter at the 5th and 95th percentile of its distribution, the others central; EU totals to 2040 and 2050.

**N9 Mass per MW.** 2024 anchor ∈ {50, 55, 60} t/MW and 2050 anchor ∈ {35, 42, 50} t/MW, nine combinations; EU totals to 2040 and 2050, central scenario.

**N10 Deployment and onset.** Annual additions from 2025 grow at g ∈ {0, 3, 8, 15} % per year from the 2022–24 mean until 2030 and are level thereafter; also 3 % continued to 2050 (as submitted) and stock only. Reported: EU totals to 2040 and 2050; per-capita arisings to 2040; primary readiness-gap ranking and its tau-b with the submitted ranking. Onset thresholds of 5, 10 and 20 % of the 2024 stock's cumulative-to-2050 arisings. Absolute onset: first year in which annual central arisings reach 0.5 kg per inhabitant (2024 population, continued deployment at g = 0); 2051 if never reached.

**N11.** Fig. 7 redrawn with the N8 p10–p90 band.

## 3. Coupling

**N12 Specification grid.** 72 specifications: readiness scaling {min–max (primary); ratio to best; raw score; rank percentile} × aggregation {urg·(1 − rdy) (primary); [urg + (1 − rdy)]/2; min(urg, 1 − rdy)} × weight on the mass component of urgency {0.25; 0.5 (primary); 0.75} × mass basis {per capita to 2040 (primary); absolute to 2040, ratio to maximum}. The geometric mean named in the plan summary is replaced by the minimum operator, because the geometric mean orders states exactly as the product does.

Readiness variants under the otherwise primary form: (i) 2023-window score; (ii) score projected to the onset year, P_2020 + slope × (onset − 2020), slope by least squares through the 2012, 2016 and 2020 window scores, clipped to [0, 1]; (iii) PV- and WEEE-specific readiness, the mean of the four Layer C country capacities.

Reported: ranks; tau-b with primary; for each state the share of the 72 specifications in which it is in the top three and top five.

**N13 Joint uncertainty.** Readiness from each of the 36 specifications of the submitted Layer A sensitivity grid (which includes the primary) and from Scenario S1, 37 vectors; urgency from each N8 draw (per-capita arisings normalised by the central maximum, onset from the draw); primary index form. Rank distributions reported for (a) Layer B draws with primary readiness, (b) the 37 readiness vectors with central urgency, (c) both crossed: probability of rank 1, top three, top five; 5th–95th percentile of rank.

Archetypes: for each of the 37 vectors, k-means on the standardised trajectory with k chosen by silhouette as submitted; the leader group is the cluster with the highest mean global score; early and late wave by the median onset of the others. Reported: share of specifications in which each state keeps its submitted archetype; effect of moving the early/late threshold one year either way.

**N14 Consistency check.** Spearman correlation of the Layer A global score with (a) the PV capture ratio, (b) mean institutional capacity, (c) mean institutional capacity computed without the proxies shared with or overlapping Layer A (circular-sector employment and investment, municipal recycling rate, WEEE recycling rate).

## 4. Layer C

**N15 Conventional per-horizon methods.** In each of the nine archetype–horizon cells: DFSS local ranking against fuzzy TOPSIS (as submitted) and against a crisp weighted sum of the modal normalised values with the same weights: tau-b, same first-ranked strategy, same top-two set. Also the DFSS local ranking with all nine criteria active in every horizon against the submitted active sets.

**N16 Global sensitivity.** 5,000 joint draws. Per draw: each requirement entry moves −0.25, 0, +0.25 with probabilities 0.25, 0.5, 0.25, clipped to [0.25, 1] (inverse entries likewise in magnitude); group weights 0.05 + 0.80·Dirichlet(1, 1, 1, 1); cost multipliers L ~ U(0.80, 1.00), LW ~ U(1.00, 1.30), EW = 1; every criterion value × U(0.8, 1.2) independently per criterion and strategy, without truncation at zero (the submitted perturbation code truncated negative values such as net revenues to zero; the revised analysis does not); horizon active sets drawn uniformly from {submitted; critical-raw-material criterion also active in H1; regulatory readiness retained in H3; both}. Ranking by graded mean. Reported per cell: probability that each strategy takes each rank; probability of first and of top two; 5th, 50th, 95th percentile of the score. Each of the five sources is also varied alone.

Targeted tests, others at submitted values: (T1) export requirements on regulatory readiness and enforcement at 1.00, 0.75, 0.50; (T2) benefit values of repair-and-refurbishment and cascaded second use on recovery, avoided emissions, critical-raw-material recovery and employment multiplied by λ from 1.0 down to 0.3 in steps of 0.1, reporting the largest λ at which repair-and-refurbishment is no longer first in H1 and H2; (T3) weight of the critical-raw-material criterion from 0 to 0.30 in steps of 0.05 in H2 and H3, other weights rescaled proportionally; (T4) the treatment bill at real discount rates of 0, 3 and 5 % to 2026.

**N17 Bulgarian collection rate.** WEEE collection rate of Bulgaria capped at the second-highest national value before normalisation; and Bulgaria excluded from that proxy. Capacities and rankings recomputed. **Rule:** the submitted specification stays primary unless capping changes the first- or second-ranked strategy in at least one of the nine cells, in which case the capped specification becomes primary and the submitted one is reported as the comparison.

**N18 Treatment pathways only.** Ranking of the first five strategies with take-back and disposal removed; order compared with their order in the seven-strategy ranking, cell by cell.

## 5. Documentation tasks (no outcome data)

L1: re-run and archive the three OpenAlex queries. L2: literature additions, each reference verified against a bibliographic database before it is cited.

## 6. Rules linking results to claims

1. The share of the 2020 → 2023 change attributed to the revision is the N1 headline statistic, whatever its value; the submitted 65 % is reported as the two-term value.
2. Rank statements for the readiness gap use the probabilities from N13(c). "In every draw" is used only if the probability is 1 in N13(c).
3. Statements about strategies use the rank probabilities from N16. "Never" and "always" are used only for probabilities of 0 and 1 in the joint draws.
4. Uncertainty ranges for the 2040 and 2050 totals are the N8 p10–p90 bands.
5. A robustness analysis that contradicts a statement in the submitted text leads to a change in the statement, not in the specification.
