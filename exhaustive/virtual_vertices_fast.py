"""Box-free vertex denominators of all connected flats, every coordinate set T (paper, Section 4 and Table 3).

Same quantity: for every connected flat F of the k-queen attack arrangement (queens on distinct squares), and every
set T of coordinates with values b in {0,1}^T such that F ∩ {z_T = b} is a single point, the denominator of that
point. The paper's Theorem 3 needs this to be at most F_k (it is, for k <= 7).

Two speedups:
1. One flat per symmetry class, read from data/classes_q<k>.tsv (canon_flats.cpp; group: queen permutations
   and the square's symmetries). Each symmetry is z -> Az + c with A a signed permutation and c integer, and it maps
   the 0/1 values on T to 0/1 values, so it preserves the set of vertex denominators. (Flats are invariant under
   translating all queens together, which absorbs the x -> 1 - x part.)
2. Integer arithmetic, vectorized over T and b: with an integer basis N of F (n x d) and M = N_T,
   z = N adj(M) b / det(M), so den(z) = |det M| / gcd(det M, entries of N adj(M) b). adj(M) is computed in floating
   point, rounded, and then verified exactly: M adj(M) = det(M) I in integers, else the script stops.

Usage: python3 virtual_vertices_fast.py K [processes]   (reads ../data/classes_q<K>.tsv or .tsv.gz; K <= 7)
"""
import sys
import os
from fractions import Fraction as Fr
from itertools import combinations, product
from math import gcd
from multiprocessing import Pool

import numpy as np
import gzip


def open_text(path):
    """Open a class file, plain or gzipped (path given without .gz is tried with it)."""
    if not os.path.exists(path) and os.path.exists(path + ".gz"):
        path += ".gz"
    return gzip.open(path, "rt") if path.endswith(".gz") else open(path)

FORMS = ((1, 0), (0, 1), (1, -1), (1, 1))  # x, y, x - y, x + y: the engine's family order


def fib(n):
    a, b = 0, 1
    for _ in range(n):
        a, b = b, a + b
    return a


def equations(parts, k):
    """Rows a(x_i - x_j) + b(y_i - y_j) for queens i < j equal in some family. Coordinates x_0..x_{k-1}, y_0.."""
    rows = []
    for t, labels in enumerate(parts):
        a, b = FORMS[t]
        for i, j in combinations(range(k), 2):
            if labels[i] == labels[j]:
                v = [0] * (2 * k)
                v[i], v[j], v[k + i], v[k + j] = a, -a, b, -b
                rows.append(v)
    return rows


def int_null_basis(rows, n):
    """Integer vectors spanning {z : rows z = 0} over Q (columns of an n x d array)."""
    M = [[Fr(x) for x in r] for r in rows]
    piv, r = [], 0
    for c in range(n):
        p = next((i for i in range(r, len(M)) if M[i][c] != 0), None)
        if p is None:
            continue
        M[r], M[p] = M[p], M[r]
        pv = M[r][c]
        M[r] = [x / pv for x in M[r]]
        for i in range(len(M)):
            if i != r and M[i][c] != 0:
                f = M[i][c]
                M[i] = [a - f * b for a, b in zip(M[i], M[r])]
        piv.append(c)
        r += 1
    basis = []
    for f in (c for c in range(n) if c not in piv):
        v = [Fr(0)] * n
        v[f] = Fr(1)
        for row, pc in zip(M, piv):
            v[pc] = -row[f]
        den = 1
        for x in v:
            den = den * x.denominator // gcd(den, x.denominator)
        basis.append([int(x * den) for x in v])
    return np.array(basis, dtype=np.int64).T


def flat_dens(N):
    """Set of denominators of the points F ∩ {z_T = b}, b in {0,1}^d, over all T with N_T invertible."""
    n, d = N.shape
    Ts = np.array(list(combinations(range(n), d)), dtype=np.int64)  # (m, d)
    Ms = N[Ts]  # (m, d, d), rows indexed by T
    dets = np.rint(np.linalg.det(Ms.astype(float))).astype(np.int64)
    ok = dets != 0
    Ts, Ms, dets = Ts[ok], Ms[ok], dets[ok]
    if len(dets) == 0:
        return set()
    adj = np.rint(np.linalg.inv(Ms.astype(float)) * dets[:, None, None]).astype(np.int64)
    eye = np.eye(d, dtype=np.int64)
    if not np.array_equal(Ms @ adj, dets[:, None, None] * eye):
        raise SystemExit("adjugate not exact")
    P = N[None, :, :] @ adj  # (m, n, d): z = P b / det
    B = np.array(list(product((0, 1), repeat=d)), dtype=np.int64).T  # (d, 2^d)
    Z = P @ B  # (m, n, 2^d)
    g = np.gcd.reduce(Z, axis=1)  # (m, 2^d)
    D = np.abs(dets)[:, None]
    den = D // np.gcd(D, g)
    return set(np.unique(den).tolist())


def work(item):
    cid, parts, k = item
    N = int_null_basis(equations(parts, k), 2 * k)
    return cid, N.shape[1], flat_dens(N)


def classes(k):
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                        f"../data/classes_q{k}.tsv")
    out = []
    for line in open_text(path):
        if line.startswith("#"):
            continue
        cid, rank, orbit, mu, conn, parts = line.rstrip("\n").split("\t")
        parts = parts.split(";")
        if conn != "1":
            continue
        if any(parts[0][i] == parts[0][j] and parts[1][i] == parts[1][j] for i, j in combinations(range(k), 2)):
            continue  # two queens on one square: a flat for fewer queens
        out.append((int(cid), parts, k, int(orbit)))
    return out


def main():
    k = int(sys.argv[1])
    procs = int(sys.argv[2]) if len(sys.argv) > 2 else os.cpu_count()
    cl = classes(k)
    orbit = {c[0]: c[3] for c in cl}
    mx, allv, worst, done = 0, set(), [], 0
    with Pool(procs) as pool:
        for cid, d, ds in pool.imap_unordered(work, [c[:3] for c in cl], chunksize=4):
            done += 1
            if ds:
                m = max(ds)
                allv |= ds
                if m > mx:
                    mx, worst = m, [cid]
                elif m == mx:
                    worst.append(cid)
            if done % max(1, len(cl) // 20) == 0:
                print(f"  {done}/{len(cl)} classes, max so far {mx}", file=sys.stderr, flush=True)
    print(f"k = {k}: {len(cl)} connected flat classes ({sum(orbit.values())} flats); largest box-free vertex "
          f"denominator {mx}, F_k = {fib(k)}: {'ok' if mx <= fib(k) else 'EXCEEDS'}; denominators {sorted(allv)}; "
          f"attained by classes {sorted(worst)[:10]}", flush=True)


if __name__ == "__main__":
    main()
