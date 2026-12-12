"""Exact vertex denominators of one flat (paper, Section 3). Standard library only.

Given k and a list B of queen-line equations (type x/y/d/a, queen i, queen j), compute the flat F they cut out
(exact rational kernel basis N), check that it links all queens and forces no two onto one square, and then, for
every set T of d = dim F coordinates and every b in {0,1}^T with F ∩ {z_T = b} a single point z:
  - the denominator of z;
  - whether z lies in the box [0,1]^2k as it stands (no translation), i.e. is a vertex of the CHZ inside-out
    polytope.
Prints the largest box-free and the largest in-box denominator, and an in-box vertex attaining the latter (integral
form: coordinates times the denominator).
Usage: python3 verify_flat.py   (edit CASES below), or import best_vertex(k, B).
"""
from fractions import Fraction as Fr
from itertools import combinations, product
from math import gcd

FORMS = {'x': (1, 0), 'y': (0, 1), 'd': (1, -1), 'a': (1, 1)}


def rows_of(k, B):
    out = []
    for t, i, j in B:
        a, b = FORMS[t]
        v = [0] * (2 * k)
        v[i] += a; v[j] -= a; v[k + i] += b; v[k + j] -= b
        out.append(v)
    return out


def kernel(rows, n):
    M = [[Fr(x) for x in r] for r in rows]
    piv, r = [], 0
    for c in range(n):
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
    basis = []
    for f in (c for c in range(n) if c not in piv):
        v = [Fr(0)] * n
        v[f] = Fr(1)
        for row, pc in zip(M[:r], piv):
            v[pc] = -row[f]
        basis.append(v)
    return basis


def inverse(A):
    d = len(A)
    M = [list(r) + [Fr(int(i == j)) for j in range(d)] for i, r in enumerate(A)]
    for c in range(d):
        p = next((i for i in range(c, d) if M[i][c] != 0), None)
        if p is None:
            return None
        M[c], M[p] = M[p], M[c]
        M[c] = [x / M[c][c] for x in M[c]]
        for i in range(d):
            if i != c and M[i][c] != 0:
                f = M[i][c]
                M[i] = [a - f * b for a, b in zip(M[i], M[c])]
    return [r[d:] for r in M]


def den(z):
    d = 1
    for x in z:
        d = d * x.denominator // gcd(d, x.denominator)
    return d


def best_vertex(k, B):
    n = 2 * k
    rows = rows_of(k, B)
    N = kernel(rows, n)
    d = len(N)
    parent = list(range(k))

    def f(a):
        while parent[a] != a:
            a = parent[a]
        return a
    for _, i, j in B:
        parent[f(i)] = f(j)
    connected = len({f(q) for q in range(k)}) == 1
    forced = [(i, j) for i, j in combinations(range(k), 2) if all(v[i] == v[j] and v[k + i] == v[k + j] for v in N)]
    mx_free, mx_box, ex = 0, 0, None
    for T in combinations(range(n), d):
        inv = inverse([[v[t] for v in N] for t in T])
        if inv is None:
            continue
        for b in product((0, 1), repeat=d):
            coef = [sum(inv[j][s] * b[s] for s in range(d)) for j in range(d)]
            z = [sum(N[j][r] * coef[j] for j in range(d)) for r in range(n)]
            dz = den(z)
            mx_free = max(mx_free, dz)
            if dz > mx_box and all(0 <= x <= 1 for x in z):
                mx_box, ex = dz, (T, b, z)
    return dict(dim=d, connected=connected, forced=forced, box_free=mx_free, in_box=mx_box, example=ex)


def show(k, B, label):
    r = best_vertex(k, B)
    print(f"{label}: k = {k}, dim {r['dim']}, connected {r['connected']}, forced coincidences {r['forced']}; "
          f"largest box-free denominator {r['box_free']}, largest in-box denominator {r['in_box']}")
    if r['example']:
        T, b, z = r['example']
        D = r['in_box']
        names = [("x" if t < k else "y") + str(t % k) for t in T]
        print(f"   in-box vertex: fixings {dict(zip(names, b))}")
        print(f"   integral form (times {D}): " + " ".join(f"({int(z[i] * D)},{int(z[k + i] * D)})" for i in range(k)))
        print(f"   distinct squares: {len(set((z[i], z[k + i]) for i in range(k))) == k}")
    return r


if __name__ == "__main__":
    import sys
    import ast
    k = int(sys.argv[1])
    B = ast.literal_eval(sys.argv[2])
    show(k, B, "flat")
