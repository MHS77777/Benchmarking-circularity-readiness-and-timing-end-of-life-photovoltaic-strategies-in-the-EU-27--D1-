"""Revision 1, coupling: analyses N12-N14 of analysis_plan_R1.md.

N12 readiness-gap specification grid (72 specifications + three readiness variants)
N13 joint uncertainty: Layer A specification grid crossed with the Layer B Monte Carlo draws
N14 consistency of Layer A readiness with PV-specific capture and institutional capacity
Run after rev1_layer_a.py and rev1_layer_b.py.
"""
import itertools

from scipy.stats import rankdata
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score
from sklearn.preprocessing import StandardScaler

import layer_b as LB
from rev1_common import *

EU27, YEND = LB.EU27, LB.YEND
PRIMARY = "S2|ref|dimension|conf1|equal"
T = ["2012", "2016", "2020", "2023"]


def minmax(x):
    return (x - x.min()) / (x.max() - x.min())


def load():
    summ = pd.read_csv(RES / "B_country_summary.csv", index_col=0).reindex(EU27)
    gap = pd.read_csv(RES / "B_readiness_gap.csv", index_col=0).reindex(EU27)
    P = pd.read_csv(RES / "S2_dfss_scores.csv", index_col=0).reindex(EU27)
    pop = pd.read_csv(DATA / "population.csv", index_col=0).loc[2024, EU27]
    return summ, gap, P, pop


def urgency(mass, onset, w=0.5, mass_max=None, earl_max=None):
    earl = (YEND - onset) / (YEND - 2026)
    return w * mass / (mass.max() if mass_max is None else mass_max) + (1 - w) * earl / (earl.max() if earl_max is None else earl_max)


SCALE = {"minmax": minmax, "ratio_to_best": lambda p: p / p.max(), "raw_score": lambda p: p,
         "rank_percentile": lambda p: (len(p) - rank_desc(p)) / (len(p) - 1)}
AGG = {"product": lambda u, r: u * (1 - r), "arithmetic": lambda u, r: (u + 1 - r) / 2, "minimum": lambda u, r: np.minimum(u, 1 - r)}


# ---------------------------------------------------------------- N12
def n12(summ, gap, P):
    kg, kt, onset = summ.cum_eol_2040_kg_cap, summ.cum_eol_2040_kt, summ.onset_10pct
    G0 = AGG["product"](urgency(kg, onset), minmax(P["global"]))
    assert np.allclose(G0, gap.gap, atol=2e-3), "primary gap not reproduced"
    cols, meta = {}, []
    for sc, ag, w, basis in itertools.product(SCALE, AGG, [0.25, 0.5, 0.75], ["per_capita", "absolute"]):
        name = f"{sc}|{ag}|w{w}|{basis}"
        G = AGG[ag](urgency(kg if basis == "per_capita" else kt, onset, w), SCALE[sc](P["global"]))
        cols[name] = G
        n_diff = (sc != "minmax") + (ag != "product") + (w != 0.5) + (basis != "per_capita")
        r = rank_desc(G)
        meta.append({"spec": name, "scaling": sc, "aggregation": ag, "w_mass": w, "mass_basis": basis, "n_departures": n_diff,
                     "tau_vs_primary": tau(G, G0), "top5": ",".join(G.sort_values(ascending=False).index[:5]),
                     "rank_EL": r["EL"], "rank_BG": r["BG"], "rank_CY": r["CY"], "rank_DE": r["DE"]})
    G = pd.DataFrame(cols); R = G.rank(ascending=False, method="average")
    meta = pd.DataFrame(meta)
    R.to_csv(OUT / "G_N12_ranks.csv"); meta.to_csv(OUT / "G_N12_specs.csv", index=False)
    freq = pd.DataFrame({"gap_primary": G0, "rank_primary": rank_desc(G0), "share_top3": (R <= 3).mean(axis=1), "share_top5": (R <= 5).mean(axis=1),
                         "rank_min": R.min(axis=1), "rank_median": R.median(axis=1), "rank_max": R.max(axis=1)}).sort_values("rank_primary")
    freq.round(3).to_csv(OUT / "G_N12_top_frequency.csv")
    # readiness variants under the primary form
    slope = np.polyfit([2012, 2016, 2020], P[["2012", "2016", "2020"]].T.values, 1)[0]
    cap = pd.read_csv(RES / "C_country_capacity.csv", index_col=0).reindex(EU27)
    variants = {"readiness_2023_window": P["2023"],
                "readiness_projected_to_onset": (P["2020"] + slope * (onset - 2020)).clip(0, 1),
                "readiness_pv_weee_capacity": cap.mean(axis=1)}
    vrows = []
    for k, r in variants.items():
        Gv = AGG["product"](urgency(kg, onset), minmax(r))
        vrows.append({"variant": k, "tau_vs_primary": tau(Gv, G0), "top5": ",".join(Gv.sort_values(ascending=False).index[:5]),
                      "tau_readiness_vs_primary": tau(r, P["global"])})
        G[k] = Gv
    pd.DataFrame(vrows).to_csv(OUT / "G_N12_readiness_variants.csv", index=False)
    return {"n_specs": int(len(meta)), "tau_min": float(meta.tau_vs_primary.min()), "tau_median": float(meta.tau_vs_primary.median()),
            "share_top3": freq.share_top3[freq.share_top3 > 0].round(3).to_dict(),
            "share_specs_EL_first": float((R.loc["EL"] == 1).mean()),
            "share_specs_top3_is_EL_BG_CY": float(((R.loc["EL"] <= 3) & (R.loc["BG"] <= 3) & (R.loc["CY"] <= 3)).mean()),
            "one_departure": meta[meta.n_departures == 1][["spec", "tau_vs_primary", "top5"]].to_dict("records"),
            "readiness_variants": vrows}


# ---------------------------------------------------------------- N13
def rank_stats(R):
    """R: array (n, 27) of ranks (1 = largest gap)."""
    return pd.DataFrame({"p_rank1": (R == 1).mean(0), "p_top3": (R <= 3).mean(0), "p_top5": (R <= 5).mean(0),
                         "rank_p5": np.quantile(R, .05, axis=0), "rank_p50": np.quantile(R, .5, axis=0),
                         "rank_p95": np.quantile(R, .95, axis=0)}, index=EU27)


def archetypes(spec_df, onset, sub_arch):
    rows, ks = {}, {}
    for spec, d in spec_df.groupby("spec"):
        d = d.set_index("geo").reindex(EU27)
        F = d[T].copy(); F["slope"] = np.polyfit(np.arange(4), d[T].T.values, 1)[0]
        Z = StandardScaler().fit_transform(F.values)
        sil = {k: silhouette_score(Z, KMeans(k, n_init=50, random_state=0).fit_predict(Z)) for k in range(2, 7)}
        k = max(sil, key=sil.get)
        lab = pd.Series(KMeans(k, n_init=50, random_state=0).fit_predict(Z), index=EU27)
        lead = d["global"].groupby(lab).mean().idxmax()
        isL = lab == lead
        med = onset[~isL].median()
        rows[spec] = pd.Series(np.where(isL, "L", np.where(onset <= med, "EW", "LW")), index=EU27); ks[spec] = int(k)
    A = pd.DataFrame(rows)
    assert (A[PRIMARY] == sub_arch).all(), "submitted archetypes not reproduced"
    return A, ks


def n13(summ, gap, P, pop):
    spec_df = pd.read_csv(OUT / "A_spec_scores.csv")
    RD = spec_df.pivot(index="spec", columns="geo", values="global")[EU27]
    RD = RD.sub(RD.min(axis=1), axis=0).div(RD.max(axis=1) - RD.min(axis=1), axis=0)          # min-max within each specification
    assert np.allclose(RD.loc[PRIMARY].values, minmax(P["global"]).values)
    kg, onset = summ.cum_eol_2040_kg_cap, summ.onset_10pct
    earl_max = ((YEND - onset) / (YEND - 2026)).max()
    u0 = urgency(kg, onset).values
    out, tabs = {}, {}
    for tag in ["common", "independent"]:
        Z = np.load(OUT / f"B_N8_draws_{tag}.npz")
        kg_d = Z["cum2040"] / pop.values[None, :] * 1e3
        earl_d = (YEND - Z["onset"]) / (YEND - 2026)
        U = 0.5 * kg_d / kg.max() + 0.5 * earl_d / earl_max                                     # normalised by the central maxima
        Rb = rankdata(-(U * (1 - RD.loc[PRIMARY].values[None, :])), axis=1, method="average")
        tabs[f"layerB_{tag}"] = rank_stats(Rb)
        Rj = np.concatenate([rankdata(-(U * (1 - RD.loc[s].values[None, :])), axis=1, method="average") for s in RD.index])
        tabs[f"joint_{tag}"] = rank_stats(Rj)
        top3 = lambda R: float(((R[:, EU27.index("EL")] <= 3) & (R[:, EU27.index("BG")] <= 3) & (R[:, EU27.index("CY")] <= 3)).mean())
        out[f"p_top3_is_EL_BG_CY_layerB_{tag}"] = top3(Rb); out[f"p_top3_is_EL_BG_CY_joint_{tag}"] = top3(Rj)
        out[f"p_exact_order_EL_BG_CY_joint_{tag}"] = float(((Rj[:, EU27.index("EL")] == 1) & (Rj[:, EU27.index("BG")] == 2) & (Rj[:, EU27.index("CY")] == 3)).mean())
        out[f"n_joint_draws_{tag}"] = int(len(Rj)); out[f"n_joint_draws_EL_not_first_{tag}"] = int((Rj[:, EU27.index("EL")] != 1).sum())
        out[f"n_layerB_draws_EL_not_first_{tag}"] = int((Rb[:, EU27.index("EL")] != 1).sum())
    Ra = rankdata(-(u0[None, :] * (1 - RD.values)), axis=1, method="average")
    tabs["layerA_only"] = rank_stats(Ra)
    big = pd.concat(tabs, axis=1).round(3)
    big.insert(0, "rank_submitted", rank_desc(gap.gap).astype(int))
    big.sort_values("rank_submitted").to_csv(OUT / "G_N13_rank_probabilities.csv")
    j = tabs["joint_common"]
    out["joint_common"] = j[j.p_top5 > 0.01].sort_values("p_top3", ascending=False).round(3).to_dict("index")
    out["layerB_common_p_top3"] = tabs["layerB_common"].p_top3[tabs["layerB_common"].p_top3 > 0].round(3).to_dict()
    out["layerA_only_p_top3"] = tabs["layerA_only"].p_top3[tabs["layerA_only"].p_top3 > 0].round(3).to_dict()
    # archetypes
    sub_arch = gap.archetype.str.split(":").str[0]
    A, ks = archetypes(spec_df, onset, sub_arch)
    keep = A.eq(sub_arch, axis=0).mean(axis=1)
    arch = pd.DataFrame({"submitted": sub_arch, "share_same": keep, "share_L": (A == "L").mean(axis=1),
                         "share_EW": (A == "EW").mean(axis=1), "share_LW": (A == "LW").mean(axis=1), "onset": onset})
    # exploratory addition (not in the analysis plan; see deviations_log.md, entry 1): the same shares restricted to
    # the specifications in which the silhouette criterion selects k = 2, as in the submitted solution
    k2 = [s for s, k in ks.items() if k == 2]
    arch["share_same_k2_only"] = A[k2].eq(sub_arch, axis=0).mean(axis=1); arch["share_L_k2_only"] = (A[k2] == "L").mean(axis=1)
    arch.round(3).to_csv(OUT / "G_N13_archetype_stability.csv")
    med = onset[sub_arch != "L"].median()
    shift = {}
    for d in (-1, 0, 1):
        a = pd.Series(np.where(sub_arch == "L", "L", np.where(onset <= med + d, "EW", "LW")), index=EU27)
        shift[f"threshold_{int(med + d)}"] = {"n_EW": int((a == "EW").sum()), "n_LW": int((a == "LW").sum()),
                                              "switch": sorted(a.index[a != sub_arch])}
    out["archetypes"] = {"k_chosen": pd.Series(ks).value_counts().to_dict(), "mean_share_same": float(keep.mean()),
                         "states_below_0.8": keep[keep < 0.8].round(2).to_dict(),
                         "exploratory_k2_only": {"n_specs": len(k2), "mean_share_same": float(arch.share_same_k2_only.mean()),
                                                 "states_below_0.8": arch.share_same_k2_only[arch.share_same_k2_only < 0.8].round(2).to_dict(),
                                                 "leader_membership_share": arch.share_L_k2_only[arch.share_L_k2_only > 0].round(2).to_dict()},
                         "leader_membership_share": arch.share_L[arch.share_L > 0].round(2).to_dict(),
                         "median_onset_split": float(med), "threshold_shift": shift}
    return out


# ---------------------------------------------------------------- N14
def n14(P):
    raw = pd.read_csv(RES / "C_proxies_raw.csv", index_col=0).reindex(EU27)
    N = pd.read_csv(RES / "C_proxies_norm.csv", index_col=0).reindex(EU27)
    cap = pd.read_csv(RES / "C_country_capacity.csv", index_col=0).reindex(EU27)
    nonshared = pd.concat([N[["WEEE_COLRATE", "WGI_RQ"]].mean(axis=1), N[["WGI_RL", "PV_CAPTURE"]].mean(axis=1),
                           N[["WEEE_HH_KGCAP"]].mean(axis=1)], axis=1).mean(axis=1)
    g = P["global"]
    return {"spearman_readiness_vs_pv_capture": rho_s(g, raw.PV_CAPTURE), "n_pv_capture": int(raw.PV_CAPTURE.notna().sum()),
            "spearman_readiness_vs_capacity_all_proxies": rho_s(g, cap.mean(axis=1)),
            "spearman_readiness_vs_capacity_nonshared_proxies": rho_s(g, nonshared),
            "removed_proxies": ["CE_EMP", "CE_INV", "MW_RECYCLING", "WEEE_RCYRATE"]}


def main():
    summ, gap, P, pop = load()
    summary = {"N12": n12(summ, gap, P), "N13": n13(summ, gap, P, pop), "N14": n14(P)}
    save_json(summary, "G_summary_rev1.json")
    print(json.dumps(summary, indent=1, default=float)[:6000])


if __name__ == "__main__":
    main()
