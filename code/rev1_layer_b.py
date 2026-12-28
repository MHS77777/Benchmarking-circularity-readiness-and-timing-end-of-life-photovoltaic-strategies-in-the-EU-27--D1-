"""Revision 1, Layer B: analyses N6-N10 of analysis_plan_R1.md.

N6 estimate, interval and fit of the mixture weight      N9  mass-per-MW anchors
N7 collection-ramp scenarios                             N10 deployment paths and onset definitions
N8 redesigned Monte Carlo (pi drawn from its bootstrap distribution, mixture in every draw)
"""
import layer_b as LB
from rev1_common import *

EU27, YEARS, YEND = LB.EU27, LB.YEARS, LB.YEND
GRID = np.linspace(0, 1, 201)
N_BOOT, N_MC = 2000, 5000
A_E, A_R, ETA = LB.ALPHA["early"], LB.ALPHA["regular"], LB.ETA


# ------------------------------------------------------------------ helpers
def sse_curve(d, space="log", col="collected_t"):
    y, e, r = d[col].values, d.early_t.values, d.regular_t.values
    model = GRID[:, None] * e[None, :] + (1 - GRID[:, None]) * r[None, :]
    if space == "log":
        return ((np.log(y)[None, :] - np.log(model)) ** 2).sum(axis=1)
    return ((y[None, :] - model) ** 2).sum(axis=1)


def fit_pi(d, **kw):
    return float(GRID[int(np.argmin(sse_curve(d, **kw)))])


def sample(v, thr=100, drop_hu=True):
    m = v.collected_t > thr
    if drop_hu:
        m &= ~((v.geo == "HU") & (v.year == 2018))
    return v[m]


def gof(obs, model):
    res = np.log(obs) - np.log(model)
    ape = np.abs(model - obs) / obs
    return {"n": int(len(obs)), "rmse_log": float(np.sqrt((res ** 2).mean())), "mae_log": float(np.abs(res).mean()),
            "bias_log": float(res.mean()), "mape": float(ape.mean()), "median_ape": float(np.median(ape)),
            "within_factor_2": float((np.abs(res) <= np.log(2)).mean()), "within_factor_3": float((np.abs(res) <= np.log(3)).mean())}


def kernel(alpha, eta, n=len(YEARS)):
    """Lower-triangular matrix K with K[j, i] = share of cohort i retiring in year j (same convention as LB.eol_flows)."""
    ages = np.arange(n)
    dF = LB.weibull_cdf(ages + 0.5, alpha, eta) - LB.weibull_cdf(ages - 0.5, alpha, eta)
    dF[0] = LB.weibull_cdf(0.5, alpha, eta)
    idx = ages[:, None] - ages[None, :]
    return np.where(idx >= 0, dF[np.clip(idx, 0, n - 1)], 0.0)


def mix_flows(M, pi, a_e=A_E, a_r=A_R, eta=ETA):
    """Central-scenario flows (years x states) for cohort masses M (numpy array)."""
    return pi * (kernel(a_e, eta) @ M) + (1 - pi) * (kernel(a_r, eta) @ M)


def timing(F_stock, share):
    """First year in which cumulative arisings of the 2024 stock reach `share` of their total to 2050."""
    c = np.cumsum(F_stock, axis=0); c = c / c[-1]
    return YEARS[np.argmax(c >= share, axis=0)]


def tri_q(lo, mode, hi, q):
    fc = (mode - lo) / (hi - lo)
    return lo + np.sqrt(q * (hi - lo) * (mode - lo)) if q < fc else hi - np.sqrt((1 - q) * (hi - lo) * (hi - mode))


# ---------------------------------------------------------------- N6
def n6(v, pi_hat):
    fit = sample(v)
    assert len(fit) == 71 and abs(fit_pi(fit) - pi_hat) < 1e-12
    countries = sorted(fit.geo.unique())
    curves = np.array([sse_curve(fit[fit.geo == g]) for g in countries])
    r = rng(6)
    boot = np.array([GRID[np.argmin(curves[r.integers(0, len(countries), len(countries))].sum(axis=0))] for _ in range(N_BOOT)])
    pd.DataFrame({"pi": boot}).to_csv(OUT / "B_N6_pi_bootstrap.csv", index=False)
    loco = {g: float(GRID[np.argmin(curves.sum(axis=0) - curves[i])]) for i, g in enumerate(countries)}
    central = pi_hat * fit.early_t + (1 - pi_hat) * fit.regular_t
    out = {"pi_hat": pi_hat, "n_obs": int(len(fit)), "n_countries": len(countries),
           "bootstrap": {"n": N_BOOT, "ci95": [float(np.quantile(boot, .025)), float(np.quantile(boot, .975))],
                         "p10_p90": [float(np.quantile(boot, .10)), float(np.quantile(boot, .90))],
                         "mean": float(boot.mean()), "sd": float(boot.std(ddof=1))},
           "leave_one_country_out": {"min": min(loco.values()), "max": max(loco.values()), "by_country": loco},
           "gof": {"central": gof(fit.collected_t.values, central.values), "early": gof(fit.collected_t.values, fit.early_t.values),
                   "regular": gof(fit.collected_t.values, fit.regular_t.values)}}
    old, new = fit[fit.year <= 2018], fit[fit.year >= 2019]
    out["gof_by_scope"] = {"2016-2018": gof(old.collected_t.values, central[old.index].values),
                           "2019-2024": gof(new.collected_t.values, central[new.index].values)}
    rows = []
    for g in countries:
        d = fit[fit.geo == g]
        rows.append({"geo": g, **gof(d.collected_t.values, central[d.index].values),
                     "pi_country": fit_pi(d) if len(d) >= 3 else np.nan,
                     "median_ratio_collected_to_central": float((d.collected_t / central[d.index]).median())})
    pd.DataFrame(rows).to_csv(OUT / "B_N6_fit_by_country.csv", index=False)
    five = fit.geo.value_counts(); five = list(five[five >= 5].index)
    out["variants"] = {
        "submitted": pi_hat,
        "hungary_2018_included": fit_pi(sample(v, drop_hu=False)),
        "threshold_50t": fit_pi(sample(v, thr=50)), "threshold_500t": fit_pi(sample(v, thr=500)),
        "least_squares_in_tonnes": fit_pi(fit, space="level"),
        "scope_2016_2018_only": fit_pi(old), "scope_2019_2024_only": fit_pi(new),
        "poland_excluded": fit_pi(fit[fit.geo != "PL"]),
        "countries_with_5plus_years": fit_pi(fit[fit.geo.isin(five)]), "countries_5plus": sorted(five)}
    tab = v.assign(in_fit=v.index.isin(fit.index), central_t=pi_hat * v.early_t + (1 - pi_hat) * v.regular_t)
    tab["log_residual"] = np.log(tab.collected_t) - np.log(tab.central_t)
    tab[["geo", "year", "scope", "collected_t", "early_t", "regular_t", "central_t", "log_residual", "in_fit"]] \
        .sort_values(["geo", "year"]).to_csv(OUT / "B_N6_fit_sample.csv", index=False)
    return out, boot


# ---------------------------------------------------------------- N7
def n7(v, pi_hat):
    fit = sample(v).copy()
    yrs = fit.year.values.astype(float)
    paths = {"a_constant_0.65": np.full(len(fit), 0.65), "b_linear_0.40_to_0.80": 0.40 + 0.40 * (yrs - 2016) / 8,
             "c_linear_0.50_to_1.00": 0.50 + 0.50 * (yrs - 2016) / 8}
    out = {"submitted_no_adjustment": pi_hat}
    for k, c in paths.items():
        out[k] = fit_pi(fit.assign(adj=fit.collected_t / c), col="adj")
    # free logistic ramp: collected = c(y) * [pi*early + (1-pi)*regular]
    P, Y0, S = np.arange(0, 1.0001, 0.01), np.arange(2005, 2030.01, 0.5), np.arange(1, 10.01, 0.5)
    logm = np.log(P[:, None] * fit.early_t.values[None, :] + (1 - P[:, None]) * fit.regular_t.values[None, :])
    logc = -np.log1p(np.exp(-(yrs[None, None, :] - Y0[:, None, None]) / S[None, :, None]))
    sse = ((np.log(fit.collected_t.values)[None, None, None, :] - logc[None] - logm[:, None, None, :]) ** 2).sum(axis=-1)
    i, j, k = np.unravel_index(np.argmin(sse), sse.shape)
    near = sse <= 1.05 * sse.min()
    out["free_logistic"] = {"pi": float(P[i]), "y0": float(Y0[j]), "s": float(S[k]), "sse_min": float(sse.min()),
                            "sse_no_ramp_at_pi_hat": float(sse_curve(fit)[int(round(pi_hat * 200))]),
                            "pi_range_within_5pct_of_min_sse": [float(P[near.any(axis=(1, 2))].min()), float(P[near.any(axis=(1, 2))].max())],
                            "capture_2016_2024_at_optimum": [float(1 / (1 + np.exp(-(y - Y0[j]) / S[k]))) for y in (2016, 2024)]}
    return out


# ---------------------------------------------------------------- N8
def n8(add, pop, pi_hat, boot, independent=False, offset=8):
    r = rng(offset + (100 if independent else 0))
    Mf, Ms = LB.cohort_masses(add, "flat")[EU27].values, LB.cohort_masses(add, "stock_only")[EU27].values
    i30, i40 = int(np.where(YEARS == 2030)[0][0]), int(np.where(YEARS == 2040)[0][0])
    nC = len(EU27)
    res = {k: np.zeros((N_MC, nC)) for k in ["cum2030", "cum2040", "cum2050", "onset", "mid"]}
    eu_annual = np.zeros((N_MC, len(YEARS)))
    size = nC if independent else 1
    for b in range(N_MC):
        pi = r.choice(boot, size); eta = r.triangular(25, 30, 35, size); mf = r.triangular(0.85, 1.0, 1.15, size)
        ae = r.triangular(0.8 * A_E, A_E, 1.2 * A_E, size); ar = r.triangular(0.8 * A_R, A_R, 1.2 * A_R, size)
        if independent:
            F = np.column_stack([mf[c] * mix_flows(Mf[:, [c]], pi[c], ae[c], ar[c], eta[c])[:, 0] for c in range(nC)])
            Fs = np.column_stack([mix_flows(Ms[:, [c]], pi[c], ae[c], ar[c], eta[c])[:, 0] for c in range(nC)])
        else:
            F = mf[0] * mix_flows(Mf, pi[0], ae[0], ar[0], eta[0]); Fs = mix_flows(Ms, pi[0], ae[0], ar[0], eta[0])
        res["cum2030"][b], res["cum2040"][b], res["cum2050"][b] = F[:i30 + 1].sum(0), F[:i40 + 1].sum(0), F.sum(0)
        res["onset"][b], res["mid"][b] = timing(Fs, 0.10), timing(Fs, 0.50)
        eu_annual[b] = F.sum(axis=1)
    tag = "independent" if independent else "common"
    np.savez_compressed(OUT / f"B_N8_draws_{tag}.npz", geo=np.array(EU27), years=YEARS, eu_annual=eu_annual, **res)
    q = lambda x, p: float(np.quantile(x, p))
    eu = {y: {"p2.5": q(res[k].sum(1), .025) / 1e6, "p10": q(res[k].sum(1), .10) / 1e6, "p50": q(res[k].sum(1), .50) / 1e6,
              "p90": q(res[k].sum(1), .90) / 1e6, "p97.5": q(res[k].sum(1), .975) / 1e6}
          for y, k in [(2030, "cum2030"), (2040, "cum2040"), (2050, "cum2050")]}
    ctry = pd.DataFrame({"cum2040_p10_kt": np.quantile(res["cum2040"], .10, axis=0) / 1e3, "cum2040_p90_kt": np.quantile(res["cum2040"], .90, axis=0) / 1e3,
                         "cum2050_p10_kt": np.quantile(res["cum2050"], .10, axis=0) / 1e3, "cum2050_p90_kt": np.quantile(res["cum2050"], .90, axis=0) / 1e3,
                         "kgcap2040_p10": np.quantile(res["cum2040"], .10, axis=0) / pop.values * 1e3, "kgcap2040_p90": np.quantile(res["cum2040"], .90, axis=0) / pop.values * 1e3,
                         "onset_p10": np.quantile(res["onset"], .10, axis=0), "onset_p50": np.quantile(res["onset"], .50, axis=0),
                         "onset_p90": np.quantile(res["onset"], .90, axis=0)}, index=EU27)
    ctry.round(3).to_csv(OUT / f"B_N8_country_bands_{tag}.csv")
    if not independent:
        pd.DataFrame({"year": YEARS, "p10_t": np.quantile(eu_annual, .10, axis=0), "p50_t": np.quantile(eu_annual, .50, axis=0),
                      "p90_t": np.quantile(eu_annual, .90, axis=0),
                      "cum_p10_t": np.quantile(np.cumsum(eu_annual, axis=1), .10, axis=0),
                      "cum_p90_t": np.quantile(np.cumsum(eu_annual, axis=1), .90, axis=0)}).to_csv(OUT / "B_N8_eu_annual_band.csv", index=False)
    return {"n_draws": N_MC, "EU27_cumulative_Mt": eu}


def n8_one_at_a_time(add, pi_hat, boot):
    Mf = LB.cohort_masses(add, "flat")[EU27].values
    i40 = int(np.where(YEARS == 2040)[0][0])
    base = dict(pi=pi_hat, a_e=A_E, a_r=A_R, eta=ETA, mf=1.0)
    lo_hi = {"pi": (np.quantile(boot, .05), np.quantile(boot, .95)), "eta": (tri_q(25, 30, 35, .05), tri_q(25, 30, 35, .95)),
             "mf": (tri_q(.85, 1, 1.15, .05), tri_q(.85, 1, 1.15, .95)),
             "a_e": (tri_q(.8 * A_E, A_E, 1.2 * A_E, .05), tri_q(.8 * A_E, A_E, 1.2 * A_E, .95)),
             "a_r": (tri_q(.8 * A_R, A_R, 1.2 * A_R, .05), tri_q(.8 * A_R, A_R, 1.2 * A_R, .95))}

    def tot(p):
        F = p["mf"] * mix_flows(Mf, p["pi"], p["a_e"], p["a_r"], p["eta"])
        return float(F[:i40 + 1].sum() / 1e6), float(F.sum() / 1e6)
    rows = [{"parameter": "central", "value": np.nan, "cum2040_Mt": tot(base)[0], "cum2050_Mt": tot(base)[1]}]
    for k, (lo, hi) in lo_hi.items():
        for lab, val in [("p5", lo), ("p95", hi)]:
            t = tot({**base, k: float(val)})
            rows.append({"parameter": f"{k}_{lab}", "value": float(val), "cum2040_Mt": t[0], "cum2050_Mt": t[1]})
    df = pd.DataFrame(rows); df.to_csv(OUT / "B_N8_one_at_a_time.csv", index=False)
    return df.set_index("parameter")[["cum2040_Mt", "cum2050_Mt"]].round(3).to_dict("index")


# ---------------------------------------------------------------- N9
def n9(add, pi_hat):
    keep = dict(LB.MASS_ANCHORS); rows = []
    i40 = int(np.where(YEARS == 2040)[0][0])
    try:
        for a24 in [50.0, 55.0, 60.0]:
            for a50 in [35.0, 42.0, 50.0]:
                LB.MASS_ANCHORS[2024], LB.MASS_ANCHORS[2050] = a24, a50
                F = mix_flows(LB.cohort_masses(add, "flat")[EU27].values, pi_hat)
                rows.append({"anchor_2024_t_per_MW": a24, "anchor_2050_t_per_MW": a50,
                             "cum2040_Mt": F[:i40 + 1].sum() / 1e6, "cum2050_Mt": F.sum() / 1e6})
    finally:
        LB.MASS_ANCHORS.clear(); LB.MASS_ANCHORS.update(keep)
    df = pd.DataFrame(rows); df.to_csv(OUT / "B_N9_mass_anchors.csv", index=False)
    return {"cum2040_Mt_range": [float(df.cum2040_Mt.min()), float(df.cum2040_Mt.max())],
            "cum2050_Mt_range": [float(df.cum2050_Mt.min()), float(df.cum2050_Mt.max())]}


# ---------------------------------------------------------------- N10
def primary_gap(kgcap, onset, r_norm, w_mass=0.5):
    earl = (YEND - onset) / (YEND - 2026)
    return (w_mass * kgcap / kgcap.max() + (1 - w_mass) * earl / earl.max()) * (1 - r_norm)


def n10(add, pop, pi_hat):
    yrs = pd.Index(YEARS)
    i40 = int(np.where(YEARS == 2040)[0][0])
    A = pd.read_csv(RES / "S2_dfss_scores.csv", index_col=0)["global"].reindex(EU27)
    r_norm = (A - A.min()) / (A.max() - A.min())
    sub = pd.read_csv(RES / "B_readiness_gap.csv", index_col=0).reindex(EU27)
    Fs = mix_flows(LB.cohort_masses(add, "stock_only")[EU27].values, pi_hat)
    onset = pd.Series(timing(Fs, 0.10), index=EU27)
    assert (onset.values == sub.onset_10pct.values).all()

    def masses(g, until=2030):
        Aadd = add.reindex(YEARS).copy(); base = add.loc[2022:2024].mean()
        for y in range(LB.Y1 + 1, YEND + 1):
            Aadd.loc[y] = base * (1 + g) ** (min(y, until) - LB.Y1)
        return Aadd.mul(LB.mass_factor(YEARS), axis=0)[EU27].values
    assert np.allclose(masses(0.0), LB.cohort_masses(add, "flat")[EU27].values)
    scen = {"stock_only": LB.cohort_masses(add, "stock_only")[EU27].values, "g0_flat_primary": masses(0.0),
            "g3_to_2030": masses(0.03), "g8_to_2030": masses(0.08), "g15_to_2030": masses(0.15),
            "g3_to_2050_submitted": LB.cohort_masses(add, "growth3")[EU27].values}
    rows = []
    for name, M in scen.items():
        F = mix_flows(M, pi_hat)
        kg = pd.Series(F[:i40 + 1].sum(0) / pop.values * 1e3, index=EU27)
        gap = primary_gap(kg, onset, r_norm)
        rows.append({"deployment": name, "additions_2030_GW": float((M[yrs == 2030] / LB.mass_factor(np.array([2030]))).sum() / 1e3),
                     "cum2040_Mt": F[:i40 + 1].sum() / 1e6, "cum2050_Mt": F.sum() / 1e6,
                     "tau_gap_vs_submitted": tau(gap, sub.gap), "top5": ",".join(gap.sort_values(ascending=False).index[:5]),
                     "kgcap2040_max": float(kg.max())})
    dep = pd.DataFrame(rows); dep.to_csv(OUT / "B_N10_deployment.csv", index=False)
    # onset definitions
    Fflat = mix_flows(masses(0.0), pi_hat)
    kg0 = pd.Series(Fflat[:i40 + 1].sum(0) / pop.values * 1e3, index=EU27)
    on = pd.DataFrame({f"onset_{int(s * 100)}pct": timing(Fs, s) for s in [0.05, 0.10, 0.20]}, index=EU27)
    ann_kg = Fflat / pop.values[None, :] * 1e3
    reach = ann_kg >= 0.5
    on["onset_abs_0.5kg_per_inhabitant"] = np.where(reach.any(axis=0), YEARS[np.argmax(reach, axis=0)], 2051)
    on.to_csv(OUT / "B_N10_onset_definitions.csv")
    odef = {}
    for c in on.columns:
        gap = primary_gap(kg0, on[c].astype(float).clip(upper=2050), r_norm)
        odef[c] = {"min": int(on[c].min()), "max": int(on[c].max()), "tau_onset_vs_primary": tau(-on[c], -on["onset_10pct"]),
                   "tau_gap_vs_submitted": tau(gap, sub.gap), "top5": ",".join(gap.sort_values(ascending=False).index[:5])}
    return {"deployment": dep.set_index("deployment").round(3).to_dict("index"), "onset_definitions": odef}


def main():
    add = LB.additions()
    pi_hat, v = LB.calibrate_pi(add)
    pop = pd.read_csv(DATA / "population.csv", index_col=0).loc[2024, EU27]
    Mf = LB.cohort_masses(add, "flat")
    assert np.allclose(kernel(A_E, ETA) @ Mf[EU27].values, LB.eol_flows(Mf, A_E)[EU27].values)   # same flows as the submitted code
    central = mix_flows(Mf[EU27].values, pi_hat)
    ref = json.load(open(RES / "B_summary.json"))["EU27_cumulative_Mt_flat"]["central"]
    assert abs(central.sum() / 1e6 - ref["2050"]) < 1e-6
    s6, boot = n6(v, pi_hat)
    summary = {"N6": s6, "N7": n7(v, pi_hat), "central_EU27_Mt": ref,
               "N8_common": n8(add, pop, pi_hat, boot), "N8_independent": n8(add, pop, pi_hat, boot, independent=True),
               "N8_one_at_a_time": n8_one_at_a_time(add, pi_hat, boot), "N9": n9(add, pi_hat), "N10": n10(add, pop, pi_hat)}
    save_json(summary, "B_summary_rev1.json")
    print(json.dumps({k: summary[k] for k in ["N7", "N8_common", "N9"]}, indent=1, default=float))
    print(json.dumps({k: s6[k] for k in ["pi_hat", "bootstrap", "gof", "gof_by_scope", "variants"]}, indent=1, default=float))


if __name__ == "__main__":
    main()
