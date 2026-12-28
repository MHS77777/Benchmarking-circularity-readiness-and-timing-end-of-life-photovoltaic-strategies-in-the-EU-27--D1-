"""Revision 1, Layer C: analyses N15-N18 of analysis_plan_R1.md.

N15 conventional per-horizon methods and a fixed criteria set      N17 Bulgarian WEEE collection rate
N16 global sensitivity (joint draws, single sources, targeted tests)   N18 treatment pathways only
The decision matrix is rebuilt here in array form; main() first checks that it reproduces the submitted scores.
"""
import layer_c as LC
import layer_c_proxies as LCP
from rev1_common import *

ALTS, ARCH, HOR, CR = list(LC.ALTS), list(LC.ARCH), list(LC.HOR), list(LC.CRIT)      # CR = C1..C9
INST = CR[:4]
GROUPS = np.array([LC.CRIT[c][2] for c in CR])
BENEFIT = np.array([LC.CRIT[c][1] == "benefit" for c in CR])
A_T0 = {h: [CR.index(c) for c in LC.A_T[h]] for h in HOR}
A_T_VARIANTS = [
    A_T0,
    {**A_T0, "H1": sorted(A_T0["H1"] + [CR.index("C8")])},
    {**A_T0, "H3": sorted(A_T0["H3"] + [CR.index("C1")])},
    {"H1": sorted(A_T0["H1"] + [CR.index("C8")]), "H2": A_T0["H2"], "H3": sorted(A_T0["H3"] + [CR.index("C1")])},
]
N_MC, N_SINGLE = 5000, 2000


# ------------------------------------------------------------ building blocks
def rho_arrays():
    mag = np.zeros((len(HOR), len(ALTS), 4)); inv = np.zeros((len(ALTS), 4), bool)
    for i, h in enumerate(HOR):
        for j, a in enumerate(ALTS):
            for k, c in enumerate(INST):
                r = LCP.RHO[h][a][c]
                if isinstance(r, str):
                    inv[j, k] = True; mag[i, j, k] = float(r[3:])
                else:
                    mag[i, j, k] = float(r)
    return mag, inv


def kappa_stats(K, arch):
    return {g: (K.loc[arch[arch == g].index, INST].mean().values, K.loc[arch[arch == g].index, INST].std(ddof=0).values) for g in ARCH}


def inst_block(km, ks, mag, inv):
    k3 = np.stack([np.clip(km - ks, 0, 1), km, np.clip(km + ks, 0, 1)], axis=-1)                       # (4, 3)
    f = np.where(inv[:, :, None], 1 - mag[:, :, None] * k3[None], 1 - mag[:, :, None] * (1 - k3[None]))  # (7, 4, 3)
    return np.sort(f, axis=-1).transpose(1, 0, 2)                                                        # (4, 7, 3)


def lit_block(h, cost_factor):
    arr = np.array([[LC.LIT[c][h][a] for a in ALTS] for c in CR[4:]], dtype=float)                       # (5, 7, 3)
    c5 = arr[0]
    arr[0] = np.sort(np.where(c5 >= 0, c5 * cost_factor, c5 / cost_factor), axis=-1)
    return arr


def matrix(h, g, kap, mag, inv, cost):
    return np.concatenate([inst_block(*kap[g], mag[HOR.index(h)], inv), lit_block(h, cost[g])], axis=0)  # (9, 7, 3)


def group_weights(active, gw):
    w = np.zeros(len(CR)); present = {k: [i for i in active if GROUPS[i] == k] for k in gw}
    present = {k: v for k, v in present.items() if v}
    tot = sum(gw[k] for k in present)
    for k, idx in present.items():
        w[idx] = gw[k] / tot / len(idx)
    return w


def score(D, active, w, alts=slice(None)):
    """Normalise the fuzzy values and return the fuzzy weighted sums (n_alt, 3) and the normalised matrix."""
    X = D[active][:, alts]
    N = np.empty_like(X)
    for i, ci in enumerate(active):
        v = X[i]
        if BENEFIT[ci]:
            N[i] = v / v[:, 2].max()
        else:
            lo = v[:, 0].min(); sh = v - (lo - 1.0 if lo <= 0 else 0.0)
            N[i] = sh[:, 0].min() / sh[:, ::-1]
    return np.tensordot(w[active], N, axes=1), N


def gmean(S):
    return (S[..., 0] + 4 * S[..., 1] + S[..., 2]) / 6.0


def ranks(x):
    return pd.Series(-np.asarray(x)).rank(method="average").values


def base_setup():
    gap = pd.read_csv(RES / "B_readiness_gap.csv", index_col=0)
    arch = gap.archetype.str.split(":").str[0]
    K = pd.read_csv(RES / "C_country_capacity.csv", index_col=0)
    mag, inv = rho_arrays()
    return arch, K, kappa_stats(K, arch), mag, inv, dict(LC.COST_SCALE), dict(LC.GROUP_W)


def all_cells(kap, mag, inv, cost, gw, a_t=A_T0, alts=slice(None), mult=None):
    """Graded-mean scores for the nine archetype-horizon cells: array (3 archetypes, 3 horizons, n_alt)."""
    out = []
    for gi, g in enumerate(ARCH):
        row = []
        for hi, h in enumerate(HOR):
            D = matrix(h, g, kap, mag, inv, cost)
            if mult is not None:
                D = D * mult[gi, hi][:, :, None]
            row.append(gmean(score(D, a_t[h], group_weights(a_t[h], gw), alts)[0]))
        out.append(row)
    return np.array(out)


def rank_cells(G):
    return np.apply_along_axis(ranks, -1, G)


# ---------------------------------------------------------------- N15
def n15(base, R0, sub):
    arch, K, kap, mag, inv, cost, gw = base
    rows = []
    nine = {h: list(range(9)) for h in HOR}
    R9 = rank_cells(all_cells(kap, mag, inv, cost, gw, a_t=nine))
    for gi, g in enumerate(ARCH):
        for hi, h in enumerate(HOR):
            D = matrix(h, g, kap, mag, inv, cost); w = group_weights(A_T0[h], gw)
            S, N = score(D, A_T0[h], w)
            crisp = ranks(np.tensordot(w[A_T0[h]], N[:, :, 1], axes=1))
            top = sub[(sub.archetype == g) & (sub.horizon == h)].set_index("alternative").reindex(ALTS)
            tp = ranks(top.topsis_cc.values); r0 = R0[gi, hi]
            t2 = lambda r: set(np.array(ALTS)[np.argsort(r)[:2]])
            rows.append({"archetype": g, "horizon": h, "dfss_order": ">".join(np.array(ALTS)[np.argsort(r0)]),
                         "tau_topsis": tau(r0, tp), "same_first_topsis": bool(np.argmin(r0) == np.argmin(tp)), "same_top2_topsis": t2(r0) == t2(tp),
                         "tau_crisp_sum": tau(r0, crisp), "same_first_crisp": bool(np.argmin(r0) == np.argmin(crisp)), "same_top2_crisp": t2(r0) == t2(crisp),
                         "tau_fixed_9_criteria": tau(r0, R9[gi, hi]), "same_first_fixed9": bool(np.argmin(r0) == np.argmin(R9[gi, hi])),
                         "same_top2_fixed9": t2(r0) == t2(R9[gi, hi]), "fixed9_order": ">".join(np.array(ALTS)[np.argsort(R9[gi, hi])])})
    df = pd.DataFrame(rows); df.to_csv(OUT / "C_N15_methods.csv", index=False)
    return {k: (float(df[k].mean()) if df[k].dtype != object else None) for k in df.columns if k.startswith(("tau", "same"))} | \
           {"cells_differing_topsis_top2": df[~df.same_top2_topsis][["archetype", "horizon"]].values.tolist(),
            "cells_differing_fixed9_top2": df[~df.same_top2_fixed9][["archetype", "horizon"]].values.tolist(),
            "tau_min_topsis": float(df.tau_topsis.min()), "tau_min_fixed9": float(df.tau_fixed_9_criteria.min())}


# ---------------------------------------------------------------- N16
SOURCES = ["rho", "weights", "cost", "values", "active_sets"]


def draws(base, n, vary, offset):
    arch, K, kap, mag0, inv, cost0, gw0 = base
    r = rng(offset)
    G = np.zeros((n, 3, 3, len(ALTS)))
    for b in range(n):
        mag, cost, gw, a_t, mult = mag0, cost0, gw0, A_T0, None
        if "rho" in vary:
            mag = np.clip(mag0 + r.choice([-0.25, 0.0, 0.25], size=mag0.shape[1:], p=[0.25, 0.5, 0.25])[None], 0.25, 1.0)
        if "weights" in vary:
            d = 0.05 + 0.80 * r.dirichlet(np.ones(4)); gw = dict(zip(["inst", "econ", "env", "soc"], d))
        if "cost" in vary:
            cost = {"L": r.uniform(0.80, 1.00), "EW": 1.0, "LW": r.uniform(1.00, 1.30)}
        if "values" in vary:
            mult = r.uniform(0.8, 1.2, size=(3, 3, 9, len(ALTS)))
        if "active_sets" in vary:
            a_t = A_T_VARIANTS[r.integers(0, 4)]
        G[b] = all_cells(kap, mag, inv, cost, gw, a_t=a_t, mult=mult)
    return G, rank_cells(G)


def n16(base, R0):
    G, R = draws(base, N_MC, SOURCES, 16)
    acc, summ = [], []
    first0 = R0.argmin(-1)
    top2 = lambda r: np.sort(np.argsort(r, axis=-1)[..., :2], axis=-1)
    for gi, g in enumerate(ARCH):
        for hi, h in enumerate(HOR):
            for ai, a in enumerate(ALTS):
                rk = R[:, gi, hi, ai]
                for k in range(1, len(ALTS) + 1):
                    acc.append({"archetype": g, "horizon": h, "alternative": a, "rank": k, "probability": float((np.round(rk) == k).mean())})
                summ.append({"archetype": g, "horizon": h, "alternative": a, "rank_submitted": int(R0[gi, hi, ai]),
                             "p_first": float((rk == 1).mean()), "p_top2": float((rk <= 2).mean()), "p_last": float((rk == len(ALTS)).mean()),
                             "rank_mean": float(rk.mean()), "score_p5": float(np.quantile(G[:, gi, hi, ai], .05)),
                             "score_p50": float(np.quantile(G[:, gi, hi, ai], .5)), "score_p95": float(np.quantile(G[:, gi, hi, ai], .95))})
    pd.DataFrame(acc).to_csv(OUT / "C_N16_rank_probabilities.csv", index=False)
    S = pd.DataFrame(summ); S.round(4).to_csv(OUT / "C_N16_summary.csv", index=False)
    out = {"n_draws": N_MC, "p_first_submitted_leader_by_cell": {}, "p_top2_set_unchanged_by_cell": {}}
    t0 = top2(R0)
    for gi, g in enumerate(ARCH):
        for hi, h in enumerate(HOR):
            out["p_first_submitted_leader_by_cell"][f"{g}-{h}"] = float((R[:, gi, hi].argmin(-1) == first0[gi, hi]).mean())
            out["p_top2_set_unchanged_by_cell"][f"{g}-{h}"] = float((top2(R[:, gi, hi]) == t0[gi, hi]).all(axis=-1).mean())
    piv = S.pivot_table(index="alternative", columns="horizon", values=["p_first", "p_top2"], aggfunc=["min", "max"])
    out["p_first_range_over_archetypes"] = {a: {h: [round(float(piv[("min", "p_first", h)][a]), 3), round(float(piv[("max", "p_first", h)][a]), 3)] for h in HOR} for a in ALTS}
    out["p_top2_range_over_archetypes"] = {a: {h: [round(float(piv[("min", "p_top2", h)][a]), 3), round(float(piv[("max", "p_top2", h)][a]), 3)] for h in HOR} for a in ALTS}
    single = {}
    for i, s in enumerate(SOURCES):
        _, Rs = draws(base, N_SINGLE, [s], 160 + i)
        single[s] = {"p_first_unchanged_mean": float((Rs.argmin(-1) == first0[None]).mean()),
                     "p_first_unchanged_min_cell": float((Rs.argmin(-1) == first0[None]).mean(axis=0).min()),
                     "p_top2_set_unchanged_mean": float((top2(Rs) == t0[None]).all(axis=-1).mean()),
                     "mean_tau_vs_submitted": float(np.mean([tau(Rs[b].ravel(), R0.ravel()) for b in range(0, N_SINGLE, 10)]))}
    out["single_source"] = single
    return out


def targeted(base, R0):
    arch, K, kap, mag0, inv, cost, gw = base
    out = {}
    a = {x: ALTS.index(x) for x in ALTS}; c = {x: CR.index(x) for x in CR}
    # T1 export requirements on regulatory readiness and enforcement
    t1 = {}
    for lvl in [1.0, 0.75, 0.50]:
        mag = mag0.copy(); mag[:, a["a3"], 0] = lvl; mag[:, a["a3"], 1] = lvl
        R = rank_cells(all_cells(kap, mag, inv, cost, gw))
        t1[f"rho_{lvl:.2f}"] = {f"{g}-{h}": int(R[gi, hi, a["a3"]]) for gi, g in enumerate(ARCH) for hi, h in enumerate(HOR)}
    out["T1_export_rank"] = t1
    # T2 reuse benefits scaled by lambda
    t2 = []
    for lam in np.round(np.arange(1.0, 0.29, -0.1), 1):
        mult = np.ones((3, 3, 9, len(ALTS)))
        for cc in ["C6", "C7", "C8", "C9"]:
            mult[:, :, c[cc], a["a1"]] = lam; mult[:, :, c[cc], a["a2"]] = lam
        R = rank_cells(all_cells(kap, mag0, inv, cost, gw, mult=mult))
        for gi, g in enumerate(ARCH):
            for hi, h in enumerate(HOR[:2]):
                t2.append({"lambda": float(lam), "archetype": g, "horizon": h, "rank_a1": int(R[gi, hi, a["a1"]]),
                           "first": ALTS[int(R[gi, hi].argmin())]})
    t2 = pd.DataFrame(t2); t2.to_csv(OUT / "C_N16_T2_reuse_stress.csv", index=False)
    lost = t2[t2.rank_a1 > 1].groupby(["archetype", "horizon"])["lambda"].max()
    out["T2_largest_lambda_at_which_a1_not_first"] = {f"{g}-{h}": (float(lost[(g, h)]) if (g, h) in lost.index else None)
                                                      for g in ARCH for h in HOR[:2]}
    out["T2_first_at_that_lambda"] = {f"{g}-{h}": (t2[(t2.archetype == g) & (t2.horizon == h) & (t2["lambda"] == lost[(g, h)])]["first"].iloc[0]
                                                   if (g, h) in lost.index else None) for g in ARCH for h in HOR[:2]}
    # T3 weight of the critical-raw-material criterion
    t3 = []
    for x in np.round(np.arange(0, 0.301, 0.05), 2):
        for gi, g in enumerate(ARCH):
            for h in ["H2", "H3"]:
                act = A_T0[h]; w = group_weights(act, gw); rest = [i for i in act if i != c["C8"]]
                w2 = w.copy(); w2[rest] = w[rest] / w[rest].sum() * (1 - x); w2[c["C8"]] = x
                r = ranks(gmean(score(matrix(h, g, kap, mag0, inv, cost), act, w2)[0]))
                t3.append({"w_C8": float(x), "archetype": g, "horizon": h, "rank_a5": int(r[a["a5"]]), "rank_a1": int(r[a["a1"]]),
                           "first": ALTS[int(r.argmin())]})
    t3 = pd.DataFrame(t3); t3.to_csv(OUT / "C_N16_T3_crm_weight.csv", index=False)
    out["T3_first_by_weight"] = {f"{g}-{h}": dict(zip(d.w_C8.round(2).astype(str), d["first"])) for (g, h), d in t3.groupby(["archetype", "horizon"])}
    out["T3_submitted_w_C8"] = {h: float(group_weights(A_T0[h], gw)[c["C8"]]) for h in ["H2", "H3"]}
    # T4 discounted treatment bill
    long = pd.read_csv(RES / "B_eol_flows_long.csv")
    cen = long[(long.future == "flat") & (long.scenario == "central")]
    HZ = {"H1": (2026, 2030), "H2": (2031, 2040), "H3": (2041, 2050)}
    rows = []
    for code in ARCH + ["EU"]:
        ms = list(arch[arch == code].index) if code != "EU" else list(arch.index)
        for h, (y0, y1) in HZ.items():
            ann = cen[cen.geo.isin(ms) & (cen.year >= y0) & (cen.year <= y1)].groupby("year").eol_t.sum() / 1e3   # kt
            for alt in ["a4", "a5", "a7"]:
                l, m, u = LC.scale_cost(LC.LIT["C5"][h][alt], LC.COST_SCALE.get(code, 1.0)); gm = (l + 4 * m + u) / 6
                for rate in [0.0, 0.03, 0.05]:
                    disc = (1 + rate) ** (ann.index.values.astype(float) - 2026)
                    pv = float((ann.values * gm / disc).sum() / 1e6)                                                   # EUR billion
                    rows.append({"group": code, "horizon": h, "pathway": alt, "discount_rate": rate, "arisings_kt": float(ann.sum()), "bill_bn_eur": pv})
    t4 = pd.DataFrame(rows); t4.to_csv(OUT / "C_N16_T4_discounted_bill.csv", index=False)
    out["T4_EU27_bill_bn_eur"] = {f"{h}-{alt}": {str(rate): round(float(v), 2) for rate, v in d.set_index("discount_rate").bill_bn_eur.items()}
                                  for (h, alt), d in t4[t4.group == "EU"].groupby(["horizon", "pathway"])}
    return out


# ---------------------------------------------------------------- N17
def n17(base, R0):
    arch, K0, kap0, mag, inv, cost, gw = base
    raw = pd.read_csv(RES / "C_proxies_raw.csv", index_col=0)

    def capacities(P):
        N = LCP.normalise(P)
        return pd.DataFrame({cc: N[LCP.PROXIES[cc]].mean(axis=1, skipna=True) for cc in INST})
    assert np.allclose(capacities(raw).reindex(K0.index).values, K0[INST].values, equal_nan=True), "capacities not reproduced"
    second = float(raw.WEEE_COLRATE.drop("BG").max())
    variants = {"capped_at_second_highest": raw.assign(WEEE_COLRATE=raw.WEEE_COLRATE.where(raw.index != "BG", second)),
                "bulgaria_excluded": raw.assign(WEEE_COLRATE=raw.WEEE_COLRATE.where(raw.index != "BG", np.nan))}
    out = {"bulgaria_rate": float(raw.WEEE_COLRATE["BG"]), "second_highest": second,
           "kappa_C1_submitted": {g: float(kap0[g][0][0]) for g in ARCH}}
    top2 = lambda r: np.sort(np.argsort(r, axis=-1)[..., :2], axis=-1)
    for name, P in variants.items():
        kap = kappa_stats(capacities(P).reindex(K0.index), arch)
        R = rank_cells(all_cells(kap, mag, inv, cost, gw))
        changed = [f"{g}-{h}" for gi, g in enumerate(ARCH) for hi, h in enumerate(HOR)
                   if not (np.argsort(R[gi, hi])[:2] == np.argsort(R0[gi, hi])[:2]).all()]
        out[name] = {"kappa_C1": {g: float(kap[g][0][0]) for g in ARCH}, "tau_all_cells": tau(R.ravel(), R0.ravel()),
                     "n_rank_changes": int((R != R0).sum()), "cells_with_first_or_second_changed": changed,
                     "orders": {f"{g}-{h}": ">".join(np.array(ALTS)[np.argsort(R[gi, hi])]) for gi, g in enumerate(ARCH) for hi, h in enumerate(HOR)}}
    out["rule_capped_becomes_primary"] = bool(out["capped_at_second_highest"]["cells_with_first_or_second_changed"])
    return out


# ---------------------------------------------------------------- N18
def n18(base, R0):
    arch, K, kap, mag, inv, cost, gw = base
    five = list(range(5))
    R5 = rank_cells(all_cells(kap, mag, inv, cost, gw, alts=five))
    rows = {}
    for gi, g in enumerate(ARCH):
        for hi, h in enumerate(HOR):
            o7 = [x for x in np.array(ALTS)[np.argsort(R0[gi, hi])] if x in ALTS[:5]]
            o5 = list(np.array(ALTS[:5])[np.argsort(R5[gi, hi])])
            rows[f"{g}-{h}"] = {"order_in_seven": ">".join(o7), "order_five_only": ">".join(o5), "same": o7 == o5}
    return {"cells": rows, "n_cells_same_order": int(sum(v["same"] for v in rows.values()))}


def main():
    base = base_setup()
    arch, K, kap, mag, inv, cost, gw = base
    sub = pd.read_csv(RES / "C_local_scores_proxy.csv")
    G0 = all_cells(kap, mag, inv, cost, gw)
    ref = sub.set_index(["archetype", "horizon", "alternative"]).score
    chk = np.array([[[ref[(g, h, a)] for a in ALTS] for h in HOR] for g in ARCH])
    assert np.allclose(G0, chk, atol=1e-9), "array-form decision matrix does not reproduce the submitted scores"
    R0 = rank_cells(G0)
    summary = {"N15": n15(base, R0, sub), "N16": n16(base, R0), "N16_targeted": targeted(base, R0),
               "N17": n17(base, R0), "N18": n18(base, R0),
               "submitted_orders": {f"{g}-{h}": ">".join(np.array(ALTS)[np.argsort(R0[gi, hi])]) for gi, g in enumerate(ARCH) for hi, h in enumerate(HOR)}}
    save_json(summary, "C_summary_rev1.json")
    print(json.dumps(summary, indent=1, default=float)[:9000])


if __name__ == "__main__":
    main()
