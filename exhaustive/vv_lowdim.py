"""Theorem 3 of the paper: exhaustive largest box-free vertex denominator for k queens, using only connected flats of
dimension <= DMAX (default 4). By the two-value lemma (paper, Lemma 6) every box-free point lies on a connected flat of dimension 3 or
4 (or on one for fewer queens, after merging coincident queens), so this is the full maximum of (G0') for k queens
given the maxima for smaller k.
Reads a class file in the engine's format (id, rank = codimension, orbit, mu, connected, parts x;y;d;a); the file is
only read. For each connected class without forced coincidence and of dimension <= DMAX: all coordinate sets T and
all b in {0,1}^T (virtual_vertices_fast.flat_dens, exact integer arithmetic with an exactness check). Also reports
the largest denominator among points inside the box [0,1]^2k (after an integer translation, which the flats allow).
Usage: python3 vv_lowdim.py K [CLASSFILE] [DMAX] [processes]
  CLASSFILE defaults to ../data/classes_q<K>.tsv (or .tsv.gz); for K = 8 use ../data/classes_q8_dim34.tsv.gz, the
  connected classes of dimension <= 4 extracted from the full list made by canon_flats.cpp (Mind37/eight-queens).
"""
import sys
import os
from itertools import combinations, product
from math import gcd, floor
from multiprocessing import Pool

import numpy as np

import virtual_vertices_fast as V


def inbox_max(N):
    """Largest denominator over the points z = P b / det that lie in the box [0,1]^2k (exact; fixings exactly 0 or 1).
    (An earlier version also allowed an integer translation into the box, which can leave the vertex set; the k = 8
    conclusion is unaffected because the box-free maximum, 21, bounds the in-box one.)"""
    n, d = N.shape
    k = n // 2
    best = 0
    Ts = np.array(list(combinations(range(n), d)), dtype=np.int64)
    Ms = N[Ts]
    dets = np.rint(np.linalg.det(Ms.astype(float))).astype(np.int64)
    ok = dets != 0
    Ts, Ms, dets = Ts[ok], Ms[ok], dets[ok]
    if not len(dets):
        return 0
    adj = np.rint(np.linalg.inv(Ms.astype(float)) * dets[:, None, None]).astype(np.int64)
    P = N[None, :, :] @ adj
    Bm = np.array(list(product((0, 1), repeat=d)), dtype=np.int64).T
    Z = P @ Bm  # (m, n, 2^d), numerators over det
    D = dets[:, None, None]
    # strict: the point itself (fixings exactly 0 or 1) must lie in [0,1]^2k; no translation
    sgn = np.sign(dets)[:, None, None]
    Zs = Z * sgn  # numerators over |det|
    Dabs = np.abs(D)
    fits = ((Zs >= 0) & (Zs <= Dabs)).all(axis=1)
    if not fits.any():
        return 0
    g = np.gcd.reduce(Z, axis=1)
    den = np.abs(dets)[:, None] // np.gcd(np.abs(dets)[:, None], g)
    return int(den[fits].max())


def work(item):
    cid, parts, k, dmax = item
    rows = V.equations(parts, k)
    N = V.int_null_basis(rows, 2 * k)
    d = N.shape[1]
    if d > dmax:
        return cid, d, 0, 0
    ds = V.flat_dens(N)
    return cid, d, (max(ds) if ds else 0), inbox_max(N)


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
