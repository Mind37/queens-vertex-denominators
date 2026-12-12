"""Face indices of the connected queen polytopes, from the engine's ray dump (EH_DUMP_RAYS).

For each polytope Q (one block per 'P' line: weight, k, D, rows, nrays; then one 'r <tight mask> v_0 .. v_{D-1}' line
per vertex, homogenised, last coordinate = vertex denominator), the faces are the nonempty intersections of the sets of
vertices tight on each inequality row. A face with vertex set S has dimension rank(S) - 1 and index
  ind(F) = gcd of the last coordinates of span_Q(S) ∩ Z^D,
the smallest t such that the affine hull of tF contains an integer point (McMullen's i-index of Q is the lcm over its
i-dimensional faces). Exact integer arithmetic.

Prints, for each k and each face dimension i, the largest face index and the set of indices that occur, and compares
with the Fibonacci numbers F_{k+1-i} (the bound (G) of the paper) and F_{k-i}.
Usage: python3 face_indices.py rays_q<k>.txt [k]
"""
import sys
from fractions import Fraction as Fr
from math import gcd
from collections import defaultdict


def fib(n):
    a, b = 0, 1
    for _ in range(n):
        a, b = b, a + b
    return a


def rank_and_basis(rows, D):
    """Row-reduce over Q; return the rank."""
    M = [[Fr(x) for x in r] for r in rows]
    rank, col = 0, 0
    while rank < len(M) and col < D:
        piv = next((i for i in range(rank, len(M)) if M[i][col] != 0), None)
        if piv is None:
            col += 1
            continue
        M[rank], M[piv] = M[piv], M[rank]
        for i in range(len(M)):
            if i != rank and M[i][col] != 0:
                f = M[i][col] / M[rank][col]
                M[i] = [a - f * b for a, b in zip(M[i], M[rank])]
        rank += 1
        col += 1
    return rank


def rational_kernel(rows, D):
    """Integer vectors spanning {y : r . y = 0 for all rows} over Q."""
    M = [[Fr(x) for x in r] for r in rows]
    pivots, rank = [], 0
    for col in range(D):
        piv = next((i for i in range(rank, len(M)) if M[i][col] != 0), None)
        if piv is None:
            continue
        M[rank], M[piv] = M[piv], M[rank]
        pv = M[rank][col]
        M[rank] = [a / pv for a in M[rank]]
        for i in range(len(M)):
            if i != rank and M[i][col] != 0:
                f = M[i][col]
                M[i] = [a - f * b for a, b in zip(M[i], M[rank])]
        pivots.append(col)
        rank += 1
    free = [c for c in range(D) if c not in pivots]
    basis = []
    for fcol in free:
        y = [Fr(0)] * D
        y[fcol] = Fr(1)
        for r, pc in enumerate(pivots):
            y[pc] = -M[r][fcol]
        den = 1
        for a in y:
            den = den * a.denominator // gcd(den, a.denominator)
        basis.append([int(a * den) for a in y])
    return basis


def int_kernel(rows, D):
    """Z-basis of {x in Z^D : r . x = 0 for all rows}, by unimodular column operations (saturated)."""
    cols = [[1 if i == j else 0 for i in range(D)] for j in range(D)]  # cols[j] = j-th column of U
    A = [list(r) for r in rows]
    start = 0
    for r in A:
        # current row values on the remaining columns
        vals = [sum(r[i] * cols[j][i] for i in range(D)) for j in range(D)]
        idx = [j for j in range(start, D)]
        # Euclid on columns idx to make a single nonzero
        while True:
            nz = [j for j in idx if vals[j] != 0]
            if len(nz) <= 1:
                break
            p = min(nz, key=lambda j: abs(vals[j]))
            for j in nz:
                if j != p:
                    qq = vals[j] // vals[p]
                    cols[j] = [a - qq * b for a, b in zip(cols[j], cols[p])]
                    vals[j] -= qq * vals[p]
        nz = [j for j in idx if vals[j] != 0]
        if nz:
            p = nz[0]
            cols[start], cols[p] = cols[p], cols[start]
            vals[start], vals[p] = vals[p], vals[start]
            start += 1
    return cols[start:]


def face_index(S_rows, D):
    """gcd of the last coordinates of span_Q(S) ∩ Z^D."""
    K = rational_kernel(S_rows, D)  # spans the orthogonal complement of span(S)
    if not K:
        return 1  # span is everything: contains (0,..,0,1)
    L = int_kernel(K, D)  # span(S) ∩ Z^D
    g = 0
    for v in L:
        g = gcd(g, abs(v[-1]))
    return g


def polytopes(fn):
    with open(fn) as f:
        lines = iter(f)
        for line in lines:
            if not line.startswith('P'):
                continue
            _, w, k, D, nrows, nr = line.split()
            D, nrows, nr = int(D), int(nrows), int(nr)
            rays = []
            for _ in range(nr):
                parts = next(lines).split()
                rays.append((int(parts[1], 16), [int(x) for x in parts[2:]]))
            yield int(w), int(k), D, nrows, rays


def faces(rays, nrows):
    n = len(rays)
    full = (1 << n) - 1
    tightsets = []
    for a in range(nrows):
        s = 0
        for i, (m, _) in enumerate(rays):
            if (m >> a) & 1:
                s |= 1 << i
        if s and s != full:
            tightsets.append(s)
    seen = {full}
    stack = [full]
    while stack:
        F = stack.pop()
        for t in tightsets:
            G = F & t
            if G and G not in seen:
                seen.add(G)
                stack.append(G)
    return seen


def main():
    fn = sys.argv[1]
    stats = defaultdict(lambda: defaultdict(int))  # (k, i) -> index -> count
    kk = None
    npoly = 0
    for w, k, D, nrows, rays in polytopes(fn):
        kk = k
        npoly += 1
        for F in faces(rays, nrows):
            S = [rays[i][1] for i in range(len(rays)) if (F >> i) & 1]
            i = rank_and_basis(S, D) - 1
            stats[(k, i)][face_index(S, D)] += 1
    print(f'{fn}: {npoly} polytopes (k = {kk})')
    ok = True
    for (k, i) in sorted(stats):
        idx = stats[(k, i)]
        mx = max(idx)
        bound = fib(k + 1 - i) if k + 1 - i >= 1 else 0
        flag = 'ok' if mx <= max(bound, 1) else 'EXCEEDS'
        ok &= flag == 'ok'
        print(f'  dim {i}: faces {sum(idx.values())}, largest index {mx}, F_(k+1-i) = {bound}, F_(k-i) = {fib(k - i) if k - i >= 1 else 0}: {flag};'
              f' indices {sorted(idx)}')
    print('  (G) holds' if ok else '  (G) FAILS')


if __name__ == '__main__':
    main()
