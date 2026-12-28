#!/usr/bin/env bash
# Reproduces every result, figure, table and workbook from the frozen API responses in data/raw/
# (no network needed): first the pipeline of the first submission, then the analyses added in
# Revision 1, then a check of the Revision 1 summary files against the reference run.
# About one minute on a laptop-class machine (66 s on two cores in the run that verified release 2.0.0).
set -euo pipefail
cd "$(dirname "$0")/code"
python3 build_panel.py
python3 fetch_layer_b_data.py
python3 layer_a.py          # includes the decomposition/DFSS consistency assertion
python3 layer_b.py
python3 layer_c_proxies.py
python3 layer_c.py
python3 synthesis.py
python3 figures_a.py && python3 figures_b.py && python3 figures_c.py
python3 make_tables.py
python3 build_workbooks.py
mkdir -p ../workbooks && mv -f ../LayerA_results.xlsx ../LayerB_results.xlsx ../LayerC_results.xlsx ../workbooks/
echo "First-submission pipeline complete: see results/, figs/, manuscript/tables/, workbooks/"
# manuscript figure numbering (Figure_N.png in manuscript/figs) from the analysis figure files
cd ..
declare -A MAP=( [1]=fig1_availability_active_sets [2]=fig2_bump_S2 [3]=fig3_decomposition_S2 [4]=fig4_baselines_S2 [5]=fig5_clusters_S2 [6]=fig9_validation [7]=fig7_eu_wave [8]=fig8_country_waves [9]=fig10_urgency_readiness_map [10]=fig11_gap_materials [11]=fig12_activation_timeline )
for n in "${!MAP[@]}"; do cp "figs/${MAP[$n]}.png" "manuscript/figs/Figure_${n}.png"; done
cp figs/fig6_sensitivity_S2.png figs/fig13_fuzzy_scores.png manuscript/figs/
echo "manuscript/figs refreshed (Figure_1–11, S1–S2)"
# Revision 1: analyses N1-N18 of analysis_plan/analysis_plan_R1.md, their figures and tables, and the check
cd code
python3 rev1_run_all.py
python3 rev1_figures.py
python3 rev1_tables.py
python3 rev1_supplement.py
python3 rev1_verify.py
echo "Revision 1 analyses complete and equal to the reference run: see results/rev1/"
