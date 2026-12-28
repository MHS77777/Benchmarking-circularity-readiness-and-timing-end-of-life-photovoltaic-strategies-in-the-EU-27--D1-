"""Revision 1, Layer A: analyses N1-N5 of analysis_plan_R1.md.

N1 three-term and order-averaged decomposition      N4 confidence mappings
N2 fixed-reference membership                       N5 comparison with simpler aggregations
N3 alternative windows                              (+ the 37 readiness vectors used by N13)
"""
import itertools

import layer_a as LA
from rev1_common import *

T, EU27 = LA.T, LA.EU27
A_S2 = {int(k): v for k, v in json.load(open(DATA / "active_sets_S2.json")).items()}
A_S1 = {int(k): v for k, v in json.load(open(DATA / "active_sets_S1.json")).items()}
PER0 = LA.per.copy()
THRESH = 22
FW2018 = ["WGDP", "MW", "RRMW", "RRAW", "RRPW", "RRWEEE", "CMU", "INV", "GVA", "EMP", "PAT"]


# ------------------------------------------------------------------ scores
def P_primary(t, S, **kw):
    """Local score of window t on indicator set S (primary settings unless kw given)."""
    return LA.local_scores(t, list(S), **kw)[0]


def make_custom_score(kind):
    """Local score with a membership reference other than the best performer of the window (N2)."""
    per = LA.per
    best = {}
    for e, g in per[per.geo.isin(EU27)].dropna(subset=["value"]).groupby("ind"):
        best[e] = g.value.max() if LA.DIRECTION[e] == "benefit" else g.value.min()

    def score(t, S, **_):
        S = list(S)
        X, C = LA.matrices(t, S)
        M = pd.DataFrame(index=X.index, columns=S, dtype=float)
        for e in S:
            x = X[e].astype(float)
            if kind == "pooled":
                M[e] = x / best[e] if LA.DIRECTION[e] == "benefit" else best[e] / x
            else:  # p95: 95th percentile (benefit) or 5th percentile (cost) of the window
                ref = x.quantile(0.95) if LA.DIRECTION[e] == "benefit" else x.quantile(0.05)
                M[e] = x / ref if LA.DIRECTION[e] == "benefit" else ref / x
        M = M.clip(0, 1)
        w = LA.dim_w(S)
        return (M * C * w).sum(axis=1) / (C * w).sum(axis=1)
    return score


# ----------------------------------------------------------- N1 decomposition
def decompose(A, t0, t1, score=P_primary, avail=None, **kw):
    """Three-term decomposition of P_t1(A_t1) - P_t0(A_t0): exit, within-set, entry.
    Order-averaged over the two orderings of (within, entry) when the entering
    indicators are reported at t0 by at least THRESH states; otherwise sequential."""
    A0, A1 = list(A[t0]), list(A[t1])
    R = [e for e in A0 if e in A1]
    X = [e for e in A0 if e not in A1]
    E = [e for e in A1 if e not in A0]
    P0, P1 = score(t0, A0, **kw), score(t1, A1, **kw)
    P0R, P1R = score(t0, R, **kw), score(t1, R, **kw)
    d = pd.DataFrame({"P_t0": P0, "P_t1": P1, "exit": P0R - P0,
                      "within_seq": P1R - P0R, "entry_seq": P1 - P1R})
    per = LA.per
    n_t0 = per[(per.t == t0) & per.value.notna()].groupby("ind").geo.nunique()
    feasible = bool(E) and all(n_t0.get(e, 0) >= THRESH for e in E)
    if feasible:
        P0RE = score(t0, R + E, **kw)
        d["within_avg"] = 0.5 * (d.within_seq + (P1 - P0RE))
        d["entry_avg"] = 0.5 * (d.entry_seq + (P0RE - P0R))
    else:
        d["within_avg"], d["entry_avg"] = d.within_seq, d.entry_seq
    d["structural_seq"] = d.exit + d.entry_seq
    d["structural_avg"] = d.exit + d.entry_avg
    assert np.allclose(d.exit + d.within_seq + d.entry_seq, P1 - P0)
    assert np.allclose(d.exit + d.within_avg + d.entry_avg, P1 - P0)
    d.attrs.update(retained=R, leaving=X, entering=E, order_averaged=feasible)
    return d


def share(struct, within):
    s, v = struct.abs(), within.abs()
    per_state = s / (s + v)
    return {"aggregate": float(s.sum() / (s.sum() + v.sum())),
            "state_median": float(per_state.median()), "state_q25": float(per_state.quantile(.25)),
            "state_q75": float(per_state.quantile(.75)), "n_structural_gt_within": int((s > v).sum())}


def n1():
    out, rows = {}, []
    sub = {w: LA.activation_decomposition(A_S2, weights=w) for w in ["dimension", "equal"]}   # submitted two-term form
    for t0, t1 in zip(T[:-1], T[1:]):
        for wname in ["dimension", "equal"]:
            d = decompose(A_S2, t0, t1, weights=wname)
            key = f"{t0}->{t1}|{wname}"
            s2 = sub[wname][(sub[wname]["from"] == t0) & (sub[wname]["to"] == t1)].set_index("geo")
            out[key] = {"retained": d.attrs["retained"], "leaving": d.attrs["leaving"], "entering": d.attrs["entering"],
                        "order_averaged_feasible": d.attrs["order_averaged"],
                        "submitted_two_term": share(s2.structural_effect, s2.value_effect),
                        "three_term_sequential": share(d.structural_seq, d.within_seq),
                        "three_term_order_averaged": share(d.structural_avg, d.within_avg),
                        "mean_abs": {c: float(d[c].abs().mean()) for c in ["exit", "within_seq", "entry_seq", "within_avg", "entry_avg"]}}
            if wname == "dimension":
                d = d.assign(rank_t0=rank_desc(d.P_t0).astype(int), rank_t1=rank_desc(d.P_t1).astype(int))
                d.insert(0, "to", t1); d.insert(0, "from", t0)
                rows.append(d.reset_index(names="geo"))
    pd.concat(rows).to_csv(OUT / "A_N1_decomposition.csv", index=False)
    out["headline"] = out["2020->2023|dimension"]["three_term_order_averaged"]["aggregate"]
    return out


# ------------------------------------------------- N2 fixed-reference membership
def n2(D0):
    out = {}
    for kind in ["pooled", "p95"]:
        sc = make_custom_score(kind)
        P = pd.DataFrame({t: sc(t, A_S2[t]) for t in T}); P["global"] = P[T].mean(axis=1)
        d = decompose(A_S2, 2020, 2023, score=sc)
        P.assign(rank=rank_desc(P["global"]).astype(int)).to_csv(OUT / f"A_N2_scores_{kind}.csv")
        out[kind] = {"tau_global_vs_primary": tau(P["global"], D0["global"]),
                     "tau_2023_vs_primary": tau(P[2023], D0[2023]),
                     "max_rank_shift": int((rank_desc(P["global"]) - rank_desc(D0["global"])).abs().max()),
                     "share_order_averaged": share(d.structural_avg, d.within_avg),
                     "share_sequential": share(d.structural_seq, d.within_seq)}
    return out


# --------------------------------------------- N3 / N4 rebuilt period panels
def load_annual():
    a = pd.read_csv(DATA / "panel_annual.csv", dtype={"flag": str})
    a["flag"] = a.flag.fillna("")
    return a


def to_periods(annual, windows, conf_col="conf"):
    rows = []
    for (ind, geo), g in annual.groupby(["ind", "geo"]):
        for t, yrs in windows.items():
            w = g[g.time.isin(yrs)]
            if len(w) == 0:
                continue
            rows.append({"ind": ind, "geo": geo, "t": t, "value": w.value.mean(), "n_years": len(w),
                         "conf": w[conf_col].mean() * (1.0 if len(w) >= 2 else 0.9)})
    return pd.DataFrame(rows)


def active_sets(per, windows):
    avail = per.pivot_table(index="ind", columns="t", values="geo", aggfunc="count").reindex(LA.ALL_IND).fillna(0)
    A = {}
    for t, yrs in windows.items():
        cand = list(LA.ALL_IND) if min(yrs) >= 2022 else FW2018 + ["FW"]
        A[t] = [e for e in cand if avail.loc[e, t] >= THRESH]
    return A


def global_scores(A, labels):
    P = pd.DataFrame({t: P_primary(t, A[t]) for t in labels})
    P["global"] = P[labels].mean(axis=1)
    return P


PRIMARY_WINDOWS = {2012: [2011, 2012, 2013], 2016: [2015, 2016, 2017], 2020: [2019, 2020, 2021], 2023: [2022, 2023, 2024]}


def n3(D0, annual):
    variants = {
        "primary_rebuilt": PRIMARY_WINDOWS,
        "a_single_years": {2012: [2012], 2016: [2016], 2020: [2020], 2023: [2023]},
        "b_five_windows": {2012: [2011, 2012, 2013], 2015: [2014, 2015, 2016], 2018: [2017, 2018, 2019],
                           2021: [2020, 2021, 2022], 2024: [2023, 2024]},
        "c_drop_2020": {2012: [2011, 2012, 2013], 2016: [2015, 2016, 2017], 2020: [2019, 2021], 2023: [2022, 2023, 2024]},
    }
    out = {}
    try:
        for name, win in variants.items():
            per = to_periods(annual, win)
            LA.per = per
            A = active_sets(per, win)
            labels = list(win)
            P = global_scores(A, labels)
            d = decompose(A, labels[-2], labels[-1])
            if name == "primary_rebuilt":   # the rebuilt panel must reproduce the submitted one
                assert A == A_S2, "rebuilt active sets differ from the submitted ones"
                assert np.allclose(P["global"].reindex(EU27), D0["global"].reindex(EU27)), "rebuilt scores differ"
            P.to_csv(OUT / f"A_N3_scores_{name}.csv")
            out[name] = {"windows": {str(k): v for k, v in win.items()}, "sizes": {str(t): len(A[t]) for t in labels},
                         "tau_global_vs_primary": tau(P["global"], D0["global"]),
                         "max_rank_shift": int((rank_desc(P["global"]) - rank_desc(D0["global"])).abs().max()),
                         "last_transition": f"{labels[-2]}->{labels[-1]}",
                         "leaving": d.attrs["leaving"], "entering": d.attrs["entering"],
                         "share_three_term_sequential": share(d.structural_seq, d.within_seq)}
    finally:
        LA.per = PER0
    return out


def n4(D0, annual):
    def conf_map(m, default):
        return annual.flag.map(lambda f: 1.0 if not f else min(m.get(ch, default) for ch in f))
    maps = {"a_all_flags_0.5": ({"z": 0.0, "n": 0.0}, 0.5),
            "b_mild": ({"b": 0.95, "p": 0.95, "e": 0.90, "d": 0.90, "s": 0.90, "u": 0.75, "c": 0.75, "z": 0.0, "n": 0.0}, 0.9)}
    out = {}
    n_imp = {t: int(LA.per[(LA.per.t == t)].pivot(index="geo", columns="ind", values="value")
                    .reindex(index=EU27, columns=A_S2[t]).isna().sum().sum()) for t in T}
    out["imputed_cells_in_active_sets"] = {"by_window": n_imp, "total": sum(n_imp.values()),
                                           "cells": int(sum(len(A_S2[t]) * 27 for t in T))}
    try:
        for name, (m, default) in maps.items():
            a = annual.assign(conf_alt=conf_map(m, default))
            LA.per = to_periods(a, PRIMARY_WINDOWS, "conf_alt")
            out[name] = {"tau_global_vs_primary": tau(LA.dfss(A_S2)["global"], D0["global"])}
    finally:
        LA.per = PER0
    keep = LA.matrices.__defaults__
    try:
        for c in [0.10, 0.50]:
            LA.matrices.__defaults__ = (c,)
            out[f"imputed_conf_{c:.2f}"] = {"tau_global_vs_primary": tau(LA.dfss(A_S2)["global"], D0["global"])}
    finally:
        LA.matrices.__defaults__ = keep
    return out


# ------------------------------------- N5 comparison with simpler aggregations
def n5(D0):
    B = {"B1_pooled": LA.b1_pooled(A_S2), "B2_full_panel": LA.b2_imputed(),
         "B3_listwise": LA.b3_listwise(A_S2), "B4_topsis": LA.b4_topsis(A_S2)}
    r0 = rank_desc(D0["global"]); top8 = set(r0.sort_values().index[:8])
    rows = []
    for k, v in B.items():
        r = rank_desc(v["global"])
        row = {"baseline": k, "tau_global": tau(v["global"], D0["global"]),
               "n_shift_ge3_global": int(((r - r0).abs() >= 3).sum()), "max_shift_global": int((r - r0).abs().max()),
               "top8_overlap": len(top8 & set(r.sort_values().index[:8])),
               "top8_out": ",".join(sorted(top8 - set(r.sort_values().index[:8]))),
               "top8_in": ",".join(sorted(set(r.sort_values().index[:8]) - top8))}
        for t in T:
            if t in v.columns:
                row[f"tau_{t}"] = tau(v[t], D0[t])
                row[f"n_shift_ge3_{t}"] = int(((rank_desc(v[t]) - rank_desc(D0[t])).abs() >= 3).sum())
        rows.append(row)
    df = pd.DataFrame(rows); df.to_csv(OUT / "A_N5_baselines.csv", index=False)
    return df.set_index("baseline").to_dict("index")


# ----------------------------------------- readiness vectors for N13
def spec_scores():
    rows = []
    for norm, w, conf, pw in itertools.product(["ref", "minmax"], ["dimension", "equal", "entropy"], [True, False],
                                               ["equal", "recency", "entropy"]):
        P = LA.dfss(A_S2, norm, w, conf, pw)
        rows.append(P[T + ["global"]].assign(spec=f"S2|{norm}|{w}|conf{int(conf)}|{pw}").reset_index(names="geo"))
    P = LA.dfss(A_S1)
    rows.append(P[T + ["global"]].assign(spec="S1|ref|dimension|conf1|equal").reset_index(names="geo"))
    df = pd.concat(rows); df.to_csv(OUT / "A_spec_scores.csv", index=False)
    return df.spec.nunique()


def main():
    D0 = LA.dfss(A_S2)
    assert np.allclose(D0["global"].values, pd.read_csv(RES / "S2_dfss_scores.csv", index_col=0)["global"].reindex(D0.index).values)
    annual = load_annual()
    summary = {"N1": n1(), "N2": n2(D0), "N3": n3(D0, annual), "N4": n4(D0, annual), "N5": n5(D0),
               "n_readiness_vectors": spec_scores()}
    save_json(summary, "A_summary.json")
    print(json.dumps({"headline_structural_share": summary["N1"]["headline"],
                      "N1_2020_2023": summary["N1"]["2020->2023|dimension"]}, indent=1, default=float))


if __name__ == "__main__":
    main()
