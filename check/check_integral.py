"""Transparent check of an integral vertex configuration (paper, Section 3). Standard library only.
Given k, the equations B, the fixations and the integer coordinates on [0, D]^2, check by substitution that every
equation and fixation holds, that the constraints have rank 2k (mod a large prime: a lower bound for the rank over
Q, so the point is the unique solution), that the queens are on distinct squares, and that D is the least N with
the configuration integral (gcd of all coordinates and D is 1). Also prints the exact determinant of the square
system (the paper's Propositions 4 and 5: up to sign 37, 56, 109).
Usage: python3 check_integral.py   (cases below)"""
from math import gcd
from functools import reduce

FORMS = {'x': (1, 0), 'y': (0, 1), 'd': (1, -1), 'a': (1, 1)}
P = 1_000_003


def det(M):
    """Exact integer determinant (Bareiss)."""
    M = [list(r) for r in M]
    n, sign, prev = len(M), 1, 1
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


def check(label, k, B, fix, X, Y, D):
    val = lambda t, i: FORMS[t][0] * X[i] + FORMS[t][1] * Y[i]
    eq_ok = all(val(t, i) == val(t, j) for t, i, j in B)
    fx = all((X if c == 'x' else Y)[q] == v * D for (c, q), v in fix.items())
    box = all(0 <= v <= D for v in X + Y)
    distinct = len(set(zip(X, Y))) == k
    least = reduce(gcd, X + Y + [D]) == 1
    rows, introws = [], []
    for t, i, j in B:
        a, b = FORMS[t]
        v = [0] * (2 * k)
        v[i] += a; v[j] -= a; v[k + i] += b; v[k + j] -= b
        introws.append(v)
        rows.append([c % P for c in v])
    for (c, q) in fix:
        v = [int(t == (q if c == 'x' else k + q)) for t in range(2 * k)]
        introws.append(v)
        rows.append(v)
    M, r = [list(x) for x in rows], 0
    for col in range(2 * k):
        p = next((i for i in range(r, len(M)) if M[i][col]), None)
        if p is None:
            continue
        M[r], M[p] = M[p], M[r]
        inv = pow(M[r][col], P - 2, P)
        M[r] = [v * inv % P for v in M[r]]
        for i in range(len(M)):
            if i != r and M[i][col]:
                f = M[i][col]
                M[i] = [(a - f * b) % P for a, b in zip(M[i], M[r])]
        r += 1
    print(f"{label}: equations {eq_ok}, fixations {fx}, in [0,{D}]^2 {box}, distinct squares {distinct}, "
          f"rank {r} of {2 * k} needed, least multiplier {D}: {least}, determinant {det(introws) if len(introws) == 2 * k else 'n/a'}")


check("k = 11, D = 109", 11,
      [('x', 3, 2), ('x', 5, 4), ('x', 7, 6), ('x', 9, 8), ('y', 10, 4), ('y', 2, 6), ('y', 8, 1), ('y', 9, 3),
       ('d', 0, 5), ('d', 2, 7), ('d', 4, 9), ('d', 6, 8), ('d', 10, 1), ('a', 1, 7), ('a', 10, 8), ('a', 3, 5),
       ('a', 2, 9), ('a', 0, 4)],
      {('x', 0): 0, ('x', 1): 0, ('y', 5): 1, ('y', 7): 0},
      [0, 0, 70, 70, 27, 27, 36, 36, 38, 38, 19], [82, 36, 34, 66, 55, 109, 34, 0, 36, 66, 55], 109)

check("k = 10, D = 56", 10,
      [('y', 4, 6), ('x', 6, 5), ('x', 8, 7), ('y', 9, 3), ('y', 2, 5), ('y', 7, 1), ('d', 0, 4), ('a', 1, 6),
       ('a', 9, 7), ('d', 2, 6), ('a', 2, 8), ('d', 3, 8), ('d', 5, 7), ('d', 9, 1), ('a', 0, 3), ('x', 0, 1)],
      {('x', 2): 0, ('x', 3): 0, ('x', 4): 1, ('y', 0): 0},
      [19, 19, 0, 0, 56, 8, 8, 5, 5, 12], [0, 26, 29, 19, 37, 29, 37, 26, 24, 19], 56)

check("k = 9, D = 37", 9,
      [('y', 3, 5), ('x', 5, 4), ('x', 7, 6), ('y', 8, 2), ('y', 1, 4), ('y', 6, 0), ('a', 0, 5), ('a', 8, 6),
       ('d', 1, 5), ('a', 1, 7), ('d', 2, 7), ('d', 4, 6), ('d', 8, 0), ('x', 0, 3), ('a', 2, 3)],
      {('x', 1): 0, ('x', 2): 1, ('y', 3): 1},
      [24, 0, 37, 24, 14, 14, 18, 18, 21], [27, 23, 24, 37, 23, 37, 27, 5, 24], 37)
