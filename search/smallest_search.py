"""Paper, Section 5: the smallest k with a vertex denominator above F_k.

k <= 7 is settled (exhaustive, virtual_vertices_fast.py). For k = 8, 9, 10: hill-climb connected flats of dimension
<= 4 (scored by the largest saturated minor over all coordinate sets, grow_search.evaluate_flat), from seeds
  - the k = 11 flat with minor 109 with queens deleted (re-linked by a random equation if needed),
  - the k = 10 instance of the second review, under every diagonal/antidiagonal choice,
  - random dimension-3 flats grown queen by queen, each new queen on two random lines.
Any flat with minor > F_k is then checked exactly for an in-box vertex (sat_search.max_box_free_den gives the
box-free maximum; the in-box test is in check_inbox).
Usage: python3 smallest_search.py K RESTARTS STEPS [seed]
"""
import sys
import random
from itertools import product, combinations
from fractions import Fraction
from math import gcd
from multiprocessing import Pool

from grow_search import evaluate_flat, mutate_eq
from sat_search import fib

K11 = [('x', 3, 2), ('x', 5, 4), ('x', 7, 6), ('x', 9, 8), ('y', 10, 4), ('y', 2, 6), ('y', 8, 1), ('y', 9, 3),
       ('d', 0, 5), ('a', 1, 7), ('a', 10, 8), ('a', 3, 5), ('d', 2, 7), ('a', 2, 9), ('d', 4, 9), ('d', 6, 8),
       ('d', 10, 1), ('a', 0, 4)]
R10 = dict(Ex=[(3, 2), (5, 4), (7, 6), (9, 8)], Ey=[(4, 0), (6, 2), (7, 5), (8, 1), (9, 3)],
           D=[(0, 5), (1, 7), (0, 8), (3, 5), (2, 7), (2, 9), (4, 9), (6, 8)])


def delete_queens(B, k_old, gone, rng):
    keep = [q for q in range(k_old) if q not in gone]
    ren = {q: i for i, q in enumerate(keep)}
    B2 = [(t, ren[i], ren[j]) for t, i, j in B if i in ren and j in ren]
    return B2


def seeds(k, rng):
    out = []
    # deletions from the 109 flat
    for gone in combinations(range(11), 11 - k):
        out.append(delete_queens(K11, 11, set(gone), rng))
    # review's k = 10 instance, all slope choices
    if k == 10:
        base = [('x', i, j) for i, j in R10['Ex']] + [('y', i, j) for i, j in R10['Ey']]
        for sl in product('da', repeat=len(R10['D'])):
            out.append(base + [(s, i, j) for s, (i, j) in zip(sl, R10['D'])])
    return out


def repair_seed(k, B, rng, tries=200):
    """Add random equations until the flat is valid (connected, dim <= 4, no coincidence)."""
    for _ in range(tries):
        e = evaluate_flat(k, B)
        if e:
            return B, e
        i, j = rng.sample(range(k), 2)
        B = B + [(rng.choice('xyda'), i, j)]
    return None, None


def climb(args):
    k, B, steps, seed = args
    rng = random.Random(seed)
    B, e = repair_seed(k, B, rng)
    if B is None:
        return (0, None, None)
    cur = (e[0], B, e[1])
    best = cur
    for _ in range(steps):
        B2 = mutate_eq(k, cur[1], rng)
        if rng.random() < 0.1:
            i, j = rng.sample(range(k), 2)
            B2 = B2 + [(rng.choice('xyda'), i, j)]
        elif rng.random() < 0.1 and len(B2) > k:
            B2 = B2[:rng.randrange(len(B2))] + B2[rng.randrange(len(B2)) + 1:]
        e = evaluate_flat(k, B2)
        if e is None:
            continue
        if e[0] >= cur[0] or rng.random() < 0.03:
            cur = (e[0], B2, e[1])
            if cur[0] > best[0]:
                best = cur
    return best


def check_inbox(k, B, T):
    """Largest denominator over b in {0,1}^T of the points of the flat that lie in [0,1]^2k (exact)."""
    from grow_search import evaluate_flat as ev
    _, _, N = ev(k, B)
    d = len(T)
    M = [[Fraction(v[t]) for v in N] for t in T]
    A = [row[:] + [Fraction(int(i == j)) for j in range(d)] for i, row in enumerate(M)]
    for c in range(d):
        p = next(r for r in range(c, d) if A[r][c] != 0)
        A[c], A[p] = A[p], A[c]
        A[c] = [x / A[c][c] for x in A[c]]
        for r in range(d):
            if r != c and A[r][c] != 0:
                f = A[r][c]
                A[r] = [x - f * y for x, y in zip(A[r], A[c])]
    inv = [row[d:] for row in A]
    best = 0
    for b in product((0, 1), repeat=d):
        coef = [sum(inv[j][t] * b[t] for t in range(d)) for j in range(d)]
        z = [sum(N[j][r] * coef[j] for j in range(d)) for r in range(2 * k)]
        # translate by integers so that the minimum x and minimum y are in [0, 1)
        import math
        dx = -math.floor(min(z[:k]))
        dy = -math.floor(min(z[k:]))
        z = [v + (dx if r < k else dy) for r, v in enumerate(z)]
        if all(0 <= v <= 1 for v in z):
            den = 1
            for v in z:
                den = den * v.denominator // gcd(den, v.denominator)
            best = max(best, den)
    return best


def main():
    k, restarts, steps = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])
    seed = int(sys.argv[4]) if len(sys.argv) > 4 else 1
    rng = random.Random(seed)
    S = seeds(k, rng)
    rng.shuffle(S)
    S = S[:restarts // 2]
    while len(S) < restarts:  # random seeds grown like a spiral: each new queen on two random lines (dimension 3)
        B = [(rng.choice('xyda'), 1, 0)]
        for q in range(2, k):
            for _ in range(100):  # keep the partial flat valid (connected, dimension 3, no coincidence)
                a, b = rng.choice(range(q)), rng.choice(range(q))
                cand = B + [(rng.choice('xyda'), q, a), (rng.choice('xyda'), q, b)]
                if evaluate_flat(q + 1, cand):
                    B = cand
                    break
            else:
                break
        if len({i for e in B for i in e[1:]}) == k:
            S.append(B)
    with Pool() as p:
        res = p.map(climb, [(k, B, steps, seed * 100000 + i) for i, B in enumerate(S)])
    res = [r for r in res if r[1] is not None]
    res.sort(key=lambda r: -r[0])
    m, B, T = res[0]
    inbox = check_inbox(k, B, T) if m > fib(k) else None
    print(f"k = {k}: largest saturated minor {m}, F_k = {fib(k)} {'EXCEEDS' if m > fib(k) else 'ok'}"
          f"{'' if inbox is None else f'; largest in-box denominator for that T: {inbox}'}; "
          f"top {[r[0] for r in res[:8]]}", flush=True)
    if m > fib(k):
        print(f"   B = {B}\n   T = {T}", flush=True)


if __name__ == "__main__":
    main()
