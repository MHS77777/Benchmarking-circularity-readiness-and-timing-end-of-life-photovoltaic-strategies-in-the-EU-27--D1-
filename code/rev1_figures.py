"""Revision 1 figures. Reads results/ and results/rev1/, writes results/rev1/figs/*.png.

Run after rev1_run_all.py:  python rev1_figures.py
Each function returns a matplotlib figure; main() saves them.
"""
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
from rev1_common import RES, OUT

FIGS = OUT / "figs"
W = 7.2                                   # full text width of the journal template, inches
BLUE, ORANGE, GREY, DARK = "#2C6FA6", "#C8651B", "#6B6B6B", "#222222"
ARCH = {"L": ("#2C6FA6", "o", "Leaders (L)"), "EW": ("#C8651B", "s", "Early wave (EW)"), "LW": ("#6B6B6B", "^", "Late wave (LW)")}
NAMES = {"a1": "Repair and refurbishment", "a2": "Cascaded second use", "a3": "Export for second life", "a4": "Bulk recycling",
         "a5": "High-value recycling", "a6": "Formalised take-back", "a7": "Landfill or incineration"}
HORIZ = {"H1": "2026–30", "H2": "2031–40", "H3": "2041–50"}


def style():
    plt.rcParams.update({
        "font.size": 9, "axes.titlesize": 9, "axes.labelsize": 9, "legend.fontsize": 8, "xtick.labelsize": 7, "ytick.labelsize": 7,
        "axes.spines.top": False, "axes.spines.right": False, "axes.titlelocation": "left", "axes.titleweight": "regular",
        "xtick.direction": "out", "ytick.direction": "out", "legend.frameon": False, "axes.grid": False,
        "savefig.dpi": 400, "savefig.bbox": "tight", "pdf.fonttype": 42, "ps.fonttype": 42, "font.family": "DejaVu Sans"})


def fig_flow():
    """Framework flowchart (new Fig. 1)."""
    fig = plt.figure(figsize=(W, 4.9))
    ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(-1, 101); ax.set_ylim(-1, 63); ax.axis("off")

    def box(x, y, w, h, head, lines, fc, small):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.2,rounding_size=1.0", fc=fc, ec=DARK, lw=0.8))
        ax.text(x + 1.2, y + h - 1.3, head, va="top", ha="left", fontsize=9, fontweight="bold", color=DARK)
        ax.text(x + 1.2, y + h - 4.6, "\n".join(lines), va="top", ha="left", fontsize=8, color=DARK, linespacing=1.35)
        ax.text(x + 1.2, y + 1.0, small, va="bottom", ha="left", fontsize=7, color="#333333", linespacing=1.35)

    def arrow(x0, y0, x1, y1):
        ax.annotate("", xy=(x1, y1), xytext=(x0, y0), arrowprops=dict(arrowstyle="-|>", lw=0.9, color=DARK, shrinkA=0, shrinkB=0))

    for x, w, t in [(0, 23.5, "Eurostat circular-economy\nindicators: 20 series,\n27 states, 2011–2024"),
                    (25.5, 23.5, "Eurostat PV capacity\n1991–2024; PV panels\ncollected 2016–2024"),
                    (51, 23.5, "Governance indicators\nand WEEE statistics,\n2021–2024"),
                    (76.5, 23.5, "Published ranges: cost,\nrecovery, emissions,\nemployment")]:
        ax.add_patch(FancyBboxPatch((x, 52), w, 10, boxstyle="round,pad=0.2,rounding_size=1.0", fc="#F2F2F2", ec=GREY, lw=0.7))
        ax.text(x + w / 2, 57, t, va="center", ha="center", fontsize=8, color=DARK, linespacing=1.3)
    box(0, 23, 31.5, 25, "Layer A: benchmark",
        ["Membership on the indicator set", "active in each window; window", "score; mean over four windows"],
        "#DCE9F5", "Output: ranking; exit, within-set and\nentry parts of score change (4.1)\nChecks: fixed reference, windows,\nconfidence, simpler composites")
    box(34, 23, 31.5, 25, "Layer B: PV waste",
        ["Cohort model; mixture of early-", "and regular-loss Weibull curves;", "weight fitted to collection"],
        "#FBE6D4", "Output: arisings to 2050 with bands;\nonset year (4.2)\nChecks: capture paths, mass per MW,\ndeployment, onset definitions")
    box(9, 0, 47, 18.5, "Coupling: readiness gap",
        ["Gap = urgency × (1 − readiness)", "Archetypes: leaders, early wave, late wave"],
        "#E8E8E8", "Output: gap ranking with rank probabilities (4.3)\nChecks: 72 index forms; 185,000 joint draws")
    box(68, 0, 32, 48, "Layer C: strategies",
        ["Seven end-of-life strategies,", "nine criteria, three horizons,", "by archetype", "", "Criteria active by horizon;", "fuzzy weighted sum of", "institutional, cost,", "environmental and", "employment criteria"],
        "#E3F0E3", "Output: strategy by archetype and\nhorizon (4.4)\nChecks: 5,000 joint draws on\nrequirements, weights, costs and\nvalues; fuzzy TOPSIS; crisp sum")
    arrow(11.75, 51.7, 11.75, 48.5); arrow(37.25, 51.7, 44, 48.5); arrow(62.75, 51.7, 74, 48.5); arrow(88.25, 51.7, 88.25, 48.5)
    arrow(20, 22.7, 24, 19.0); arrow(46, 22.7, 42, 19.0)
    arrow(56.4, 9, 67.6, 9)
    return fig


def fig_decomposition():
    """Three-term decomposition of the 2020 -> 2023 change in window score (new Fig. 4)."""
    d = pd.read_csv(OUT / "A_N1_decomposition.csv")
    d = d[(d["from"] == 2020) & (d["to"] == 2023)].copy()
    d["total"] = d.P_t1 - d.P_t0
    d = d.sort_values("total").reset_index(drop=True)
    fig, ax = plt.subplots(figsize=(W, 5.6))
    y = np.arange(len(d))
    parts = [("exit", "Exit (indicator leaving)", "#9CC3E6", "////"), ("entry_avg", "Entry (indicators entering)", BLUE, ""), ("within_avg", "Within-set (retained indicators)", ORANGE, "")]
    pos = np.zeros(len(d)); neg = np.zeros(len(d))
    for col, lab, c, h in parts:
        v = d[col].to_numpy()
        left = np.where(v >= 0, pos, neg)
        ax.barh(y, v, left=left, color=c, hatch=h, edgecolor="white" if not h else BLUE, linewidth=0.4, height=0.72, label=lab)
        pos += np.where(v >= 0, v, 0); neg += np.where(v < 0, v, 0)
    ax.plot(d.total, y, marker="D", ms=3.2, ls="none", color=DARK, label="Total change", zorder=5)
    ax.axvline(0, color=DARK, lw=0.6)
    ax.set_yticks(y); ax.set_yticklabels([f"{g}  {int(a)}→{int(b)}" for g, a, b in zip(d.geo, d.rank_t0, d.rank_t1)])
    ax.set_xlabel("Change in window score, 2020 to 2023 window")
    st = (d.exit + d.entry_avg).abs().sum(); share = 100 * st / (st + d.within_avg.abs().sum())
    ax.set_title(f"Indicators leaving or entering the set account for {share:.0f} % of the absolute change")
    ax.set_ylabel("Member state and rank in the 2020 → 2023 windows")
    ax.legend(loc="lower right", handlelength=1.4)
    ax.margins(y=0.01); ax.set_xlim(min(neg.min(), d.total.min()) - 0.012, max(pos.max(), d.total.max()) + 0.012)
    return fig


def fig_wave():
    """EU-27 annual and cumulative arisings with the Monte Carlo band (new Fig. 6)."""
    f = pd.read_csv(RES / "B_eol_flows_long.csv")
    f = f[f.future == f.future.unique()[0]] if "flat" not in set(f.future) else f[f.future == "flat"]
    eu = f.groupby(["scenario", "year"]).eol_t.sum().unstack(0) / 1e6          # Mt per year
    band = pd.read_csv(OUT / "B_N8_eu_annual_band.csv").set_index("year") / 1e6
    yrs = np.arange(2020, 2051)
    cum = eu.cumsum()
    cum = cum - cum.loc[cum.index.min()] + eu.loc[eu.index.min()]
    off = {s: 0.0 for s in eu.columns}
    fig, axs = plt.subplots(1, 2, figsize=(W, 3.1), gridspec_kw=dict(wspace=0.28))
    sty = {"early": ("Early loss", GREY, (0, (4, 2))), "regular": ("Regular loss", GREY, (0, (1, 1.5))), "central": ("Central", BLUE, "-")}
    for ax, data, lo, hi, yl in [(axs[0], eu, band.p10_t, band.p90_t, "Annual arisings (Mt per year)"), (axs[1], cum, band.cum_p10_t, band.cum_p90_t, "Cumulative arisings (Mt)")]:
        ax.fill_between(yrs, lo.reindex(yrs), hi.reindex(yrs), color=BLUE, alpha=0.18, lw=0, label="Central, p10–p90")
        for s, (lab, c, ls) in sty.items():
            if s in data:
                ax.plot(yrs, data[s].reindex(yrs), color=c, ls=ls, lw=1.8 if s == "central" else 1.2, label=lab)
        for x0, x1, h in [(2026, 2030, "H1"), (2031, 2040, "H2"), (2041, 2050, "H3")]:
            ax.axvspan(x0 - 0.5, x1 + 0.5, ymin=0, ymax=0.035, color=DARK, alpha=0.55 if h == "H2" else 0.25, lw=0)
            ax.text((x0 + x1) / 2, ax.get_ylim()[1] * 0.0, "", fontsize=7)
        ax.set_xlim(2020, 2050.6); ax.set_ylim(0, None); ax.set_xlabel("Year"); ax.set_ylabel(yl)
    axs[0].legend(loc="upper left", handlelength=2.2)
    axs[0].set_title("Annual arisings rise through 2050")
    axs[1].set_title("Cumulative arisings")
    for ax, s in zip(axs, "ab"):
        ax.text(-0.17, 1.04, s, transform=ax.transAxes, fontsize=10, fontweight="bold")
    axs[0].text(0.0, -0.27, "Bars on the time axis: strategy horizons 2026–30, 2031–40, 2041–50", transform=axs[0].transAxes, fontsize=7, color=GREY)
    fig._cum2040 = float(cum["central"].loc[2040]) if "central" in cum else np.nan
    return fig


def fig_gap():
    """Urgency–readiness map and stability of the gap ranking (new Fig. 8)."""
    g = pd.read_csv(RES / "B_readiness_gap.csv", index_col=0)
    g["arch"] = g.archetype.str.split(":").str[0]
    cs = pd.read_csv(RES / "B_country_summary.csv", index_col=0)
    rp = pd.read_csv(OUT / "G_N13_rank_probabilities.csv", header=[0, 1], index_col=0)
    tf = pd.read_csv(OUT / "G_N12_top_frequency.csv", index_col=0)
    fig, axs = plt.subplots(1, 2, figsize=(W, 3.7), gridspec_kw=dict(wspace=0.3, width_ratios=[1.15, 1]))
    ax = axs[0]
    xx = np.linspace(0.001, 1.05, 200)
    for G in (0.2, 0.4, 0.6):
        ax.plot(xx, 1 - G / xx, color="#BBBBBB", lw=0.7, ls=":", zorder=1)
        ax.text(1.04, 1 - G / 1.04 + 0.012, f"gap {G:.1f}", fontsize=7, color=GREY, ha="right", va="bottom")
    for a, (c, m, lab) in ARCH.items():
        s = g[g.arch == a]
        ax.scatter(s.urgency, s.readiness_norm, s=18 + 4.2 * np.sqrt(cs.loc[s.index, "cum_eol_2040_kt"]), c=c, marker=m, alpha=0.8, edgecolor="white", linewidth=0.5, label=lab, zorder=3)
    off = {"EL": (6, 4), "BG": (6, -8), "CY": (-8, -12), "DE": (-6, -17), "MT": (6, -6), "PT": (-13, -7), "CZ": (7, -1), "ES": (8, 4), "SK": (7, -10), "DK": (-6, -12), "HU": (-14, 2), "RO": (-13, -3),
           "SI": (-12, 5), "IT": (-11, 5), "BE": (6, 2), "NL": (6, -1), "LU": (-17, 1), "FR": (5, -8), "AT": (-15, -8), "EE": (5, -2), "FI": (5, 4), "HR": (5, -8), "SE": (5, 3), "PL": (5, -9), "IE": (-11, -8), "LV": (-12, 3), "LT": (5, -3)}
    lw = g[g.arch == "LW"].sort_values("readiness_norm", ascending=False).index
    ys = np.linspace(0.60, 0.06, len(lw))
    for u, yl in zip(lw, ys):                                  # late-wave states sit close together: label in a column with leaders
        ax.annotate(u, (g.urgency[u], g.readiness_norm[u]), xytext=(0.155, yl), textcoords="data", fontsize=7, color=DARK, ha="right", va="center",
                    arrowprops=dict(arrowstyle="-", lw=0.4, color=GREY, shrinkA=1, shrinkB=2))
    for u in g.index.difference(lw):
        ax.annotate(u, (g.urgency[u], g.readiness_norm[u]), xytext=off.get(u, (5, 3)), textcoords="offset points", fontsize=7, color=DARK)
    ax.set_xlim(0.08, 1.06); ax.set_ylim(-0.06, 1.08)
    ax.set_xlabel("Urgency"); ax.set_ylabel("Readiness")
    ax.set_title("Urgency and readiness are weakly aligned")
    ax.legend(loc="upper left", handletextpad=0.2, borderaxespad=0.1, markerscale=0.7, bbox_to_anchor=(0.0, 1.0))
    ax = axs[1]
    top = g.sort_values("gap", ascending=False).index[:12][::-1]
    y = np.arange(len(top))
    series = [(100 * rp.loc[top, ("joint_common", "p_top3")].astype(float), "Joint draws, common", BLUE, "o"),
              (100 * rp.loc[top, ("joint_independent", "p_top3")].astype(float), "Joint draws, by state", ORANGE, "s"),
              (100 * tf.loc[top, "share_top3"].astype(float), "72 index forms", GREY, "^")]
    for v, lab, c, m in series:
        ax.plot(v.to_numpy(), y, ls="none", marker=m, ms=5, color=c, mec="white", mew=0.5, label=lab, zorder=3)
    for yy in y:
        ax.axhline(yy, color="#E5E5E5", lw=0.6, zorder=1)
    ax.set_yticks(y); ax.set_yticklabels(top); ax.set_xlim(-4, 104); ax.set_xlabel("In the top three of the gap ranking (%)")
    ax.set_title("Greece is stable; second and third are not")
    ax.legend(loc="lower right", handletextpad=0.2, borderaxespad=0.2)
    for a, s in zip(axs, "ab"):
        a.text(-0.16, 1.04, s, transform=a.transAxes, fontsize=10, fontweight="bold")
    return fig


def fig_strategy():
    """Probability that each strategy ranks first or in the top two (new Fig. 9)."""
    s = pd.read_csv(OUT / "C_N16_summary.csv")
    cols = [(h, a) for h in ("H1", "H2", "H3") for a in ("L", "EW", "LW")]
    alts = list(NAMES)
    fig, axs = plt.subplots(1, 2, figsize=(6.6, 3.2), gridspec_kw=dict(wspace=0.06))
    for ax, key, ttl in [(axs[0], "p_first", "Probability of ranking first (%)"), (axs[1], "p_top2", "Probability of ranking in the top two (%)")]:
        M = np.array([[100 * s[(s.horizon == h) & (s.archetype == a) & (s.alternative == alt)][key].iloc[0] for h, a in cols] for alt in alts])
        ax.imshow(M, cmap="Blues", vmin=0, vmax=100, aspect="auto")
        for i in range(M.shape[0]):
            for j in range(M.shape[1]):
                v = M[i, j]
                ax.text(j, i, "0" if v == 0 else ("<1" if v < 1 else f"{v:.0f}"), ha="center", va="center", fontsize=7, color="white" if v > 55 else DARK)
        ax.set_xticks(range(9)); ax.set_xticklabels([a for _, a in cols]); ax.tick_params(length=0)
        for k, h in enumerate(("H1", "H2", "H3")):
            ax.text(3 * k + 1, -0.62, HORIZ[h], ha="center", va="bottom", fontsize=7, color=DARK)
            if k:
                ax.axvline(3 * k - 0.5, color="white", lw=2.5)
        ax.set_title(ttl, pad=19, loc="center")
        for sp in ax.spines.values():
            sp.set_visible(False)
    axs[0].set_yticks(range(7)); axs[0].set_yticklabels([NAMES[a] for a in alts], fontsize=8)
    axs[1].set_yticks([])
    for a, t in zip(axs, "ab"):
        a.text(-0.04 if t == "b" else -0.6, 1.2, t, transform=a.transAxes, fontsize=10, fontweight="bold", ha="left")
    return fig


FIGURES = {"Figure_R1_flowchart": fig_flow, "Figure_R1_decomposition": fig_decomposition, "Figure_R1_wave": fig_wave,
           "Figure_R1_gap": fig_gap, "Figure_R1_strategy": fig_strategy}


def main():
    style(); FIGS.mkdir(parents=True, exist_ok=True)
    for name, fn in FIGURES.items():
        fig = fn()
        # Methods: Figure_R1_flowchart.png
        # 1. Schematic of the three layers and the coupling step, drawn from the design in Section 3; no data.
        # Methods: Figure_R1_decomposition.png
        # 1. Window scores for the 2020 and 2023 windows under the primary settings (rev1_layer_a.py, analysis N1).
        # 2. Change split into exit, within-set and entry terms, averaged over the two orders of evaluation.
        # 3. States sorted by total change; labels give the rank in each window.
        # Methods: Figure_R1_wave.png
        # 1. Annual EU-27 arisings from the cohort model under early loss, regular loss and the central mixture (submitted pipeline).
        # 2. Band: 10th to 90th percentile of 5,000 Monte Carlo draws around the central scenario (rev1_layer_b.py, analysis N8).
        # 3. Cumulative values are running sums of the annual series.
        # Methods: Figure_R1_gap.png
        # 1. Panel a: urgency and readiness of each state under the primary index (submitted pipeline); marker area from arisings to 2040.
        # 2. Panel b: share of draws or index forms in which a state is in the top three (rev1_coupling.py, analyses N12 and N13).
        # Methods: Figure_R1_strategy.png
        # 1. 5,000 joint draws over requirements, group weights, cost multipliers, criterion values and active sets (rev1_layer_c.py, analysis N16).
        # 2. Cells give the share of draws in which a strategy ranks first (a) or in the top two (b), by horizon and archetype.
        fig.savefig(FIGS / f"{name}.png")
        plt.close(fig)
        print("saved", name)


if __name__ == "__main__":
    main()
