"""Paper, Section 5: adversarial search on the saturated minor itself, the quantity in (H1).

An instance is a set B of queen-line equations (column x_i = x_j, row y_i = y_j, diagonal x_i - y_i = x_j - y_j,
antidiagonal x_i + y_i = x_j + y_j) and a set T of fixed coordinates, |B| + |T| = 2k, with [B; e_T] nonsingular.
F = the flat cut out by B. Valid if F is connected (the equations link all queens) and forces no two queens onto one
square. Score: m = |det N_T| with N a saturated integer basis of F ∩ Z^2k (`face_indices.int_kernel`), compared with
F_k. (H1) says m <= F_k. Hill-climbing over equations and fixings; restarts seeded randomly or from the k = 11
example of Step 9 (padded or trimmed to k queens is not attempted: seeds are random).
For the best instance found, also: |det [B; e_T]|, the saturation index, and the largest box-free denominator
(points with z_T = b, b in {0,1}^T).
Usage: python3 sat_search.py K RESTARTS STEPS [seed]
"""
import sys
import random
from math import gcd
from itertools import product
from fractions import Fraction
from multiprocessing import Pool

from face_indices import int_kernel

FORMS = {"x": (1, 0), "y": (0, 1), "d": (1, -1), "a": (1, 1)}


def fib(n):
    a, b = 0, 1
    for _ in range(n):
        a, b = b, a + b
    return a


def det(M):
    """Exact integer determinant (Bareiss)."""
    M = [list(r) for r in M]
    n, sign, prev = len(M), 1, 1
    if n == 0:
        return 1
    for c in range(n):
        p = next((r for r in range(c, n) if M[r][c] != 0), None)
        if p is None:
            return 0
        if p != c:
            M[c], M[p] = M[p], M[c]
            sign = -sign
        for r in range(c + 1, n):
            for j in range(c + 1, n):
                M[r][j] = (M[r][j] * M[c][c] - M[r][c] * M[c][j]) // prev
        prev = M[c][c]
    return sign * M[-1][-1]


def eq_row(k, kind, i, j):
    a, b = FORMS[kind]
    v = [0] * (2 * k)
    v[i] += a; v[j] -= a; v[k + i] += b; v[k + j] -= b
    return v


def evaluate(k, B, T):
    """(m, |det [B; e_T]|) for a valid instance, else None. Coordinates x_0..x_{k-1}, y_0..y_{k-1}."""
    rows = [eq_row(k, *e) for e in B]
    full = rows + [[int(c == t) for c in range(2 * k)] for t in T]
    D = abs(det(full))
    if D == 0:
        return None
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
    N = int_kernel(rows, 2 * k)
    for i in range(k):
        for j in range(i + 1, k):
            if all(v[i] == v[j] and v[k + i] == v[k + j] for v in N):
                return None  # two queens forced onto one square
    m = abs(det([[v[t] for v in N] for t in T]))
    return m, D, N


def max_box_free_den(k, N, T):
    d = len(T)
    M = [[Fraction(v[t]) for v in N] for t in T]
    # invert M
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
    best = 1
    for b in product((0, 1), repeat=d):
        coef = [sum(inv[j][t] * b[t] for t in range(d)) for j in range(d)]
        den = 1
        for r in range(2 * k):
            z = sum(N[j][r] * coef[j] for j in range(d))
            den = den * z.denominator // gcd(den, z.denominator)
        best = max(best, den)
    return best


def random_instance(k, rng):
    """A spanning tree of random equations plus extra equations, then fixings to fill 2k rows."""
    order = list(range(k))
    rng.shuffle(order)
    B = []
    for t in range(1, k):
        B.append((rng.choice("xyda"), order[t], order[rng.randrange(t)]))
    extra = rng.randint(0, k - 2)
    for _ in range(extra):
        i, j = rng.sample(range(k), 2)
        B.append((rng.choice("xyda"), i, j))
    nT = 2 * k - len(B)
    T = rng.sample(range(2 * k), nT)
    return B, T


def mutate(k, B, T, rng):
    B, T = list(B), list(T)
    r = rng.random()
    if r < 0.6 and B:
        idx = rng.randrange(len(B))
        kind, i, j = B[idx]
        s = rng.random()
        if s < 0.4:
            kind = rng.choice("xyda")
        else:
            i, j = rng.sample(range(k), 2)
        B[idx] = (kind, i, j)
    elif r < 0.8 and T:
        idx = rng.randrange(len(T))
        free = [c for c in range(2 * k) if c not in T]
        T[idx] = rng.choice(free)
    elif r < 0.9 and len(T) > 2:
        # trade a fixing for an equation
        T.pop(rng.randrange(len(T)))
        i, j = rng.sample(range(k), 2)
        B.append((rng.choice("xyda"), i, j))
    elif len(B) > k - 1:
        B.pop(rng.randrange(len(B)))
        free = [c for c in range(2 * k) if c not in T]
        T.append(rng.choice(free))
    return B, T


def run(args):
    k, steps, seed = args
    rng = random.Random(seed)
    cur = None
    while cur is None:
        B, T = random_instance(k, rng)
        cur = evaluate(k, B, T)
    best = (cur[0], cur[1], B, T)
    for _ in range(steps):
        B2, T2 = mutate(k, B, T, rng)
        e = evaluate(k, B2, T2)
        if e is None:
            continue
        if e[0] >= cur[0] or rng.random() < 0.02:
            B, T, cur = B2, T2, e
            if cur[0] > best[0]:
                best = (cur[0], cur[1], B, T)
    return best


def main():
    k, restarts, steps = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])
    seed = int(sys.argv[4]) if len(sys.argv) > 4 else 1
    with Pool() as p:
        res = p.map(run, [(k, steps, seed * 1000 + r) for r in range(restarts)])
    res.sort(key=lambda t: -t[0])
    m, D, B, T = res[0]
    _, _, N = evaluate(k, B, T)
    den = max_box_free_den(k, N, T)
    print(f"k = {k}: largest saturated minor found {m} (F_k = {fib(k)}) {'VIOLATION' if m > fib(k) else 'ok'}; "
          f"|det [B; e_T]| = {D}, saturation index {D // m}; largest box-free denominator {den}; "
          f"restart maxima {sorted((r[0] for r in res), reverse=True)[:8]}\n   B = {B}\n   T = {T}", flush=True)


if __name__ == "__main__":
    main()
