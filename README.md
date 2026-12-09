# Reproducibility package: urological simulation-training bibliometric review (n = 1,524)

This repository bundles the de-identified metadata, variant thesauri,
reproduction scripts, and frozen result snapshots supporting the manuscript
*"Surgical Simulation Training in Urology: A Bibliometric Analysis of
Knowledge Structure, Collaboration, and Citation Patterns, 2000–2025"*
(submitted to the *World Journal of Surgery*).

## 1. Dataset

- **Source:** Web of Science Core Collection; searched and exported on
  **23 November 2026**; publication window **2000-01-01 to 2025-12-31**.
  The reproducible Boolean query is in `data/search_string.txt`.
- **Final corpus:** **1,524** records, **32,768** total citations
  (mean 21.50; median 12, IQR 5–25; h-index 73), across **58** countries or
  regions, **418** journals, and **4,192** author/Keywords Plus terms.
- The package contains **bibliographic metadata only**. Full abstracts,
  author contact details, and researcher identifiers have been removed.

## 2. Directory structure

```
GitHub_data_package/
├── README.md
├── LICENSE
├── data/
│   ├── search_string.txt                  # Web of Science Boolean query, window, database, export date
│   ├── records_1524_deidentified.csv      # de-identified record metadata (1,524 rows)
│   ├── institution_thesaurus_S8.csv        # 21 institution variant -> label mappings
│   └── country_thesaurus.txt               # country/region alias normalisation
├── scripts/
│   ├── descriptives_and_tests.py           # corpus descriptives + category comparisons
│   └── institution_network.py              # institution normalisation & co-occurrence draft
└── results/
    ├── rerun_core.json                     # descriptives + category comparisons (frozen)
    ├── rerun_results.json                  # broader frozen snapshot: recent window, annualised, country network, no-review set, transfer mentions, decile
    ├── counting_results.json              # full vs fractional counting country network
    ├── institution_results.json           # frozen institution dual-counting snapshot
    ├── institution_network_repro.json     # output of scripts/institution_network.py
    ├── audit_r7.json                      # institution record/appearance audit
    ├── sensitivity_summary.json            # nested sensitivity sets A (n=1,779), B (n=1,600), C (n=1,524)
    ├── trend_final.json                    # annual trend: Spearman rho, CAGR, segment means
    └── network_snapshots.json             # frozen node/edge/cluster/cohesion parameters for all four maps
```

## 3. Record metadata fields

| Field | Meaning |
|---|---|
| UT | Web of Science accession number |
| DI | Digital Object Identifier |
| PY | Publication year |
| DT | Web of Science document type |
| LA | Language |
| SO | Source (journal) |
| TI | Article title |
| AU | Author list (Web of Science `AU` form, surname + initials) |
| DE | Author keywords |
| ID | Keywords Plus |
| TC | Times cited (WoS) |
| NR | Cited reference count |
| Z9 | Total citations across WoS databases (cross-database cited count; not a self-citation count) |
| WC | WoS subject category |
| SC | Research area |
| C3 | Full author address/affiliation string, semicolon-delimited |
| country | Corresponding-author affiliation country/region (normalised) |
| category | Study-category label assigned during screening (see below) |

`category` values: `empirical quantitative`, `review`, `other`,
`qualitative`, `retained (borderline, re-reviewed)`.

## 4. Fields removed from the public export

The following were withheld to respect journal copyright and personal
privacy. The original Web of Science export can be made available from the
corresponding author on reasonable request where required for full
reproduction.

| Removed field | Reason |
|---|---|
| AB (abstract) | Copyright belongs to the journal/publisher; not redistributed |
| C1 (raw address string with author names) | Contains author names and unparsed address text |
| RP (corresponding-author line) | Correspondent name and postal address |
| AF (full author names) | Full-name author field; `AU` retained in surname-initial form |
| RI, OI | ResearcherID / ORCID-type personal identifiers |
| EM, FU | Author e-mail and full address (empty in this export) |
| Internal screening columns | Per-record screening decisions, flags, and notes |

## 5. Reproduction

### Environment

- Python 3.13
- pandas, numpy, scipy (`networkx` optional, not required by the two scripts)

### Run

```bash
cd scripts
python descriptives_and_tests.py     # writes ../results/rerun_core.json
python institution_network.py         # writes ../results/institution_network_repro.json
```

Both scripts read `../data/records_1524_deidentified.csv` and the thesaurus
files in `../data`; no absolute paths are required.

### Frozen baseline reproduced by the scripts

| Quantity | Value |
|---|---|
| Records | 1,524 |
| Total citations | 32,768 |
| Mean citations | 21.50 |
| Median citations | 12 |
| h-index | 73 |
| Journals | 418 |
| Kruskal–Wallis (citations by category) | H = 32.54, P = 1.48×10⁻⁶, η²H = 0.019 |
| Annualised citations Kruskal–Wallis | H = 108.50, P = 1.52×10⁻²², η²H = 0.069 |
| High-impact decile (TC ≥ 51), n | 153 (10.0%) |
| 2×2 chi-square, Yates continuity correction | χ² = 10.42, P = 0.0012 |
| 2×2 chi-square, Pearson (no correction) | χ² = 11.14, P < 0.001 |

## 6. Counting conventions (important)

- **Record count (used in all manuscript rankings and Table S6):** each
  record is counted once per institution, even if the affiliation string
  repeats that institution within the record. A merged thesaurus label
  therefore does **not** equal the sum of its raw variant appearances.
- **Appearance count (cross-check only):** every affiliation string
  occurrence is counted. It is reported in `results/institution_results.json`
  and `results/audit_r7.json` for transparency but is not the manuscript
  basis.
- Institution normalisation (`data/institution_thesaurus_S8.csv`) merges
  spelling/naming variants of the **same** organisation only. Federated
  universities, hospital trusts, and separate campuses are retained as
  distinct entities and are not cross-merged.
- The primary collaboration networks use **full counting**; a **fractional
  counting** recomputation of the country co-authorship network is reported
  as a sensitivity check in `results/counting_results.json`.

### Institution audit (record basis, frozen)

- Raw affiliation tokens: **1,340**; normalised labels: **1,326**;
  institutions in ≥5 records: **286**.
- Record-basis top institutions: University of London (104), University of
  California System (79), King's College London (77), Guy's & St Thomas' NHS
  Foundation Trust (65), University of Toronto (53), University of Texas
  System (47), University of California Irvine (46), Mayo Clinic (43),
  Heidelberg University (39), Harvard University (36).

## 7. Scope and limitations of this package

The two included scripts reproduce corpus descriptives, category-level
citation comparisons, annualised-citation tests, the high-impact decile
chi-square, and the institution counting/co-occurrence draft. Network-level
artefacts that depend on the raw address string, the parsed reference lists,
or VOSviewer/CiteSpace intermediate exports are retained as frozen
parameter snapshots in `results/network_snapshots.json` (country
co-authorship, keyword co-occurrence, CiteSpace cluster partition,
document co-citation, and fractional-counting sensitivity). The underlying
large intermediate exports and original full-field WoS records are available
from the corresponding author on reasonable request.

## 8. Licensing and attribution

- Code and curated thesaurus tables in this package: released under the
  [MIT License](LICENSE).
- Record metadata (titles, journals, identifiers, keywords, citation counts)
  are facts drawn from the Web of Science; rights in the underlying records
  remain with the respective publishers and Web of Science. This package does
  not redistribute abstracts or full text.
- If you use this package, cite the corresponding manuscript and record the
  export date (23 November 2026).

## 9. Contact

Corresponding author: Yaxiong Tang, MMed, Department of Urology, The First
People's Hospital of Neijiang, Sichuan 641000, China. Contact details are
given in the manuscript correspondence block.
