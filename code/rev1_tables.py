"""Revision 1 LaTeX tables. Reads results/ and results/rev1/, writes results/rev1/tables/*.tex.

Run after rev1_run_all.py:  python rev1_tables.py
"""
import numpy as np
import pandas as pd
from rev1_common import RES, OUT

TAB = OUT / "tables"
f3 = lambda v: f"{v:+.3f}".replace("-", "$-$")
pct = lambda v: "--" if pd.isna(v) else ("100" if v >= 0.9995 else ("0" if v == 0 else ("$<$1" if v < 0.005 else f"{100 * v - 1e-6:.0f}")))


def wrap(name, caption, label, spec, head, rows, star=True, size="footnotesize", note=None):
    env = "table*" if star else "table"
    body = "\n".join(rows)
    s = (f"\\begin{{{env}}}[pos=t]\\centering\\{size}\n\\caption{{{caption}}}\n\\label{{{label}}}\n"
         f"\\begin{{adjustbox}}{{max width=\\linewidth}}\\begin{{tabular}}{{{spec}}}\\toprule\n{head} \\\\ \\midrule\n{body}\n\\bottomrule\\end{{tabular}}\\end{{adjustbox}}\n"
         + (f"\\par\\smallskip\\raggedright\\scriptsize {note}\n" if note else "") + f"\\end{{{env}}}\n")
    (TAB / f"{name}.tex").write_text(s, encoding="utf-8")
    return s


def decomposition():
    d = pd.read_csv(OUT / "A_N1_decomposition.csv")
    d = d[(d["from"] == 2020) & (d["to"] == 2023)].copy()
    d["structural"] = d.exit + d.entry_avg
    d["total"] = d.P_t1 - d.P_t0
    st, wi = d.structural.abs().sum(), d.within_avg.abs().sum()
    share = 100 * st / (st + wi)
    row = lambda r: f"{r.geo} & {r.P_t0:.3f} & {r.P_t1:.3f} & {f3(r.exit)} & {f3(r.entry_avg)} & {f3(r.within_avg)} & {f3(r.structural)} & {f3(r.total)} & {int(r.rank_t0)} & {int(r.rank_t1)}"
    head = "MS & $P_{2020}$ & $P_{2023}$ & Exit & Entry & Within-set & Structural & Total & Rank$_{2020}$ & Rank$_{2023}$"
    sel = pd.concat([d.nsmallest(6, "structural"), d.nlargest(6, "structural").iloc[::-1]])
    cap = ("Decomposition of the change in window score between the 2020 and 2023 windows into an exit term (the patent indicator leaving the active set), "
           "an entry term (eight indicators entering) and a within-set term (change in relative position on the ten retained indicators), order-averaged (Eq.~\\eqref{eq:decomp}). "
           f"Structural = exit + entry. Six largest negative and six largest positive structural effects; all 27 member states are in Supplement Table~S3. "
           f"Across the 27 member states the structural terms account for {share:.0f}\\,\\% of the summed absolute effects. MS: member state.")
    wrap("tabR_decomposition", cap, "tab:decomp", "@{}lccrrrrrcc@{}", head, [row(r) + " \\\\" for r in sel.itertuples()])
    capS = "Three-term decomposition of the 2020 to 2023 change in window score for all 27 member states, order-averaged, sorted by structural effect. Columns as in Table~5 of the article."
    wrap("tabS_decomposition_full", capS, "tab:S_decomp", "@{}lccrrrrrcc@{}", head, [row(r) + " \\\\" for r in d.sort_values("structural").itertuples()])
    return share


def without_dfss():
    a = pd.read_csv(OUT / "A_N5_baselines.csv").set_index("baseline")
    c = pd.read_csv(OUT / "C_N15_methods.csv")
    names = {"B1_pooled": "Pooled composite (all window--indicator pairs)", "B2_full_panel": "Retrospective full-panel composite (20 indicators in every window)",
             "B3_listwise": "Common-core composite (indicators active in every window)", "B4_topsis": "Fuzzy TOPSIS per window"}
    rows = ["\\multicolumn{5}{@{}l}{\\emph{Layer A: global ranking of 27 member states}} \\\\"]
    for k, r in a.iterrows():
        per = "--" if pd.isna(r.tau_2012) else ", ".join(f"{r[f'tau_{t}']:.2f}" for t in (2012, 2016, 2020, 2023))
        t8 = "--" if pd.isna(r.top8_overlap) else (f"{int(r.top8_overlap)} of 8" + ("" if pd.isna(r.top8_out) or int(r.top8_overlap) == 8 else f" ({r.top8_out} out, {r.top8_in} in)"))
        rows.append(f"{names.get(k, k)} & {r.tau_global:.2f} & {per} & {int(r.n_shift_ge3_global)} & {t8} \\\\")
    rows.append("\\midrule\\multicolumn{5}{@{}l}{\\emph{Layer C: ranking of seven strategies in nine archetype--horizon cells}} \\\\")
    rows.append("Method & Mean $\\tau_b$ & Cells with a different order & Same first & Same top two \\\\ \\midrule")
    for lab, t, f1, f2 in [("Fuzzy TOPSIS per horizon", "tau_topsis", "same_first_topsis", "same_top2_topsis"), ("Crisp weighted sum per horizon", "tau_crisp_sum", "same_first_crisp", "same_top2_crisp"),
                           ("All nine criteria active in every horizon", "tau_fixed_9_criteria", "same_first_fixed9", "same_top2_fixed9")]:
        diff = c[c[t] < 1 - 1e-12]
        rows.append(f"{lab} & {c[t].mean():.2f} & {len(diff)} of 9 & {int(c[f1].sum())} of 9 & {int(c[f2].sum())} of 9 \\\\")
    cap = ("What changes when the dynamic fuzzy soft set is replaced by a simpler method. Agreement with the primary result is Kendall's $\\tau_b$. "
           "Layer A: per-window agreement is given for the 2012, 2016, 2020 and 2023 windows; shifts count member states moving three or more places in the global ranking; "
           "top eight refers to the eight highest-ranked states.")
    head = "Method & Global $\\tau_b$ & Per-window $\\tau_b$ & Shifts $\\geq 3$ & Top eight"
    wrap("tabR_without_dfss", cap, "tab:baselines", "@{}p{6.4cm}cccc@{}", head, rows)


def wave():
    cs = pd.read_csv(RES / "B_country_summary.csv", index_col=0)
    bd = pd.read_csv(OUT / "B_N8_country_bands_common.csv", index_col=0)
    eu = pd.read_csv(OUT / "B_N8_eu_annual_band.csv").set_index("year")
    rows = []
    for u, r in cs.sort_values(["onset_10pct", "cum_eol_2050_kt"], ascending=[True, False]).iterrows():
        b = bd.loc[u]
        rows.append(f"{u} & {r.installed_2024_MW / 1000:.1f} & {int(r.onset_10pct)} & {int(r.mid_50pct)} & {r.cum_eol_2040_kt:,.0f} & {b.cum2040_p10_kt:,.0f}--{b.cum2040_p90_kt:,.0f} & "
                    f"{r.cum_eol_2050_kt:,.0f} & {b.cum2050_p10_kt:,.0f}--{b.cum2050_p90_kt:,.0f} & {r.cum_eol_2040_kg_cap:.1f} \\\\".replace(",", "\\,"))
    rows.append("\\midrule")
    rows.append(f"EU-27 & {cs.installed_2024_MW.sum() / 1000:.0f} & & & {cs.cum_eol_2040_kt.sum():,.0f} & {eu.cum_p10_t[2040] / 1000:,.0f}--{eu.cum_p90_t[2040] / 1000:,.0f} & "
                f"{cs.cum_eol_2050_kt.sum():,.0f} & {eu.cum_p10_t[2050] / 1000:,.0f}--{eu.cum_p90_t[2050] / 1000:,.0f} & \\\\".replace(",", "\\,"))
    cap = ("End-of-life PV arisings by member state under the central scenario, ordered by onset. Onset and midpoint: years in which cumulative arisings from the stock installed by 2024 "
           "reach 10\\,\\% and 50\\,\\% of that stock's arisings to 2050. Bands: 10th to 90th percentile of 5{,}000 Monte Carlo draws with parameters common to all member states. MS: member state.")
    head = "MS & Installed 2024 (GW) & Onset & Midpoint & To 2040 (kt) & p10--p90 & To 2050 (kt) & p10--p90 & To 2040 (kg per inhabitant)"
    wrap("tabR_wave", cap, "tab:wave", "@{}lcccrcrcc@{}", head, rows)


def gap():
    g = pd.read_csv(RES / "B_readiness_gap.csv", index_col=0)
    cs = pd.read_csv(RES / "B_country_summary.csv", index_col=0)
    rp = pd.read_csv(OUT / "G_N13_rank_probabilities.csv", header=[0, 1], index_col=0)
    tf = pd.read_csv(OUT / "G_N12_top_frequency.csv", index_col=0)
    ar = pd.read_csv(OUT / "G_N13_archetype_stability.csv", index_col=0)
    rows = []
    for u, r in g.sort_values("gap", ascending=False).iterrows():
        rows.append(f"{int(r.gap_rank)} & {u} & {r.urgency:.2f} & {r.readiness_norm:.2f} & {r.gap:.3f} & {cs.cum_eol_2040_kt[u] / 1000:.2f} & {cs.cum_eol_2050_kt[u] / 1000:.2f} & "
                    f"{pct(float(rp.loc[u, ('joint_common', 'p_top3')]))} & {pct(float(rp.loc[u, ('joint_independent', 'p_top3')]))} & {pct(tf.share_top3[u])} & "
                    f"{r.archetype.split(':')[0]} & {pct(ar.share_same[u])} \\\\")
    cap = ("Readiness gap $G=\\mathrm{urg}\\,(1-\\mathrm{rdy})$ of the EU-27 under the primary index, with cumulative arisings in absolute terms and the stability of each state's position. "
           "Top three (\\%): share of 185{,}000 joint draws (37 Layer~A specifications $\\times$ 5{,}000 Layer~B draws) in which the state is among the three largest gaps, "
           "with lifetime and mass parameters common to all states or drawn independently by state, and share of 72 alternative forms of the index. "
           "Archetype: L leaders, EW early wave, LW late wave; the last column is the share of the 37 specifications in which the state keeps that archetype. MS: member state.")
    head = ("Rank & MS & Urgency & Readiness & Gap & To 2040 (Mt) & To 2050 (Mt) & \\multicolumn{1}{p{1.5cm}}{\\centering Top three, common (\\%)} & "
            "\\multicolumn{1}{p{1.5cm}}{\\centering Top three, by state (\\%)} & \\multicolumn{1}{p{1.5cm}}{\\centering Top three, 72 forms (\\%)} & Archetype & \\multicolumn{1}{p{1.4cm}}{\\centering Same archetype (\\%)}")
    wrap("tabR_gap", cap, "tab:gap", "@{}rlcccccccccc@{}", head, rows)


def indicators():
    """Adds the 2018 and 2023 framework items to the submitted indicator table."""
    src = (RES.parent / "manuscript" / "tables" / "tab1_indicators.tex")
    if not src.exists():
        src = RES.parent.parent / "manuscript" / "tables" / "tab1_indicators.tex"
    if not src.exists():
        print("indicator table skipped: manuscript/tables/tab1_indicators.tex not found (run make_tables.py first)"); return
    m18 = {"WGDP": "3", "MW": "3", "FW": "4", "RRMW": "5", "RRAW": "5", "RRPW": "6", "RRWEEE": "6", "CMU": "7", "INV": "9", "GVA": "9", "EMP": "9", "PAT": "10"}
    m23 = {"MF": "1", "RP": "1", "WG": "3", "WGDP": "3", "MW": "3", "FW": "3", "PW": "3", "PPW": "3", "RRMW": "4", "RRAW": "4", "RRPW": "5", "RRWEEE": "5", "CMU": "6",
           "INV": "8", "GVA": "8", "EMP": "8", "PAT": "9", "CF": "10", "GHG": "10", "MID": "11"}
    out = []
    for line in src.read_text(encoding="utf-8").splitlines():
        cells = line.split(" & ")
        if len(cells) == 12 and cells[1].strip() in m23:
            code = cells[1].strip()
            cells.insert(4, f"{m18.get(code, '--')} & {m23[code]}")
            line = " & ".join(cells)
        elif line.startswith("Dimension & Code"):
            line = "Dimension & Code & Indicator & Dir. & 2018 & 2023 & 2012 & 2016 & 2020 & 2023 & 2012 & 2016 & 2020 & 2023 \\\\ \\midrule"
        elif "\\multicolumn{4}{c}{Reporting (of 27)}" in line:
            line = " & & & & \\multicolumn{2}{c}{Framework item} & \\multicolumn{4}{c}{Reporting (of 27)} & \\multicolumn{4}{c}{$e\\in A_t$} \\\\ \\cmidrule(lr){5-6}\\cmidrule(lr){7-10}\\cmidrule(lr){11-14}"
        elif "\\begin{adjustbox}" in line:
            line = "\\begin{adjustbox}{max width=\\linewidth}\\begin{tabular}{@{}p{2.6cm}lp{5.0cm}lcccccccccc@{}}\\toprule"
        elif line.startswith("\\caption{"):
            line = ("\\caption{Indicator panel: the twenty country-level series of the Eurostat circular economy monitoring framework used here, with the numbered item of the 2018 framework "
                    "(ten items) and of the 2023 framework (eleven items) to which each belongs, benefit (B) or cost (C) direction, number of EU-27 member states reporting in each window, "
                    "and membership of the framework-faithful active set $A_t$ (Scenario S2). The series cover seven of the ten 2018 items and nine of the eleven 2023 items; "
                    "green public procurement, trade in recyclable raw materials, the recycling rate of plastic packaging and the two series reported only at EU level "
                    "(end-of-life recycling input rates, self-sufficiency for raw materials) are not in the panel. "
                    "RRAW has data to 2020 and falls below the reporting threshold in the 2020 window; PAT ends in 2021.}")
        out.append(line)
    (TAB / "tabR_indicators.tex").write_text("\n".join(out) + "\n", encoding="utf-8")


def carried_tables():
    """Two submitted tables that are kept: new Monte Carlo bands in the comparison table; caption pointer in the activation table."""
    base = RES.parent / "manuscript" / "tables"
    if not (base / "tab10_compare.tex").exists():
        base = RES.parent.parent / "manuscript" / "tables"
    if not (base / "tab10_compare.tex").exists():
        print("carried tables skipped: manuscript/tables not found (run make_tables.py first)"); return
    bd = pd.read_csv(OUT / "B_N8_country_bands_common.csv", index_col=0)
    out = []
    for line in (base / "tab10_compare.tex").read_text(encoding="utf-8").splitlines():
        cells = line.split(" & ")
        if len(cells) == 8 and cells[0].strip() in bd.index:
            u = cells[0].strip()
            cells[-1] = f"{bd.cum2050_p10_kt[u] / 1000:.2f}--{bd.cum2050_p90_kt[u] / 1000:.2f} \\\\"
            line = " & ".join(cells)
        line = line.replace("Monte Carlo p10--p90 for 2050", "10th--90th percentile of 5{,}000 Monte Carlo draws for 2050")
        out.append(line)
    (TAB / "tabR_compare.tex").write_text("\n".join(out) + "\n", encoding="utf-8")
    t = (base / "tab7_activation.tex").read_text(encoding="utf-8")
    t = t.replace("Strategy-activation results per archetype: DFSS local rank", "Strategy ranks per archetype under the primary settings: local rank")
    t = t.replace("(Table~\\ref{tab:proxies})", "(Supplement Table~S5)")
    (TAB / "tabR_activation.tex").write_text(t, encoding="utf-8")


def main():
    TAB.mkdir(parents=True, exist_ok=True)
    print("structural share in the decomposition table (%):", round(decomposition(), 1))
    without_dfss(); wave(); gap(); indicators(); carried_tables()
    print("tables written:", sorted(p.name for p in TAB.glob("*.tex")))


if __name__ == "__main__":
    main()
