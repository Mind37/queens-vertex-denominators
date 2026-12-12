"""Paper, Section 5: beam search for large saturated minors by adding one queen at a time.

The discrete Fibonacci spiral is built by adding a queen on two lines through earlier queens. Here: keep the BEAM
best flats B for k - 1 queens; for each, try every way of adding queen k - 1 with two equations (type x/y/d/a,
partner queen) or one equation, and keep the BEAM best children, then hill-climb each kept child briefly (changing
equations). A flat is scored by its largest saturated minor over ALL coordinate sets T; only connected flats of
dimension <= 4 without coincident queens are kept (two-value lemma).
Calibration: must reach F_k on k <= 7 (known from the exhaustive runs). Reports, for every k, the best m against F_k,
the saturation index and the largest box-free denominator.
Usage: python3 grow_search.py KMAX [BEAM] [CLIMB] [seed]
"""
import sys
import random
from itertools import product, combinations
from multiprocessing import Pool

import numpy as np

from face_indices import int_kernel
from sat_search import eq_row, fib, max_box_free_den

DMAX = 4  # by the two-value lemma only flats of dimension 3 and 4 matter


def evaluate_flat(k, B):
    """Largest saturated minor over all coordinate sets T for the flat cut out by B: (m, T, N), or None if the flat is
    disconnected, forces two queens onto one square, or has dimension > DMAX."""
    parent = list(range(k))

    def f(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a
    for _, i, j in B:
        parent[f(i)] = f(j)
    if len({f(q) for q in range(k)}) != 1:
        return None
    rows = [eq_row(k, *e) for e in B]
    N = int_kernel(rows, 2 * k)
    d = len(N)
    if d > DMAX:
        return None
    for i in range(k):
        for j in range(i + 1, k):
            if all(v[i] == v[j] and v[k + i] == v[k + j] for v in N):
                return None
    A = np.array(N, dtype=float).T  # 2k x d
    Ts = np.array(list(combinations(range(2 * k), d)))
    dets = np.abs(np.rint(np.linalg.det(A[Ts])))
    i = int(np.argmax(dets))
    return int(dets[i]), list(map(int, Ts[i])), N


def mutate_eq(k, B, rng):
    B = list(B)
    idx = rng.randrange(len(B))
    kind, i, j = B[idx]
    if rng.random() < 0.4:
        kind = rng.choice("xyda")
    else:
        i, j = rng.sample(range(k), 2)
    B[idx] = (kind, i, j)
    return B


def shift(T, k_old):
    """Re-index fixings when a queen is appended: y-coordinates move up by one."""
    return [t if t < k_old else t + 1 for t in T]


def children(args):
    B, T, k_old = args
    k = k_old + 1
    new = k - 1
    out = []
    kinds = "xyda"
    for (t1, p1), (t2, p2) in product(product(kinds, range(new)), repeat=2):
        if (t1, p1) >= (t2, p2):
            continue
        B2 = B + [(t1, new, p1), (t2, new, p2)]
        e = evaluate_flat(k, B2)
        if e:
            out.append((e[0], B2, e[1]))
    for (t1, p1) in product(kinds, range(new)):
        B2 = B + [(t1, new, p1)]
        e = evaluate_flat(k, B2)
        if e:
            out.append((e[0], B2, e[1]))
    out.sort(key=lambda t: -t[0])
    return out[:20]


def climb(args):
    m, B, T, k, steps, seed = args
    rng = random.Random(seed)
    best = (m, B, T)
    cur = (m, B, T)
    for _ in range(steps):
        B2 = mutate_eq(k, cur[1], rng)
        e = evaluate_flat(k, B2)
        if e is None:
            continue
        if e[0] >= cur[0] or rng.random() < 0.02:
            cur = (e[0], B2, e[1])
            if cur[0] > best[0]:
                best = cur
    return best


def key(inst):
    return tuple(sorted(inst[1]))


def main():
    kmax = int(sys.argv[1])
    beam = int(sys.argv[2]) if len(sys.argv) > 2 else 30
    climb_steps = int(sys.argv[3]) if len(sys.argv) > 3 else 200
    seed = int(sys.argv[4]) if len(sys.argv) > 4 else 1
    # k = 2: two queens on one line, one fixing pinned: start from all one-equation instances
    pop = []
    for kind in "xyda":
        e = evaluate_flat(2, [(kind, 1, 0)])
        if e:
            pop.append((e[0], [(kind, 1, 0)], e[1]))
    with Pool() as p:
        for k in range(3, kmax + 1):
            kids = []
            for out in p.map(children, [(B, T, k - 1) for _, B, T in pop]):
                kids.extend(out)
            uniq = {}
            for m, B, T in kids:
                uniq.setdefault(key((m, B, T)), (m, B, T))
            kids = sorted(uniq.values(), key=lambda t: -t[0])[:beam]
            climbed = p.map(climb, [(m, B, T, k, climb_steps, seed * 100000 + k * 1000 + i)
                                    for i, (m, B, T) in enumerate(kids)])
            uniq = {}
            for inst in kids + climbed:
                uniq.setdefault(key(inst), inst)
            pop = sorted(uniq.values(), key=lambda t: -t[0])[:beam]
            m, B, T = pop[0]
            _, _, N = evaluate_flat(k, B)
            den = max_box_free_den(k, N, T)
            print(f"k = {k}: best saturated minor {m}, F_k = {fib(k)} {'VIOLATION' if m > fib(k) else 'ok'}; "
                  f"dim {len(N)}, largest box-free denominator {den}; "
                  f"beam top {[t[0] for t in pop[:6]]}", flush=True)
            if m > fib(k):
                print(f"   B = {B}\n   T = {T}", flush=True)


if __name__ == "__main__":
    main()
