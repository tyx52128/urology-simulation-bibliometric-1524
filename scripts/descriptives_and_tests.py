# -*- coding: utf-8 -*-
"""Reproducible core descriptives and non-parametric tests.

Reads the de-identified record metadata exported in
``../data/records_1524_deidentified.csv`` and recomputes:
  * corpus size, total/mean/median citations, h-index, number of journals;
  * citation yield by study category (Kruskal-Wallis, pairwise Mann-Whitney U
    with Benjamini-Hochberg correction, rank-biserial r);
  * age-adjusted citations per publication year;
  * the most-cited decile review share and 2x2 chi-square (Yates correction).

Network-level outputs that require the raw address string or VOSviewer
intermediate exports are provided as frozen snapshots in ``../results`` and
are not recomputed here.

Dependencies: Python 3.13, pandas, numpy, scipy.
"""
import csv, json, os, re
from pathlib import Path
import numpy as np, pandas as pd
from scipy import stats

HERE = Path(__file__).resolve().parent
DATA = HERE.parent / "data" / "records_1524_deidentified.csv"
OUT = HERE.parent / "results" / "rerun_core.json"

df = pd.read_csv(DATA, dtype=str).fillna("")
df["TC"] = pd.to_numeric(df["TC"], errors="coerce").fillna(0).astype(int)
df["PY"] = pd.to_numeric(df["PY"], errors="coerce").astype(int)

ORDER = ["empirical quantitative", "review", "other", "qualitative",
         "retained (borderline, re-reviewed)"]

def hindex(x):
    x = np.sort(np.asarray(x))[::-1]
    return int((x >= np.arange(1, len(x) + 1)).sum())

res = {}

# A. corpus descriptives
res["A_corpus"] = {
    "n": int(len(df)),
    "total_cites": int(df["TC"].sum()),
    "mean_cites": round(float(df["TC"].mean()), 2),
    "median_cites": float(df["TC"].median()),
    "h_index": hindex(df["TC"].tolist()),
    "n_journals": int(df["SO"].nunique()),
}

# B. citation yield by category
groups = {k: g["TC"].values for k, g in df.groupby("category")}
desc = {}
for k in ORDER:
    v = groups[k]
    desc[k] = {"n": int(len(v)), "median": float(np.median(v)),
               "q1": float(np.percentile(v, 25)), "q3": float(np.percentile(v, 75)),
               "mean": round(float(v.mean()), 2)}
H, pkw = stats.kruskal(*[groups[k] for k in ORDER])
K, n = len(ORDER), len(df)
eta2H = (H - K + 1) / (n - K)
res["B_by_type"] = {"groups": desc,
    "KW": {"H": round(float(H), 3), "p": float(pkw), "eta2H": round(float(eta2H), 4), "k": K, "n": n}}

pairs = []
for i, a in enumerate(ORDER):
    for b in ORDER[i + 1:]:
        u, p = stats.mannwhitneyu(groups[a], groups[b], alternative="two-sided")
        na, nb = len(groups[a]), len(groups[b])
        r = 2 * u / (na * nb) - 1
        pairs.append({"a": a, "b": b, "U": float(u), "p": float(p),
                      "r_biserial": round(float(r), 3), "n_a": na, "n_b": nb})
m = len(pairs)
p_arr = np.array([d["p"] for d in pairs])
idx = np.argsort(p_arr)
q_arr = np.empty(m); prev = 1.0
for rank in range(m, 0, -1):
    j = idx[rank - 1]; prev = min(prev, p_arr[j] * m / rank); q_arr[j] = prev
for d, q in zip(pairs, q_arr):
    d["q_BH"] = round(float(q), 4)
res["B_by_type"]["pairwise"] = pairs

rw = df[df["PY"] >= 2015]
rev = rw[rw["category"] == "review"]["TC"].values
emp = rw[rw["category"] == "empirical quantitative"]["TC"].values
u, p = stats.mannwhitneyu(rev, emp, alternative="two-sided")
res["B_by_type"]["recent_window"] = {
    "n": int(len(rw)), "review_n": int(len(rev)), "review_median": float(np.median(rev)),
    "empirical_n": int(len(emp)), "empirical_median": float(np.median(emp)),
    "p": float(p), "U": float(u), "r_biserial": round(2 * u / (len(rev) * len(emp)) - 1, 3)}

# C. annualised citations
df["age"] = (2026 - df["PY"]).clip(lower=1)
df["cites_per_year"] = df["TC"] / df["age"]
rw = df[df["PY"] >= 2015]
gp = {k: g["cites_per_year"].values for k, g in df.groupby("category")}
Hc, pc = stats.kruskal(*[gp[k] for k in ORDER])
res["C_annualised"] = {
    "KW": {"H": round(float(Hc), 3), "p": float(pc),
           "eta2H": round(float((float(Hc) - K + 1) / (n - K)), 4)}}
rev_c = rw[rw["category"] == "review"]["cites_per_year"].values
emp_c = rw[rw["category"] == "empirical quantitative"]["cites_per_year"].values
uc, pc2 = stats.mannwhitneyu(rev_c, emp_c, alternative="two-sided")
res["C_annualised"]["recent_window"] = {
    "review_median": round(float(np.median(rev_c)), 2),
    "empirical_median": round(float(np.median(emp_c)), 2),
    "p": float(pc2), "r_biserial": round(2 * uc / (len(rev_c) * len(emp_c)) - 1, 3)}

# I. high-impact decile (TC >= 51) review share, 2x2 chi-square with Yates
dec = df[df["TC"] >= 51]
rest = df[df["TC"] < 51]
dec_rev = dec[dec["category"] == "review"]
rest_rev = rest[rest["category"] == "review"]
table = [[len(dec_rev), len(dec) - len(dec_rev)],
         [len(rest_rev), len(rest) - len(rest_rev)]]
chi2, chip, _, _ = stats.chi2_contingency(table, correction=True)
chi2_n, chip_n, _, _ = stats.chi2_contingency(table, correction=False)
res["I_decile"] = {"threshold": 51, "n": int(len(dec)),
    "review_in_decile": int(len(dec_rev)),
    "review_share": round(len(dec_rev) / len(dec), 3),
    "review_rest_share": round(len(rest_rev) / len(rest), 3),
    "chi2_yates": round(float(chi2), 3), "p_yates": float(chip),
    "chi2_pearson": round(float(chi2_n), 3), "p_pearson": float(chip_n)}

OUT.parent.mkdir(parents=True, exist_ok=True)
json.dump(res, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print(json.dumps(res, ensure_ascii=False, indent=2))
