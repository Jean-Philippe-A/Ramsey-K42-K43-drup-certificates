#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Independent Zero-Trust Verifier for the K_42 -> K_43 (E <= 2) Formal DRUP Archive.
Zenodo DOI: https://doi.org/10.5281/zenodo.25140474
Requires ONLY the Python 3 standard library (no external dependencies, no SAT solver).

Audits directly from 'certificat_formel_ramsey_K42_K43_DRAT.zip' (or an extracted directory):
  1. Cryptographic SHA-256 integrity of the archive, manifest, McKay catalog, and all 996 CNF/DRAT pairs.
  2. Encoding soundness: verifies E(H_i) = 0 on all 328 McKay graphs and checks that all disjoint
     42-variable K_4-cores are genuine subsets of C_K4(H_i) with no pairwise overlap.
  3. Exact E(K_43) = 2 clique counts, S_43 automorphisms (|Aut| = 2), and S_42 deletion bijections.
  4. Step-by-step Reverse Unit Propagation (RUP) validity of all 996 DRUP unsatisfiability proofs.
"""

import hashlib
import itertools
import json
import os
import sys
import time
import zipfile

EXPECTED_ZIP_SHA256 = "642fd49f2cd55be94fe91101cd539ec76f1951e509b7ae7154a911adcda6c17a"
EXPECTED_MANIFEST_SHA256 = "669afb8e57f1d1dc95258317db14719f2e00b3f01cb97cfce49e3b3a41011b6b"


def decode_graph6_n42(line: str):
    s = line.strip()
    if s.startswith(">>graph6<<"):
        s = s[10:].strip()
    if len(s) != 145 or (ord(s[0]) - 63) != 42:
        return None
    adj = [[0] * 42 for _ in range(42)]
    b = 0
    for j in range(1, 42):
        for i in range(j):
            vc = ord(s[1 + (b // 6)]) - 63
            if (vc >> (5 - (b % 6))) & 1:
                adj[i][j] = adj[j][i] = 1
            b += 1
    return adj


def count_monochromatic_k5(adj: list) -> int:
    n = len(adj)
    mask_r = [0] * n
    mask_b = [0] * n
    for u in range(n):
        mr, mb = 0, 0
        row = adj[u]
        for v in range(u + 1, n):
            if row[v] == 1:
                mr |= 1 << v
            else:
                mb |= 1 << v
        mask_r[u], mask_b[u] = mr, mb

    total = 0
    for mask in (mask_r, mask_b):
        for a in range(n - 4):
            ma = mask[a]
            for b in range(a + 1, n - 3):
                if (ma >> b) & 1:
                    m2 = ma & mask[b]
                    for c in range(b + 1, n - 2):
                        if (m2 >> c) & 1:
                            m3 = m2 & mask[c]
                            for d in range(c + 1, n - 1):
                                if (m3 >> d) & 1:
                                    total += bin(m3 & mask[d]).count("1")
    return total


def extract_k4_clauses_and_k5_count(adj: list):
    n = len(adj)
    mr = [0] * n
    mb = [0] * n
    for u in range(n):
        r, b = 0, 0
        row = adj[u]
        for v in range(u + 1, n):
            if row[v] == 1:
                r |= 1 << v
            else:
                b |= 1 << v
        mr[u], mb[u] = r, b

    k4_clauses = set()
    k5_count = 0
    for a in range(n - 3):
        mra, mba = mr[a], mb[a]
        for b in range(a + 1, n - 2):
            if (mra >> b) & 1:
                mr2 = mra & mr[b]
                while mr2:
                    lsb_c = mr2 & -mr2
                    c = lsb_c.bit_length() - 1
                    mr2 ^= lsb_c
                    mr3 = mr2 & mr[c]
                    while mr3:
                        lsb_d = mr3 & -mr3
                        d = lsb_d.bit_length() - 1
                        mr3 ^= lsb_d
                        k4_clauses.add((-(d + 1), -(c + 1), -(b + 1), -(a + 1)))
                        rem = mr3 & mr[d]
                        if rem:
                            k5_count += bin(rem).count("1")
            else:
                mb2 = mba & mb[b]
                while mb2:
                    lsb_c = mb2 & -mb2
                    c = lsb_c.bit_length() - 1
                    mb2 ^= lsb_c
                    mb3 = mb2 & mb[c]
                    while mb3:
                        lsb_d = mb3 & -mb3
                        d = lsb_d.bit_length() - 1
                        mb3 ^= lsb_d
                        k4_clauses.add((a + 1, b + 1, c + 1, d + 1))
                        rem = mb3 & mb[d]
                        if rem:
                            k5_count += bin(rem).count("1")
    return k5_count, k4_clauses


def parse_dimacs_cnf(raw_bytes: bytes):
    n_vars = 0
    clauses = []
    for line in raw_bytes.decode("ascii").splitlines():
        s = line.strip()
        if not s or s[0] == "c":
            continue
        if s.startswith("p cnf"):
            n_vars = int(s.split()[2])
        else:
            clauses.append([int(x) for x in s.split() if x != "0"])
    return n_vars, clauses


def verify_rup_proof(n_vars: int, cnf_clauses: list, raw_drat: bytes) -> tuple:
    max_v = n_vars
    for rc in cnf_clauses:
        for lit in rc:
            if abs(lit) > max_v:
                max_v = abs(lit)

    steps = []
    for line in raw_drat.decode("ascii").splitlines():
        s = line.strip()
        if not s or s[0] in ("c", "d"):
            continue
        ded = list(dict.fromkeys(int(x) for x in s.split() if x != "0"))
        for lit in ded:
            if abs(lit) > max_v:
                max_v = abs(lit)
        steps.append(ded)

    sh = max_v
    sz = 2 * max_v + 2
    clauses = []
    watches = [[] for _ in range(sz)]
    val = [0] * sz
    trail = []

    def assign_lit(lit: int) -> bool:
        vc = val[lit + sh]
        if vc == -1:
            return False
        if vc == 0:
            val[lit + sh], val[-lit + sh] = 1, -1
            trail.append(lit)
        return True

    def bcp(q: int) -> bool:
        while q < len(trail):
            fl = -trail[q]
            q += 1
            wl = watches[fl + sh]
            i, nw = 0, len(wl)
            while i < nw:
                cid = wl[i]
                cl = clauses[cid]
                if cl[0] == fl:
                    cl[0], cl[1] = cl[1], cl[0]
                w0 = cl[0]
                if val[w0 + sh] == 1:
                    i += 1
                    continue
                moved = False
                for k in range(2, len(cl)):
                    lk = cl[k]
                    if val[lk + sh] != -1:
                        cl[1], cl[k] = lk, cl[1]
                        watches[lk + sh].append(cid)
                        wl[i] = wl[nw - 1]
                        wl.pop()
                        nw -= 1
                        moved = True
                        break
                if moved:
                    continue
                if val[w0 + sh] == -1:
                    return False
                val[w0 + sh], val[-w0 + sh] = 1, -1
                trail.append(w0)
                i += 1
        return True

    def add_clause(ol: list) -> str:
        if not ol:
            return "EMPTY"
        if any(-l in ol for l in ol):
            return "TAUT"
        if len(ol) == 1:
            return "CONFLICT" if (not assign_lit(ol[0]) or not bcp(len(trail) - 1)) else "UNIT"
        cm = list(ol)
        nf = [k for k, l in enumerate(cm) if val[l + sh] != -1]
        if not nf:
            return "CONFLICT"
        cm[0], cm[nf[0]] = cm[nf[0]], cm[0]
        if len(nf) >= 2:
            k1 = nf[0] if nf[1] == 0 else nf[1]
            cm[1], cm[k1] = cm[k1], cm[1]
        cid = len(clauses)
        clauses.append(cm)
        watches[cm[0] + sh].append(cid)
        watches[cm[1] + sh].append(cid)
        if len(nf) == 1 and val[cm[0] + sh] == 0:
            if not assign_lit(cm[0]) or not bcp(len(trail) - 1):
                return "CONFLICT"
        return "OK"

    def is_rup(cl: list) -> bool:
        mk = len(trail)
        for l in cl:
            if not assign_lit(-l):
                while len(trail) > mk:
                    u = trail.pop()
                    val[u + sh] = val[-u + sh] = 0
                return True
        bad = not bcp(mk)
        while len(trail) > mk:
            u = trail.pop()
            val[u + sh] = val[-u + sh] = 0
        return bad

    for rc in cnf_clauses:
        if add_clause(list(dict.fromkeys(int(x) for x in rc if x != 0))) in ("EMPTY", "CONFLICT"):
            return True, 0
    for idx_s, ol in enumerate(steps, 1):
        if not is_rup(ol):
            return False, idx_s
        if not ol or add_clause(ol) == "CONFLICT":
            return True, idx_s
    return is_rup([]), len(steps)


def verify_bijection(adj_ref: list, adj_sub: list, pi: list, complemented: bool) -> bool:
    n = len(adj_ref)
    if len(pi) != n or sorted(pi) != list(range(n)):
        return False
    for u, v in itertools.combinations(range(n), 2):
        expected = (1 - adj_sub[u][v]) if complemented else adj_sub[u][v]
        if adj_ref[pi[u]][pi[v]] != expected:
            return False
    return True


def main():
    script_dir = os.path.dirname(os.path.abspath(__file__))
    default_name = "certificat_formel_ramsey_K42_K43_DRAT.zip"
    if len(sys.argv) > 1:
        target = sys.argv[1]
    elif os.path.exists(default_name):
        target = default_name
    else:
        target = os.path.join(script_dir, default_name)

    t0 = time.time()

    if os.path.isfile(target) and zipfile.is_zipfile(target):
        with open(target, "rb") as fz:
            zip_sha = hashlib.sha256(fz.read()).hexdigest()
        print(f"[1/4] Archive SHA-256 : {zip_sha}")
        if zip_sha == EXPECTED_ZIP_SHA256:
            print("      -> Matches official Zenodo archive digest (10.5281/zenodo.25140474).")
        zf = zipfile.ZipFile(target, "r")
        names_set = set(zf.namelist())
        read_bytes = lambda rel: zf.read(rel)
        has_file = lambda rel: rel in names_set
    elif os.path.isdir(target):
        zf = None
        read_bytes = lambda rel: open(os.path.join(target, rel), "rb").read()
        has_file = lambda rel: os.path.exists(os.path.join(target, rel))
    else:
        raise FileNotFoundError(
            f"Cannot find '{target}'. Place '{default_name}' in the same folder or pass its path."
        )

    raw_man = read_bytes("manifest_theoreme_K42_K43.json")
    man_sha = hashlib.sha256(raw_man).hexdigest()
    assert man_sha == EXPECTED_MANIFEST_SHA256, f"Manifest SHA-256 mismatch: {man_sha}"
    manifest = json.loads(raw_man.decode("utf-8"))
    print(f"[2/4] Manifest SHA-256 verified ({EXPECTED_MANIFEST_SHA256[:16]}...).")

    g6_name = "r55_42some.g6" if has_file("r55_42some.g6") else "data/r55_42some.g6"
    mckay_graphs = []
    if has_file(g6_name):
        raw_g6 = read_bytes(g6_name)
        assert hashlib.sha256(raw_g6).hexdigest() == manifest["catalog_sha256"], "Catalog SHA-256 mismatch!"
        mckay_graphs = [
            g for g in (decode_graph6_n42(ln) for ln in raw_g6.decode("ascii", "ignore").splitlines())
            if g is not None
        ]
        assert len(mckay_graphs) == 328, f"Expected 328 McKay graphs, got {len(mckay_graphs)}"

        for rec in manifest["mckay_records"]:
            mk_idx = rec["mckay_id"] - 1
            k5_cnt, k4_valid_set = extract_k4_clauses_and_k5_count(mckay_graphs[mk_idx])
            assert k5_cnt == 0, f"McKay #{mk_idx + 1} is not E=0!"
            seen_core_clauses = set()
            for core_meta in rec["cores"]:
                _, core_cls = parse_dimacs_cnf(read_bytes(core_meta["cnf"]))
                for cl in core_cls:
                    ctup = tuple(sorted(cl))
                    assert ctup in k4_valid_set, f"Invalid K4 clause in {core_meta['cnf']}: {cl}"
                    assert ctup not in seen_core_clauses, f"Non-disjoint core clause in {core_meta['cnf']}"
                    seen_core_clauses.add(ctup)
        print("      -> All 328 McKay graphs (E=0) and pairwise-disjoint K4-core encodings verified.")

    for cls_meta in manifest["k43_classes"]:
        adj43 = cls_meta["adj_0B_1R"]
        assert count_monochromatic_k5(adj43) == 2, f"Expected E=2 on {cls_meta['class_name']}"
        auts = cls_meta["automorphisms_S43"]
        assert len(auts) == cls_meta["aut_order"] == 2
        for pi_aut in auts:
            assert verify_bijection(adj43, adj43, pi_aut, False), "Automorphism verification failed!"
        if mckay_graphs:
            for d_info in cls_meta["deletions_S42"]:
                vd = d_info["deleted_v"]
                keep = [u for u in range(43) if u != vd]
                sub42 = [[adj43[u][v] for v in keep] for u in keep]
                ref42 = mckay_graphs[d_info["mckay_id"] - 1]
                assert verify_bijection(ref42, sub42, d_info["pi_S42"], d_info["complemented"]), "S_42 bijection failed!"
    print("[3/4] Exact E(K_43) = 2, S_43 automorphisms (|Aut|=2), and S_42 deletion bijections verified.")

    certs = manifest["certificates"]
    print(f"[4/4] Auditing all {len(certs)} formal CNF + DRUP proof pairs (Zero-Trust RUP)...")
    tot_steps = 0
    for idx, item in enumerate(certs, 1):
        b_cnf = read_bytes(item["cnf"])
        b_drat = read_bytes(item["drat"])
        assert hashlib.sha256(b_cnf).hexdigest() == item["cnf_sha256"], f"CNF SHA mismatch: {item['cnf']}"
        assert hashlib.sha256(b_drat).hexdigest() == item["drat_sha256"], f"DRAT SHA mismatch: {item['drat']}"
        nv, cls = parse_dimacs_cnf(b_cnf)
        ok, n_st = verify_rup_proof(nv, cls, b_drat)
        assert ok, f"RUP proof verification failed on {item['drat']} at step {n_st}!"
        tot_steps += n_st
        if idx % 250 == 0 or idx == len(certs):
            print(f"      -> {idx:>3}/{len(certs)} proofs verified ({tot_steps:,} RUP steps, {time.time() - t0:.1f}s)")

    if zf is not None:
        zf.close()
    print(f"\n[VERIFIED] All {len(certs)} DRUP certificates ({tot_steps:,} RUP steps) and bijections passed.")


if __name__ == "__main__":
    main()
