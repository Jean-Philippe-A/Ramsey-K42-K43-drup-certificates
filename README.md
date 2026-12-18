# Unconditional DRUP Certification of K42 → K43 Ramsey Multiplicity Liftings (E ≤ 2)

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25140474.svg)](https://doi.org/10.5281/zenodo.25140474)
[![Zero-Trust DRUP Audit](https://github.com/Jean-Philippe-A/Ramsey-K42-K43-drup-certificates/actions/workflows/verify.yml/badge.svg)](https://github.com/Jean-Philippe-A/Ramsey-K42-K43-drup-certificates/actions/workflows/verify.yml)
[![License: CC BY 4.0](https://img.shields.io/badge/License-CC_BY_4.0-lightgrey.svg)](https://creativecommons.org/licenses/by/4.0/)

Companion verification repository for the preprint and formal proof archive certifying all 1-vertex liftings `K42 → K43` with `E(G) ≤ 2` monochromatic `K5` subgraphs over the McKay–Radziszowski catalog `M_42` (656 known `(5,5,42)`-graphs, 328 complementation pairs), with **zero degree assumptions** (no use of `R(4,5) = 25`).

---

## Main Certified Results (English)

1. **Universal obstruction at E ≤ 1:** None of the 656 graphs in `M_42` extends to `K43` with `E(G) ≤ 1`. Consequently, the McKay–Radziszowski 656-graph completeness conjecture implies `E_min(K43) = 2`.
2. **Exact 652 / 4 partition at E = 2:** 326 / 328 classes (652 oriented graphs) decompose directly into three pairwise-disjoint 42-variable 4-CNF unsatisfiable `K4`-cores (`E ≥ 3`); only `McKay #042` and `McKay #256` (4 oriented graphs) extend to `E = 2` (2 crowns each).
3. **Closed (2 ↔ 2) algebraic duality:** Up to isomorphism and color inversion, these extensions yield **2 non-isomorphic K43 (E = 2) classes** (`Classe_00` with `deg_R = 20^20 21^10 22^13` and `Classe_01` with `deg_R = 20^19 21^10 22^14`), both having `|Aut(G)| = 2`, `T_mono = 2,876`, and `|Q1 ∩ Q2| = 4`, whose common-vertex deletions map back exclusively into `{McKay #042, McKay #256}`.
4. **Unconditional 2-Star rigidity (2^83 states):** Across canonical 83-edge `2-Star` neighborhoods covering both conflicts, neither class admits any recoloring with `E ≤ 1`.

## Résumé des résultats certifiés (Français)

Ce dépôt accompagne l'archive Zenodo certifiant par **996 preuves formelles DRUP** (`131 062` inférences RUP élémentaires, sans hypothèse de degré) que :
1. Aucun des 656 graphes `(5,5,42)` connus ne s'étend à `K43` avec `E ≤ 1`.
2. Exactement 326 / 328 classes possèdent trois noyaux 4-CNF disjoints à 42 variables forçant `E ≥ 3`, tandis que seules `McKay #042` et `McKay #256` s'étendent à `E = 2` (2 couronnes chacune).
3. Ces extensions se ferment en exactement 2 classes non-isomorphes sur `K43` (`Classe_00` et `Classe_01`, `|Aut| = 2`, `|Q1 ∩ Q2| = 4`), toutes deux inconditionnellement rigides (`E ≥ 2`) sur leurs voisinages `2-Star` à 83 variables libres.

---

## Repository Contents

* `ramsey_K42_K43_DRUP_public.pdf` — Preprint manuscript in English (with bilingual EN/FR abstract).
* `ramsey_K42_K43_DRUP_public_FR.pdf` — Full preprint manuscript in French.
* `certificat_formel_ramsey_K42_K43_DRAT.zip` — Self-contained formal archive (996 `.cnf`/`.drat` proof pairs, `manifest_theoreme_K42_K43.json`, `graphs/Classe_00_N43_E2.json`, `graphs/Classe_01_N43_E2.json`, and `r55_42some.g6`).
* `verify_archive.py` — Standalone Python 3 Zero-Trust RUP and graph-isomorphism verifier (standard library only).
* `CITATION.cff` — Bibliographic citation metadata.

---

## Zero-Trust Verification (No External Dependencies)

`verify_archive.py` uses only the Python 3 standard library (no SAT solver or external package required). It checks all SHA-256 digests, verifies the exact `S_43` automorphisms and `S_42` vertex-deletion bijections, and audits all 996 DRUP refutations (131,062 RUP steps) directly from the `.zip` archive:

```bash
python3 verify_archive.py certificat_formel_ramsey_K42_K43_DRAT.zip
```

Any individual `.cnf` + `.drat` pair inside `mckay_cores/`, `completeness/`, or `rigidity_2star/` can also be verified with [`drat-trim`](https://github.com/marijnheule/drat-trim):

```bash
drat-trim mckay_cores/mckay_001_core1.cnf mckay_cores/mckay_001_core1.drat
```

---

## Cryptographic Integrity Digests (SHA-256)

| File | Size / Scope | SHA-256 Digest |
| :--- | :--- | :--- |
| `certificat_formel_ramsey_K42_K43_DRAT.zip` | `2.32 MB` (996 CNF/DRAT pairs) | `642fd49f2cd55be94fe91101cd539ec76f1951e509b7ae7154a911adcda6c17a` |
| `manifest_theoreme_K42_K43.json` | Master JSON manifest inside `.zip` | `669afb8e57f1d1dc95258317db14719f2e00b3f01cb97cfce49e3b3a41011b6b` |
| `r55_42some.g6` | 328 McKay representatives | `067902e853d87b49...` *(full 64-hex in manifest)* |

## License & Citation

Manuscripts and proof certificates are released under **CC-BY-4.0** (verification script dual-licensed under MIT / CC-BY-4.0). Please cite via `CITATION.cff` or the Zenodo deposit: [10.5281/zenodo.25140474](https://doi.org/10.5281/zenodo.25140474).
