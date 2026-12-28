# Deviations log — Revision 1 (RSER-D-26-08753)

Analysis plan: `analysis_plan/analysis_plan_R1.md`, version 1.0, 15 December 2026.
SHA-256: `e6c8b0fb4eb1ae2a48bd5bdad4b91cd8ded5e479ef7ac5f86b8f218af551aff4`

The plan was hashed before any revision code was run on outcome data. Every later departure from it is listed below with date, what changed and why.

| # | Date | Analysis | Departure from plan | Reason |
|---|---|---|---|---|
| 1 | 2026-12-15 | N13 archetypes | Addition, labelled exploratory in code and report: archetype stability also reported for the specifications in which the silhouette criterion selects k = 2. The planned statistic over all 37 specifications is reported unchanged. | When k = 4 or 6 is selected the "leader" cluster is a smaller subset, so the planned statistic mixes the choice of k with changes of membership. Added after seeing the planned result. |

## Implementation choices where the plan was silent

Made when the code was written, before its results were seen.

- **N8, state-independent variant:** 5,000 draws, the same number as the main design.
- **N16, requirement matrix:** one shift per strategy–criterion pair, applied to all three horizons, so the horizon-to-horizon changes of the submitted matrix are preserved.
- **N16, criterion values:** multipliers drawn independently for each archetype–horizon cell, as in the submitted perturbation.
- **N16, single-source runs:** 2,000 draws per source.
- **N1:** the entry-first ordering is treated as feasible when every entering indicator is reported by at least 22 states in the earlier window (the same threshold as for the active sets).
- **N13:** in the draws, the onset component of urgency is normalised by the central maximum, as the mass component is.
- **N14, non-shared capacity:** mean over the criteria that retain at least one proxy after removal (regulatory readiness, enforcement, social acceptance).

## Findings about the submitted code made while implementing the plan

- The submitted ±20 % perturbation of Layer C truncated negative criterion values (net revenues) at zero. The plan (N16) specifies no truncation; the submitted statistics from that perturbation are superseded by N16.
- The submitted Layer C mean rank agreement of 0.77 included the unperturbed run and the two alternative-weight runs; over the 29 perturbed runs it was 0.75 (baseline audit, 14 December 2026).

## After the first full run (15 December 2026)

| # | What | Why | Effect on results |
|---|---|---|---|
| 2 | `rev1_report.py`: the line on the disposal strategy now gives exact counts from `C_N16_summary.csv` | The rounded summary printed "first 0 %, top two 0 %"; disposal ranks first in 1 of 5,000 draws in one cell and in the top two in 2 of 5,000 in three cells, so "never" would have been wrong | None on any number; wording of one report line. Summary files unchanged (1,171 of 1,171 values agree with the reference run) |
| 3 | New scripts `rev1_figures.py` and `rev1_tables.py` | Figures and LaTeX tables of the revised manuscript are written by code from the result files | Presentation only; no new analysis |
| 4 | Literature search re-run on 15 December 2026 (`literature/search_protocol.md`) | The record lists of the October 2026 search were not saved | The revised text reports the December search: 13, 18 and 40 records found; one soft-set study of circular-economy waste management now appears and is cited |

Colab check: the author's run reproduced all 39 result files (28 byte-identical, 11 equal to floating-point rounding); see `colab_verification.md`.

5. **16 December 2026 (documentation tasks L1 and L2).** Two literature searches were added (Q4, rankings and models of circularity in EU member states; Q5, hybrids of machine learning and fuzzy multi-criteria methods), archived in `literature/search_archive/` and reported in Supplement S6. Seven references were added. The audit of the reference list is kept with the manuscript files and is not part of this repository. The description of the module composition in Section 3.4.3 now separates the values of the source from the values set in `layer_b.py` (silver 0.05 %, other metals 0.45 %, glass 75.5 %); no result changed. No outcome analysis was added or changed.

6. **28 December 2026 (release of version 2.0.0).** The repository was assembled for release. Comments and docstrings that described an earlier state were corrected in `layer_b.py` (the mixture weight is fitted to the 2016–2024 collection series) and `layer_c.py` (institutional criteria come from the public-data proxies; the expert track is optional and was not used). `rev1_tables.py` reads the submitted tables from `manuscript/tables/` inside the repository; `rev1_supplement.py` writes Supplement Figure S6 and skips the Supplement's LaTeX when its source is not beside the repository; `reproduce.sh` runs the Revision 1 analyses and `rev1_verify.py` after the submitted pipeline. No setting or computation changed. The complete pipeline was re-run from the release folder: the 13 processed data files, the 45 result files of the submitted pipeline, the 39 result files of the revision and the 19 LaTeX tables are byte-identical to the deposited ones, and 1,171 of 1,171 summary values agree with the reference run. The figure files and workbooks in the repository are those written by that run.
