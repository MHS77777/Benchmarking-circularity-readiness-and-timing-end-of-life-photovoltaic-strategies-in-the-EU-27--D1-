"""Shared helpers for the Revision 1 analyses.

Every setting used by the rev1_*.py scripts is fixed in
analysis_plan/analysis_plan_R1.md (hashed before these scripts were run).
Outputs go to results/rev1/; the submitted results in results/ are not modified.
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import kendalltau, spearmanr

ROOT = Path(__file__).resolve().parent.parent
DATA, RES = ROOT / "data", ROOT / "results"
OUT = RES / "rev1"
OUT.mkdir(parents=True, exist_ok=True)

SEED = 20261215  # analysis plan, Section 0


def rng(offset: int) -> np.random.Generator:
    return np.random.default_rng(SEED + offset)


def tau(a, b) -> float:
    """Kendall tau-b between two aligned score or rank vectors."""
    return float(kendalltau(np.asarray(a, float), np.asarray(b, float)).statistic)


def rho_s(a, b) -> float:
    return float(spearmanr(np.asarray(a, float), np.asarray(b, float), nan_policy="omit").statistic)


def rank_desc(s: pd.Series) -> pd.Series:
    return s.rank(ascending=False, method="average")


def save_json(obj, name: str):
    def default(o):
        if isinstance(o, (np.integer,)):
            return int(o)
        if isinstance(o, (np.floating,)):
            return float(o)
        if isinstance(o, np.ndarray):
            return o.tolist()
        return str(o)
    json.dump(obj, open(OUT / name, "w"), indent=1, default=default)
