"""Theorem 3 of the paper: exhaustive largest box-free vertex denominator for k queens, using only connected flats of
dimension <= DMAX (default 4). By the two-value lemma (paper, Lemma 6) every box-free point lies on a connected flat of dimension 3 or
4 (or on one for fewer queens, after merging coincident queens), so this is the full maximum of (G0') for k queens
given the maxima for smaller k.
Reads a class file in the engine's format (id, rank = codimension, orbit, mu, connected, parts x;y;d;a); the file is
only read. For each connected class without forced coincidence and of dimension <= DMAX: all coordinate sets T and
all b in {0,1}^T, in pure integer arithmetic (exact_dens: determinants and adjugates by the permutation
expansion, with an explicit overflow bound; no floating point). Also reports
the largest denominator among points inside the box [0,1]^2k (after an integer translation, which the flats allow).
Usage: python3 vv_lowdim.py K [CLASSFILE] [DMAX] [processes]
  CLASSFILE defaults to ../data/classes_q<K>.tsv (or .tsv.gz); for K = 8 use ../data/classes_q8_dim34.tsv.gz, the
  connected classes of dimension <= 4 extracted from the full list made by canon_flats.cpp (Mind37/eight-queens).
"""
import sys
import os
from itertools import combinations, product, permutations
from math import factorial
from math import gcd, floor
from multiprocessing import Pool

import numpy as np

import virtual_vertices_fast as V


def _perm_det(Ms):
    """Exact determinants of a stack of small integer matrices (shape (m, d, d), d <= 4) by the permutation
    expansion: sums of signed products of int64 entries, no floating point."""
    m, d, _ = Ms.shape
    if d == 0:
        return np.ones(m, dtype=np.int64)
    total = np.zeros(m, dtype=np.int64)
    for perm in permutations(range(d)):
        inv = sum(1 for i in range(d) for j in range(i + 1, d) if perm[i] > perm[j])
        term = np.ones(m, dtype=np.int64)
        for i in range(d):
            term = term * Ms[:, i, perm[i]]
        total += -term if inv % 2 else term
    return total


def exact_dens(N):
    """(largest box-free denominator, largest in-box denominator) over all coordinate sets T and b in {0,1}^T for
    the flat with integer basis N (n x d, d <= 4). Pure integer arithmetic: determinants and adjugates by the
    permutation expansion, overflow excluded by an explicit bound, M adj(M) = det(M) I checked."""
    n, d = N.shape
    B = int(np.abs(N).max())
    if d * factorial(d) * max(B, 1) ** d >= 2 ** 62:
        raise SystemExit(f"entries too large for exact int64 arithmetic: max |N| = {B}, d = {d}")
    Ts = np.array(list(combinations(range(n), d)), dtype=np.int64)
    Ms = N[Ts]  # (m, d, d)
    dets = _perm_det(Ms)
    ok = dets != 0
    Ts, Ms, dets = Ts[ok], Ms[ok], dets[ok]
    if not len(dets):
        return 0, 0
    m = len(dets)
    adj = np.zeros((m, d, d), dtype=np.int64)
    for i in range(d):
        for j in range(d):
            rows = [r for r in range(d) if r != i]
            cols = [c for c in range(d) if c != j]
            minor = Ms[:, rows][:, :, cols]
            adj[:, j, i] = (-1) ** (i + j) * _perm_det(minor)
    if not np.array_equal(Ms @ adj, dets[:, None, None] * np.eye(d, dtype=np.int64)[None]):
        raise SystemExit("adjugate check failed")
    P = N[None, :, :] @ adj  # z = P b / det
    Bm = np.array(list(product((0, 1), repeat=d)), dtype=np.int64).T
    Z = P @ Bm  # (m, n, 2^d), numerators over det
    g = np.gcd.reduce(Z, axis=1)
    D = np.abs(dets)[:, None]
    den = D // np.gcd(D, g)
    sgn = np.sign(dets)[:, None, None]
    fits = ((Z * sgn >= 0) & (Z * sgn <= D[:, :, None])).all(axis=1)  # the point itself lies in [0,1]^2k
    return int(den.max()), int(den[fits].max()) if fits.any() else 0


def work(item):
    cid, parts, k, dmax = item
    rows = V.equations(parts, k)
    N = V.int_null_basis(rows, 2 * k)
    d = N.shape[1]
    if d > dmax:
        return cid, d, 0, 0
    mf, mb = exact_dens(N)
    return cid, d, mf, mb


def classes(k, path, dmax):
    for line in V.open_text(path):
        if line.startswith("#"):
            continue
        cid, rank, orbit, mu, conn, parts = line.rstrip("\n").split("\t")
        if conn != "1" or 2 * k - int(rank) > dmax:
            continue
        parts = parts.split(";")
        if any(parts[0][i] == parts[0][j] and parts[1][i] == parts[1][j] for i, j in combinations(range(k), 2)):
            continue
        yield int(cid), parts, k, dmax


def main():
    k = int(sys.argv[1])
    path = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                                              f"../data/classes_q{k}.tsv")
    dmax = int(sys.argv[3]) if len(sys.argv) > 3 else 4
    procs = int(sys.argv[4]) if len(sys.argv) > 4 else os.cpu_count()
    mx, mxbox, done, arg, argbox = 0, 0, 0, None, None
    with Pool(procs) as pool:
        for cid, d, m, mb in pool.imap_unordered(work, classes(k, path, dmax), chunksize=64):
            done += 1
            if m > mx:
                mx, arg = m, cid
            if mb > mxbox:
                mxbox, argbox = mb, cid
            if done % 100000 == 0:
                print(f"  {done} classes, box-free max {mx}, in-box max {mxbox}", file=sys.stderr, flush=True)
    print(f"k = {k}: {done} connected classes of dimension <= {dmax} without coincidences; largest box-free "
          f"denominator {mx} (class {arg}); largest in-box denominator {mxbox} (class {argbox}); "
          f"F_k = {V.fib(k)}", flush=True)


if __name__ == "__main__":
    main()
