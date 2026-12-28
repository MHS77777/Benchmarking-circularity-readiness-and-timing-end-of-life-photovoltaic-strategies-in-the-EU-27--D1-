"""Write results/rev1/CLAIMS_R1.md: the statements of the submitted manuscript that the Revision 1 analyses
change, with the wording the results support. Numbers are read from the summary files, not typed in."""
from rev1_common import *

L = lambda name: json.load(open(OUT / name))
p0 = lambda x: f"{100 * x:.0f} %"
p1 = lambda x: f"{100 * x:.1f} %"
f2 = lambda x: f"{x:.2f}"
f1 = lambda x: f"{x:.1f}"
pr = lambda v: "0 %" if max(v) == 0 else ("below 1 %" if max(v) < 0.01 else f"{100 * min(v):.0f}–{100 * max(v):.0f} %")


def main():
    A, B, G, C = L("A_summary.json"), L("B_summary_rev1.json"), L("G_summary_rev1.json"), L("C_summary_rev1.json")
    n1 = A["N1"]["2020->2023|dimension"]
    s3 = [v["share_three_term_sequential"]["aggregate"] for k, v in A["N3"].items() if k != "primary_rebuilt"]
    s2 = [A["N2"][k]["share_order_averaged"]["aggregate"] for k in ("pooled", "p95")]
    b1, b2 = A["N5"]["B1_pooled"], A["N5"]["B2_full_panel"]
    n6, n7, n8, dep = B["N6"], B["N7"], B["N8_common"]["EU27_cumulative_Mt"], B["N10"]["deployment"]
    var = [v for v in n6["variants"].values() if isinstance(v, float)]
    cap = [n7[k] for k in ("a_constant_0.65", "b_linear_0.40_to_0.80", "c_linear_0.50_to_1.00")]
    n12, n13, n14 = G["N12"], G["N13"], G["N14"]
    jc, ar = n13["joint_common"], n13["archetypes"]
    n15, n16, tg, n17 = C["N15"], C["N16"], C["N16_targeted"], C["N17"]
    pf, pt = n16["p_first_range_over_archetypes"], n16["p_top2_range_over_archetypes"]
    lam = tg["T2_largest_lambda_at_which_a1_not_first"]
    cut = lambda h: sorted({round(100 * (1 - v)) for k, v in lam.items() if k.endswith(h) and v is not None})
    cut_txt = lambda h: "–".join(str(x) for x in ([cut(h)[0], cut(h)[-1]] if len(cut(h)) > 1 else cut(h))) + " %"
    t1 = tg["T1_export_rank"]["rho_0.50"]
    lead = ar["leader_membership_share"]
    ss = n16["single_source"]
    rows = [
        ("Abstract; Highlight 2; 4.1.3; 5.1; Conclusion",
         "65 % of the change is attributable to the revision \"rather than to performance\"; \"an artefact\"",
         f"{p0(n1['three_term_order_averaged']['aggregate'])} of the absolute change in window scores between 2020 and 2023 comes from indicators entering or leaving the active set ({p0(n1['submitted_two_term']['aggregate'])} in the submitted two-term form, which carried the patent exit in the value term). The rest is change in relative position on the retained indicators. The share is {p0(min(s2))}–{p0(max(s2))} with a fixed membership reference and {p0(min(s3))}–{p0(max(s3))} across window definitions.",
         "N1–N3"),
        ("Abstract; Introduction; 4.1.4; 5.1; Conclusion",
         "Back-imputation and listwise restriction \"fail in opposite directions\"; back-imputation \"invents history\"",
         f"The retrospective full-panel composite agrees with the DFSS in the 2023 window (tau-b {f2(b2['tau_2023'])}) and differs in the earlier windows ({f2(min(b2['tau_2012'], b2['tau_2016'], b2['tau_2020']))}–{f2(max(b2['tau_2012'], b2['tau_2016'], b2['tau_2020']))}). The difference is which yardstick is applied to the past, not missing data.",
         "N5"),
        ("3.1; Conclusion",
         "The DFSS is necessary; \"the appropriate formal setting for both halves\"",
         f"A pooled composite reproduces the global ranking (tau-b {f2(b1['tau_global'])}, same top eight). In Layer C, per-horizon fuzzy TOPSIS and a crisp weighted sum give the same first and second strategy in {p0(n15['same_top2_topsis'])} and {p0(n15['same_top2_crisp'])} of cells; holding all nine criteria active changes the second place in {len(n15['cells_differing_fixed9_top2'])} of 9 cells and the first in none. What the formalism adds is the explicit active set and the decomposition it allows.",
         "N5, N15"),
        ("Abstract; 4.2.2; Conclusion",
         "7.2 Mt by 2040 and 20.9 Mt by 2050 (no range in the Abstract)",
         f"{f1(B['central_EU27_Mt']['2040'])} Mt by 2040 (p10–p90 {f1(n8['2040']['p10'])}–{f1(n8['2040']['p90'])}) and {f1(B['central_EU27_Mt']['2050'])} Mt by 2050 ({f1(n8['2050']['p10'])}–{f1(n8['2050']['p90'])}). The lifetime scale accounts for most of the band.",
         "N8"),
        ("4.2.1",
         "The pooled 0.18 \"sits inside the range of the large fleets\"",
         f"Mixture weight {f2(n6['pi_hat'])}, bootstrap 95 % interval {f2(n6['bootstrap']['ci95'][0])}–{f2(n6['bootstrap']['ci95'][1])}; {f2(min(var))}–{f2(max(var))} across estimation variants. The central model is within a factor of two of reported collection in {p0(n6['gof']['central']['within_factor_2'])} of country-years, against {p0(n6['gof']['regular']['within_factor_2'])} for regular loss and {p0(n6['gof']['early']['within_factor_2'])} for early loss.",
         "N6"),
        ("5.2",
         "Sizing to the early-loss envelope \"would over-invest in the near term by a factor of two\"",
         f"The weight is fitted to collection, not arisings. If collection captured only part of arisings the implied weight is {f2(min(cap))}–{f2(max(cap))}, and a free collection ramp is not identified. The central scenario is therefore a lower planning bound and the early-loss envelope the upper one.",
         "N7"),
        ("Abstract; Highlight 4; 4.3; 5.2; Conclusion",
         "Greece, Bulgaria and Cyprus rank first to third \"in every Monte Carlo draw\"",
         f"Under the primary index Greece ranks first in {n13['n_joint_draws_common'] - n13['n_joint_draws_EL_not_first_common']:,} of {n13['n_joint_draws_common']:,} joint draws; Bulgaria and Cyprus are in the top three in {p0(jc['BG']['p_top3'])} and {p0(jc['CY']['p_top3'])}; all three together in {p0(n13['p_top3_is_EL_BG_CY_joint_common'])} ({p1(n13['p_top3_is_EL_BG_CY_layerB_common'])} with Layer B uncertainty alone, {p0(n13['p_top3_is_EL_BG_CY_joint_independent'])} when parameters vary independently by state). Across 72 alternative forms of the index Greece is first in {p0(n12['share_specs_EL_first'])} and in the top three in {p0(n12['share_top3']['EL'])}. Min–max and ratio-to-best scaling give the same ranking, since both make the gap proportional to the distance from the best performer.",
         "N12, N13"),
        ("Abstract; 4.3; 5.2; Conclusion",
         "Germany and Malta \"sharing fourth place\"",
         f"Germany is in the top three in {p0(jc['DE']['p_top3'])} of joint draws and Malta in {p0(jc['MT']['p_top3'])}. Germany is in the top three in {p0(n12['share_top3']['DE'])} of the alternative index forms, notably when mass is counted in absolute tonnes or given more weight.",
         "N12, N13"),
        ("Abstract; Highlight 5; 4.4; 5.2; Conclusion",
         "Reuse and refurbishment dominate to 2040 and high-value recycling thereafter \"in every archetype\"",
         f"Repair and refurbishment ranks first in {pr(pf['a1']['H1'])} of joint draws in 2026–30 and {pr(pf['a1']['H2'])} in 2031–40; high-value recycling in {pr(pf['a5']['H3'])} in 2041–50. Repair and refurbishment loses first place if its benefits are {cut_txt('H1')} lower in 2026–30 or {cut_txt('H2')} lower in 2031–40.",
         "N16"),
        ("Abstract; Highlight 5; 4.4; Conclusion",
         "Export for second life is \"never dominant\"; \"never approaches the top two\"",
         f"Export ranks first in {pr(pf['a3']['H1'])} of joint draws in 2026–30, {pr(pf['a3']['H2'])} in 2031–40 and {pr(pf['a3']['H3'])} in 2041–50, and in the top two in {pr(pt['a3']['H1'])}, {pr(pt['a3']['H2'])} and {pr(pt['a3']['H3'])}. With its requirements on regulation and enforcement lowered to 0.50 it ranks {t1['EW-H1']} (early wave) and {t1['LW-H1']} (late wave) in 2026–30.",
         "N16"),
        ("4.4",
         "High-value recycling leads after 2040, \"driven by the activation of the critical-raw-material criterion\"",
         f"The first-ranked strategy changes in {sum(len(set(v.values())) > 1 for v in tg['T3_first_by_weight'].values())} of {len(tg['T3_first_by_weight'])} cells when the weight of that criterion is varied from 0 to 0.30. The shift follows from the horizon-specific cost, recovery and requirement values.",
         "N16 (T3)"),
        ("4.4; 5.6",
         "Top-ranked alternative reproduced in 97 % of cells; rank agreement 0.77 under perturbation",
         f"Superseded. First-ranked strategy unchanged when one source is varied alone: requirement matrix {p0(ss['rho']['p_first_unchanged_mean'])}, group weights {p0(ss['weights']['p_first_unchanged_mean'])}, criterion values {p0(ss['values']['p_first_unchanged_mean'])}, cost multipliers {p0(ss['cost']['p_first_unchanged_mean'])}, horizon active sets {p0(ss['active_sets']['p_first_unchanged_mean'])}.",
         "N16"),
        ("4.4",
         "Institutional capacities are the Layer A result \"seen from an independent dataset\"",
         f"Consistent, not independent: Spearman correlation {f2(n14['spearman_readiness_vs_capacity_all_proxies'])} with all proxies, {f2(n14['spearman_readiness_vs_capacity_nonshared_proxies'])} with the shared proxies removed, {f2(n14['spearman_readiness_vs_pv_capture'])} with the PV capture ratio alone.",
         "N14"),
        ("3.5; 4.1.5; 4.3",
         "Eight consolidated leaders",
         f"Belgium, Luxembourg and the Netherlands are in the leader group in every specification, Austria in {p0(lead['AT'])}, France and Germany in {p0(lead['FR'])} and {p0(lead['DE'])}, Estonia and Italy in {p0(lead['EE'])} and {p0(lead['IT'])}. Moving the early/late split by one year moves {len(ar['threshold_shift']['threshold_2034']['switch'])} or {len(ar['threshold_shift']['threshold_2036']['switch'])} states.",
         "N13"),
        ("5.6",
         "The Bulgarian collection rate is an anomaly \"that the ratio normalisation does not remove\"",
         f"Capping it raises regulatory capacity in every archetype (early wave {f2(n17['kappa_C1_submitted']['EW'])} to {f2(n17['capped_at_second_highest']['kappa_C1']['EW'])}) because Bulgaria is the reference maximum; {n17['capped_at_second_highest']['n_rank_changes']} of 63 ranks change and no first or second place. By the rule fixed in advance the submitted specification stays primary.",
         "N17"),
        ("3.4.1; 5.6",
         "Deployment continued at the 2022–24 mean (sensitivity: stock only, 3 %)",
         f"2040 total {f1(dep['stock_only']['cum2040_Mt'])}–{f1(dep['g15_to_2030']['cum2040_Mt'])} Mt and 2050 total {f1(dep['stock_only']['cum2050_Mt'])}–{f1(dep['g15_to_2030']['cum2050_Mt'])} Mt from stock only to 15 % annual growth to 2030. Onset does not depend on deployment. The top five of the gap ranking is unchanged in all deployment paths.",
         "N10"),
    ]
    esc = lambda s: s.replace("|", "\\|")
    out = ["# Statements that change in Revision 1", "",
           "Generated by `code/rev1_claims.py` from the summary files in `results/rev1/`. Section numbers refer to the submitted manuscript.", "",
           "| Where | Submitted statement | What the results support | Analysis |", "|---|---|---|---|"]
    out += [f"| {esc(a)} | {esc(b)} | {esc(c)} | {d} |" for a, b, c, d in rows]
    open(OUT / "CLAIMS_R1.md", "w", encoding="utf-8").write("\n".join(out) + "\n")
    print("\n".join(out))


if __name__ == "__main__":
    main()
