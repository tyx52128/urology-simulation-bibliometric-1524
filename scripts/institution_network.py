# -*- coding: utf-8 -*-
"""Institution normalisation and co-occurrence network底稿.

Reads the de-identified metadata (C3 affiliation field) and the institution
variant thesaurus in ``../data/institution_thesaurus_S8.csv``. Two counting
conventions are reported:

  * record count: each record counted once per institution (duplicate
    affiliation strings within a record are collapsed); this is the convention
    used in the manuscript rankings and Table S6;
  * appearance count: every affiliation string occurrence counted, retained
    as a cross-check only.

Network: institutions with >=5 records, full counting, co-occurrence edges.
Output: ``../results/institution_network_repro.json``.

Dependencies: Python 3.13, pandas, numpy (optional: networkx for topology).
"""
import csv, json, collections, itertools
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = HERE.parent / "data" / "records_1524_deidentified.csv"
THES_CSV = HERE.parent / "data" / "institution_thesaurus_S8.csv"
OUT = HERE.parent / "results" / "institution_network_repro.json"
THRESH = 5

thes = {}
with open(THES_CSV, encoding="utf-8-sig") as f:
    for row in csv.DictReader(f):
        thes[row["raw C3 affiliation token"]] = row["normalised institution label"]

def split_aff(s):
    return [a.strip() for a in (s or "").split(";") if a.strip()]

rows = list(csv.DictReader(open(DATA, encoding="utf-8-sig")))
raw_rec, raw_app = collections.Counter(), collections.Counter()
norm_rec, norm_app = collections.Counter(), collections.Counter()
rec_norm_sets = []
for r in rows:
    toks = split_aff(r["C3"])
    rseen, nseen = set(), set()
    for t in toks:
        raw_app[t] += 1; rseen.add(t)
        nt = thes.get(t, t); norm_app[nt] += 1; nseen.add(nt)
    for t in rseen: raw_rec[t] += 1
    for nt in nseen: norm_rec[nt] += 1
    rec_norm_sets.append(nseen)

qualified = {t for t, n in norm_rec.items() if n >= THRESH}
edge_w = collections.Counter()
for sset in rec_norm_sets:
    q = sorted(sset & qualified)
    for a, b in itertools.combinations(q, 2):
        edge_w[(a, b)] += 1

edges = list(edge_w.items())
result = {
    "records": len(rows),
    "raw_record_distinct": len(raw_rec),
    "raw_appearance_distinct": len(raw_app),
    "norm_record_distinct": len(norm_rec),
    "norm_appearance_distinct": len(norm_app),
    "ge5_norm_record": sum(1 for v in norm_rec.values() if v >= THRESH),
    "ge5_norm_appearance": sum(1 for v in norm_app.values() if v >= THRESH),
    "ge5_raw_record": sum(1 for v in raw_rec.values() if v >= THRESH),
    "ge5_raw_appearance": sum(1 for v in raw_app.values() if v >= THRESH),
    "network": {"threshold": THRESH, "nodes": len(qualified),
                "edges_any": len(edges),
                "tls_total": sum(w for _, w in edges),
                "edges_w2": sum(1 for _, w in edges if w >= 2),
                "edges_w3": sum(1 for _, w in edges if w >= 3)},
    "norm_record_top": [[t, n] for t, n in norm_rec.most_common(20)],
    "norm_appearance_top": [[t, n] for t, n in norm_app.most_common(20)],
}
OUT.parent.mkdir(parents=True, exist_ok=True)
json.dump(result, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print(json.dumps(result, ensure_ascii=False, indent=2))
