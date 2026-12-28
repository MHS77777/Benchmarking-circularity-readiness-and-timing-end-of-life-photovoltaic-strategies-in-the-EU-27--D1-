"""Formats the Supplement of the revised article from the Revision 1 result files.

Run after rev1_run_all.py, rev1_figures.py and rev1_tables.py:  python rev1_supplement.py
Always writes results/rev1/figs/Figure_S_residuals.png (Supplement Figure S6). The other functions build the
Supplement's tables (fit by year and by state, criterion values, worked example) and place them, with the text of
results/rev1/RESULTS_R1.md, in the LaTeX source of the Supplement. That source is kept with the manuscript, beside
the repository; when it is absent only the figure is written.
"""
import re
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from rev1_common import RES, OUT
import rev1_layer_c as C
import rev1_figures as RF

MS = RES.parent.parent / "manuscript"
SUB = RES.parent.parent / "submitted_source_unpacked"      # optional copy of the submitted supplement


def esc(s):
    s = s.replace("\\", "").replace("&", r"\&").replace("%", r"\%").replace("_", r"\_").replace("#", r"\#")
    s = re.sub(r"\*\*(.+?)\*\*", r"\\textbf{\1}", s)
    s = re.sub(r"`(.+?)`", r"\\texttt{\1}", s)
    for a, b in [("→", r"$\to$"), ("×", r"$\times$"), ("≥", r"$\geq$"), ("τ", r"$\tau$"), ("π", r"$\pi$"), ("η", r"$\eta$"), ("α", r"$\alpha$"), ("ρ", r"$\rho$"), ("κ", r"$\kappa$"), (">", r"$>$"), ("<", r"$<$")]:
        s = s.replace(a, b)
    return s


def float_table(tex, label):
    """A table written for the article class file -> one that compiles in the plain article class, with an S-label."""
    tex = re.sub(r"\\begin\{table\*?\}\[pos=t\]", r"\\begin{table}[H]", tex).replace(r"\end{table*}", r"\end{table}")
    tex = re.sub(r"\\caption\{", lambda m: r"\caption*{\textbf{Table " + label + ".} ", tex, count=1)
    tex = re.sub(r"\\label\{[^}]*\}", "", tex)
    tex = tex.replace(r"\citet{markert2020}", "Markert et al. (2020)")
    return tex.replace(r"Table~\ref{tab:proxies}", "Table S5").replace(r"Eq.~\eqref{eq:decomp}", "Eq. (3) of the article").replace(r"Eq.~\eqref{eq:fuzz}", "Eq. (1) of the article")


def results_sections():
    out, cur = {}, None
    for line in (OUT / "RESULTS_R1.md").read_text(encoding="utf-8").splitlines():
        if line.startswith("## "):
            cur = line[3:].strip(); out[cur] = []
        elif line.startswith("- ") and cur:
            out[cur].append(esc(line[2:]))
    return {k: "\\begin{itemize}\\setlength{\\itemsep}{2pt}\n" + "\n".join(r"\item " + b for b in v) + "\n\\end{itemize}\n" for k, v in out.items() if v}


def fit_tables():
    f = pd.read_csv(OUT / "B_N6_fit_sample.csv")
    f = f[f.in_fit.astype(bool)] if f.in_fit.dtype != bool else f[f.in_fit]
    piv = f.pivot(index="geo", columns="year", values="collected_t").sort_index()
    rows = [u + " & " + " & ".join("" if pd.isna(v) else f"{v:,.0f}".replace(",", r"\,") for v in piv.loc[u]) + f" & {int(piv.loc[u].notna().sum())} \\\\" for u in piv.index]
    t1 = (r"\begin{table}[H]\centering\footnotesize\caption*{\textbf{Table S1.} Fit sample of the mixture weight: PV panels separately collected (tonnes) in the " + str(len(f)) +
          r" country-years above 100\,t that enter the fit, by member state and reference year (Eurostat; ten-category scope to 2018, open scope from 2019). Hungary 2018 (2\,289\,t) is excluded.}" + "\n" +
          r"\begin{tabular}{@{}l" + "r" * len(piv.columns) + r"r@{}}\toprule MS & " + " & ".join(str(c) for c in piv.columns) + r" & $n$ \\ \midrule" + "\n" + "\n".join(rows) + "\n" + r"\bottomrule\end{tabular}\end{table}" + "\n")
    c = pd.read_csv(OUT / "B_N6_fit_by_country.csv")
    cols = [k for k in c.columns]
    head = " & ".join(esc(k) for k in cols)
    body = "\n".join(" & ".join(("" if pd.isna(v) else (f"{v:.2f}" if isinstance(v, float) else str(v))) for v in r) + r" \\" for r in c.itertuples(index=False))
    t2 = (r"\begin{table}[H]\centering\scriptsize\caption*{\textbf{Table S2.} Fit statistics of the central model by member state (columns as written by \texttt{rev1\_layer\_b.py}; residuals are log collected minus log modelled).}" + "\n" +
          r"\begin{adjustbox}{max width=\linewidth}\begin{tabular}{@{}l" + "r" * (len(cols) - 1) + r"@{}}\toprule " + head + r" \\ \midrule" + "\n" + body + "\n" + r"\bottomrule\end{tabular}\end{adjustbox}\end{table}" + "\n")
    return t1, t2


def residual_figure():
    f = pd.read_csv(OUT / "B_N6_fit_sample.csv")
    f = f[f.in_fit.astype(bool)]
    RF.style()
    fig, ax = plt.subplots(figsize=(5.2, 3.0))
    rng = np.random.default_rng(1)
    for sc, c, m in zip(sorted(f.scope.unique()), [RF.ORANGE, RF.BLUE], ["s", "o"]):
        d = f[f.scope == sc]
        ax.plot(d.year + rng.uniform(-0.15, 0.15, len(d)), d.log_residual, ls="none", marker=m, ms=4, color=c, alpha=0.75, mec="white", mew=0.4, label=f"{sc} (n = {len(d)})")
    med = f.groupby("year").log_residual.median()
    ax.plot(med.index, med.values, color=RF.DARK, lw=1.2, marker="_", ms=10, label="Median by year")
    ax.axhline(0, color=RF.GREY, lw=0.6)
    ax.set_xlabel("Reference year"); ax.set_ylabel("log(collected) − log(central model)")
    ax.set_title("Residuals of the central model"); ax.legend(loc="lower right")
    # Methods: Figure_S_residuals.png
    # 1. The 71 country-years in the fit sample of the mixture weight (rev1_layer_b.py, analysis N6).
    # 2. Residual: natural log of collected tonnes minus log of central-scenario arisings; points jittered in x.
    # 3. Line: median residual by reference year; colours and markers distinguish the two reporting scopes.
    fig.savefig(RF.FIGS / "Figure_S_residuals.png"); plt.close(fig)


def layer_c_tables():
    arch, K, kap, mag, inv, cost, gw = C.base_setup()
    one = lambda x: (f"{x:.0f}" if abs(x) >= 100 else f"{x:.1f}" if abs(x) >= 10 else f"{x:.2f}").replace("-", "$-$")
    tf = lambda v: " / ".join(one(x) for x in v)
    # criterion values C5-C9 by horizon (EW cost multiplier 1.00)
    t = [r"\begin{table}[H]\centering\scriptsize\caption*{\textbf{Table S4.} Literature-derived criterion values used in Layer C: triangular fuzzy numbers (lower / modal / upper) for $C_5$ net cost (EUR/t, before the archetype multiplier), $C_6$ material recovery, $C_7$ avoided greenhouse-gas emissions, $C_8$ critical-raw-material recovery and $C_9$ employment, by strategy and horizon, in the units of \texttt{code/layer\_c.py}.}",
         r"\begin{adjustbox}{max width=\linewidth}\begin{tabular}{@{}ll" + "c" * 5 + r"@{}}\toprule Horizon & Strategy & $C_5$ & $C_6$ & $C_7$ & $C_8$ & $C_9$ \\ \midrule"]
    for h in C.HOR:
        L = C.lit_block(h, 1.0)                                    # (5, 7, 3)
        for ai, a in enumerate(C.ALTS):
            t.append((RF.HORIZ[h].replace("–", "--") if ai == 0 else "") + f" & $a_{ai + 1}$ {RF.NAMES[a]} & " + " & ".join(tf(L[ci, ai]) for ci in range(5)) + r" \\")
        t.append(r"\midrule" if h != C.HOR[-1] else "")
    t.append(r"\bottomrule\end{tabular}\end{adjustbox}\end{table}")
    crit = "\n".join(t) + "\n"
    # worked cell: early-wave archetype, 2026-30
    g, h = "EW", "H1"
    D = C.matrix(h, g, kap, mag, inv, cost); act = C.A_T0[h]; w = C.group_weights(act, gw)
    S, N = C.score(D, act, w); G = C.gmean(S)
    show = [0, 2, 4]
    r = [r"\begin{table}[H]\centering\scriptsize\caption*{\textbf{Table S7.} Worked example of Layer C for one cell (early-wave archetype, 2026--30; eight criteria active, $C_8$ inactive). For three strategies: value of each criterion as a triangular fuzzy number (lower / modal / upper; $C_1$--$C_4$ are feasibilities $f=1-\rho(1-\kappa)$ evaluated at $\kappa\pm$ one standard deviation), the normalised modal value, and the weight. The fuzzy score is the weighted sum of the normalised values and the rank follows its graded mean $(l+4m+u)/6$.}",
         r"\begin{adjustbox}{max width=\linewidth}\begin{tabular}{@{}lc" + "cc" * len(show) + r"@{}}\toprule & & " + " & ".join(r"\multicolumn{2}{c}{$a_" + str(i + 1) + "$ " + RF.NAMES[C.ALTS[i]] + "}" for i in show) + r" \\",
         r"Criterion & Weight & " + " & ".join("Value & Norm." for _ in show) + r" \\ \midrule"]
    for k, ci in enumerate(act):
        r.append(f"$C_{ci + 1}$ & {w[ci]:.3f} & " + " & ".join(f"{tf(D[ci, i])} & {N[k, i, 1]:.2f}" for i in show) + r" \\")
    r.append(r"\midrule Fuzzy score & & " + " & ".join(r"\multicolumn{2}{c}{" + tf(S[i]) + "}" for i in show) + r" \\")
    order = (-G).argsort().argsort() + 1
    r.append(r"Graded mean (rank of 7) & & " + " & ".join(r"\multicolumn{2}{c}{" + f"{G[i]:.3f} ({order[i]})" + "}" for i in show) + r" \\")
    r.append(r"\bottomrule\end{tabular}\end{adjustbox}\end{table}")
    return crit, "\n".join(r) + "\n"


def main():
    if not (MS / "supplement.tex").exists() and not (MS / "supplement_submitted.tex").exists():
        RF.FIGS.mkdir(parents=True, exist_ok=True)
        residual_figure()
        print("Figure_S_residuals.png written; the LaTeX source of the Supplement is not beside the repository, so the Supplement was not rebuilt")
        return
    src = MS / "supplement_submitted.tex"
    if not src.exists():
        src.write_text((MS / "supplement.tex").read_text(encoding="utf-8"), encoding="utf-8")     # keep the submitted version once
    s = src.read_text(encoding="utf-8")
    old = r"Full pipeline: \texttt{python3 build\_panel.py \&\& python3 layer\_a.py \&\& python3 layer\_b.py \&\& python3 layer\_c.py}. Python 3.12, pandas 3.0, scikit-learn 1.8, scipy 1.17."
    assert old in s, "code paragraph of the submitted Supplement not found"
    s = s.replace(old, r"Full pipeline: \texttt{bash reproduce.sh}, which runs every script in order from the frozen data and checks the summary values of the revision against the reference run. "
                       r"Verified with Python 3.13, NumPy 2.5, pandas 3.0, SciPy 1.18 and scikit-learn 1.9 (exact versions in \texttt{requirements-lock.txt}).")
    s = s.replace(r"\usepackage{amsmath,amssymb,amsthm,booktabs,graphicx,longtable,url,hyperref,caption,float}",
                  r"\usepackage[utf8]{inputenc}\usepackage[T1]{fontenc}\usepackage{amsmath,amssymb,amsthm,booktabs,graphicx,longtable,url,hyperref,caption,float,adjustbox,array,textcomp}" + "\n" + r"\DeclareUnicodeCharacter{2212}{\ensuremath{-}}")
    s = re.sub(r"\\title\{.*?\n", lambda m: r"\title{Supplementary material for\\ \emph{Will Europe's circular economy be ready for its solar waste wave? Benchmarking circularity readiness and timing end-of-life photovoltaic strategies in the EU-27 with dynamic fuzzy soft sets}}" + "\n", s, count=1, flags=re.S)
    s = re.sub(r"\\author\{.*?\n", lambda m: r"\author{Muhammad Haris Saeed, Muhammad Saeed, Sadaf Ul Hassan, Muhammad Salman Habib,\\ Mehran Ullah, Zeshan Aslam Khan}" + "\n", s, count=1)
    s = s.replace("Monte Carlo: 600 draws.", "Monte Carlo: 5{,}000 draws (design in Section S4.2).")
    s = s.replace(r"c_{t,e}", r"\gamma_{t,e}").replace(r"c\equiv1", r"\gamma\equiv1")
    R = results_sections(); t1, t2 = fit_tables(); residual_figure(); crit, worked = layer_c_tables()
    import shutil
    shutil.copy(RF.FIGS / "Figure_S_residuals.png", MS / "figs" / "Figure_S_residuals.png")
    tabs = MS / "tables"
    dec = float_table((OUT / "tables" / "tabS_decomposition_full.tex").read_text(encoding="utf-8"), "S3")
    prox = float_table((tabs / "tab11_proxies.tex").read_text(encoding="utf-8"), "S5")
    costt = float_table((tabs / "tab9_cost.tex").read_text(encoding="utf-8"), "S6")
    search = (tabs / "tabS_search.tex").read_text(encoding="utf-8") if (tabs / "tabS_search.tex").exists() else ""
    fig = lambda f, cap: r"\begin{figure}[H]\centering\includegraphics[width=0.9\textwidth]{figs/" + f + r"}" + "\n" + r"\caption*{" + cap + r"}\end{figure}" + "\n"
    new = [r"\section*{S1.2 Further supplementary figures}",
           fig("Figure_1.png", "Figure S3. (a) Number of EU-27 member states reporting each indicator in each window and (b) membership of the availability-driven (S1) and framework-faithful (S2) active sets (Fig.~1 of the first submission)."),
           fig("Figure_4.png", "Figure S4. Global rank of each member state under the DFSS and the four simpler aggregations (Scenario S2)."),
           fig("Figure_5.png", "Figure S5. Trajectory clusters: (a) first two principal components of the window scores and slope; (b) score trajectories by cluster."),
           fig("Figure_S_residuals.png", "Figure S6. Residuals of the central model for the 71 country-years of the fit sample, by reference year and reporting scope."),
           r"\section*{S4. Robustness analyses added in revision}",
           r"The analyses below were specified in an analysis plan whose SHA-256 hash was recorded before the code was run (\texttt{analysis\_plan\_R1.md} in the repository); the text of each item is written by \texttt{code/rev1\_report.py} from the result files, and departures from the plan are in \texttt{deviations\_log.md}. Codes N1--N18 are those of the plan.",
           r"\subsection*{S4.1 Layer A}", R.get("Layer A", ""), dec,
           r"\subsection*{S4.2 Layer B}", R.get("Layer B", ""), t1, t2,
           r"\paragraph{Monte Carlo design.} 5{,}000 draws with a fixed seed. In each draw the mixture weight is taken from its bootstrap distribution (2{,}000 country-cluster resamples) and the mixture is applied; the lifetime scale is drawn from Tri(25, 30, 35) years, each shape parameter from a triangular distribution within $\pm20\,\%$ of its nominal value (an assumption), and the mass multiplier from Tri(0.85, 1, 1.15). Parameters are common to all member states within a draw; in the variant they are drawn independently by state. This design replaces that of the first submission, in which each of 600 draws used either the early-loss or the regular-loss shape.",
           r"\subsection*{S4.3 Coupling}", R.get("Coupling", ""),
           r"\subsection*{S4.4 Layer C}", R.get("Layer C", ""),
           r"\section*{S5. Additional tables for Layer C}", crit, prox, costt, worked,
           r"\section*{S6. Literature search protocol}",
           r"Database: OpenAlex, title and abstract search, relevance order. Dates: 15 December 2026 (Q1 to Q3) and 16 December 2026 (Q4 and Q5). Up to twenty highest-ranked records per query (fifty for Q4 and Q5) were screened by title and, where OpenAlex holds one, abstract. The record lists of the October 2026 search reported in the first submission were not saved; this re-run replaces them, and the records are archived in the repository (\texttt{literature/}).",
           search]
    s = s.replace(r"\end{document}", "\n".join(new) + "\n\\end{document}")
    s = s.replace(r"\subsection*{S2.5 Code}", r"\subsection*{S2.5 Code}" + "\n" + r"Revision analyses: \texttt{rev1\_layer\_a.py}, \texttt{rev1\_layer\_b.py}, \texttt{rev1\_coupling.py}, \texttt{rev1\_layer\_c.py} (run by \texttt{rev1\_run\_all.py} and checked by \texttt{rev1\_verify.py}), \texttt{rev1\_figures.py}, \texttt{rev1\_tables.py} and \texttt{rev1\_supplement.py}. ")
    s = s.replace(r"\begin{document}", r"\begin{document}\sloppy", 1)
    (MS / "supplement.tex").write_text(s, encoding="utf-8")
    print("supplement written:", len(s.split()), "tokens;", "sections:", [k for k in R])


if __name__ == "__main__":
    main()
