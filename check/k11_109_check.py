"""Exact verification of the k = 11 flat with saturated minor 109 found by hill-climbing (paper, Section 3).
Standard library only; exact rational arithmetic throughout.

1. The flat F: solutions of the 19 listed queen-line equations (18 distinct). Its dimension, whether it links all
   queens, and whether it forces two queens onto one square.
2. For T = {x0, x1, y5, y7} and every b in {0,1}^4: is F ∩ {z_T = b} a single point; its exact coordinates and
   denominator.
3. For the points with the largest denominator: do they lie in the box [0,1]^22 (a vertex of the CHZ inside-out
   polytope for 11 queens on the unit board), and which further queen-line equations do they satisfy?
4. Search all 4-subsets T of coordinates and all b for the largest box-free denominator, and the largest one for
   points inside the box.
"""
from fractions import Fraction as Fr
from itertools import combinations, product
from math import gcd

k = 11
B = [('x', 3, 2), ('x', 5, 4), ('x', 7, 6), ('x', 9, 8), ('y', 10, 4), ('y', 2, 6), ('y', 6, 2), ('y', 8, 1),
     ('y', 9, 3), ('d', 0, 5), ('a', 1, 7), ('a', 10, 8), ('a', 3, 5), ('d', 2, 7), ('a', 2, 9), ('d', 4, 9),
     ('d', 6, 8), ('d', 10, 1), ('a', 0, 4)]
FORMS = {'x': (1, 0), 'y': (0, 1), 'd': (1, -1), 'a': (1, 1)}
n = 2 * k  # coordinates x0..x10, y0..y10


def row(kind, i, j):
    a, b = FORMS[kind]
    v = [0] * n
    v[i] += a; v[j] -= a; v[k + i] += b; v[k + j] -= b
    return v


def rref(rows):
    M = [[Fr(x) for x in r] for r in rows]
    piv, r = [], 0
    for c in range(len(M[0])):
        p = next((i for i in range(r, len(M)) if M[i][c] != 0), None)
        if p is None:
            continue
        M[r], M[p] = M[p], M[r]
        M[r] = [x / M[r][c] for x in M[r]]
        for i in range(len(M)):
            if i != r and M[i][c] != 0:
                f = M[i][c]
                M[i] = [a - f * b for a, b in zip(M[i], M[r])]
        piv.append(c)
        r += 1
    return M[:r], piv


def kernel(rows):
    R, piv = rref(rows)
    free = [c for c in range(n) if c not in piv]
    basis = []
    for f in free:
        v = [Fr(0)] * n
        v[f] = Fr(1)
        for rr, pc in zip(R, piv):
            v[pc] = -rr[f]
        basis.append(v)
    return basis


def solve_point(rows, T, b):
    """Unique solution of rows z = 0, z_T = b, or None."""
    A = [[Fr(x) for x in r] + [Fr(0)] for r in rows] + \
        [[Fr(int(c == t)) for c in range(n)] + [Fr(bb)] for t, bb in zip(T, b)]
    R, piv = rref(A)
    if len(piv) != n or n in piv:
        return None
    sol = [Fr(0)] * n
    for rr, pc in zip(R, piv):
        sol[pc] = rr[n]
    return sol


def den(z):
    d = 1
    for x in z:
        d = d * x.denominator // gcd(d, x.denominator)
    return d


def satisfied(z):
    out = []
    for kind in 'xyda':
        for i, j in combinations(range(k), 2):
            if sum(a * b for a, b in zip(row(kind, i, j), z)) == 0:
                out.append((kind, i, j))
    return out


rows = [row(*e) for e in B]
K = kernel(rows)
print(f"distinct equations: {len(set(tuple(r) for r in rows))}; dimension of F: {len(K)}")
parent = list(range(k))


def f(a):
    while parent[a] != a:
        a = parent[a]
    return a


for _, i, j in B:
    parent[f(i)] = f(j)
print("equations link all queens:", len({f(q) for q in range(k)}) == 1)
forced = [(i, j) for i, j in combinations(range(k), 2) if all(v[i] == v[j] and v[k + i] == v[k + j] for v in K)]
print("pairs forced onto one square:", forced)

T = [0, 1, k + 5, k + 7]
print("\nT = {x0, x1, y5, y7}:")
best = []
for b in product((0, 1), repeat=4):
    z = solve_point(rows, T, b)
    if z is None:
        print(f"  b = {b}: not a single point")
        continue
    d = den(z)
    inbox = all(0 <= x <= 1 for x in z)
    print(f"  b = {b}: denominator {d}, in box [0,1]: {inbox}")
    best.append((d, b, z))
d, b, z = max(best)
print(f"\nlargest: denominator {d} at b = {b}")
print("  queens (x, y) scaled by", d, ":", [(int(z[i] * d), int(z[k + i] * d)) for i in range(k)])
pts = [(z[i], z[k + i]) for i in range(k)]
print("  distinct squares:", len(set(pts)) == k)
print("  queen-line equations satisfied:", len(satisfied(z)), "(the flat itself has", len(rows), "listed)")

print("\nAll 4-subsets T and all b in {0,1}^4 (box-free and in-box maxima):")
mx_free, mx_box, ex_box = 0, 0, None
for T2 in combinations(range(n), 4):
    for b2 in product((0, 1), repeat=4):
        z2 = solve_point(rows, T2, b2)
        if z2 is None:
            continue
        d2 = den(z2)
        mx_free = max(mx_free, d2)
        if all(0 <= x <= 1 for x in z2) and d2 > mx_box:
            mx_box, ex_box = d2, (T2, b2)
print(f"  largest box-free denominator {mx_free}; largest in-box denominator {mx_box} at {ex_box}")
