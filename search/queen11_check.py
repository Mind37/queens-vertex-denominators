"""Independent check of the k = 11 counterexample to (FP0) from the review in the paper, Section 5.
Rows: x-edges (x_i - x_j), y-edges (y_i - y_j), diagonals (x_i - x_j) -/+ (y_i - y_j) (slope chosen per edge), and
fixings x_0, x_1, y_0. For every slope assignment: exact |det| of the 22 x 22 system. For the assignments with
|det| = N = 90: the saturated minor |det N_T| (N a saturated basis of the flat), the queen configuration, whether
its squares are distinct, and the effect of replacing the equation y_4 = y_0 by y_0 = y_2.
Coordinates: x_0..x_10, y_0..y_10."""
from itertools import product
from fractions import Fraction
from collections import Counter
from face_indices import int_kernel

k = 11
Ex = [(3, 2), (5, 4), (7, 6), (9, 8)]
Ey = [(4, 0), (6, 2), (7, 5), (8, 1), (9, 3)]
D = [(0, 5), (1, 7), (0, 8), (3, 5), (2, 7), (2, 9), (4, 9), (6, 8), (10, 1), (10, 0)]
T = [0, 1, k + 0]  # x_0, x_1, y_0


def row(i, j, a, b):
    v = [0] * (2 * k)
    v[i] += a; v[j] -= a; v[k + i] += b; v[k + j] -= b
    return v


def det(M):
    """Exact determinant (Bareiss)."""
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


def edge_rows(slopes, ey=Ey):
    return [row(i, j, 1, 0) for i, j in Ex] + [row(i, j, 0, 1) for i, j in ey] + \
           [row(i, j, 1, s) for (i, j), s in zip(D, slopes)]


def pins():
    out = []
    for t in T:
        v = [0] * (2 * k)
        v[t] = 1
        out.append(v)
    return out


def sat_minor(rows):
    N = int_kernel(rows, 2 * k)  # list of basis vectors of the flat ∩ Z^2k
    return abs(det([[vec[t] for vec in N] for t in T])), N


def main():
    dist = Counter()
    full = []
    for slopes in product((-1, 1), repeat=len(D)):
        d = abs(det(edge_rows(slopes) + pins()))
        dist[d] += 1
        if d == 90:
            full.append(slopes)
    print("|det| distribution over 1024 slope assignments:", dict(sorted(dist.items())))
    for slopes in full[:1]:
        rows = edge_rows(slopes)
        m, N = sat_minor(rows)
        print(f"slopes {slopes}: |det| = 90, saturated minor = {m}, saturation index = {90 // m}")
        # configuration: the point of the flat with x_0 = 0, x_1 = 1, y_0 = 0 has denominator m; scale it up
        sol = solve(rows + pins(), [0] * len(rows) + [0, 1, 0])
        den = 1
        for v in sol:
            den = den * v.denominator // __import__("math").gcd(den, v.denominator)
        pts = [(sol[i] * den, sol[k + i] * den) for i in range(k)]
        print(f"   point with x0=0, x1=1, y0=0 has denominator {den}; scaled configuration:",
              [(int(x), int(y)) for x, y in pts])
        print("   distinct squares:", len(set(pts)) == k)
        rows2 = edge_rows(slopes, ey=[(0, 2)] + Ey[1:])  # y_4 = y_0 replaced by y_0 = y_2
        d2 = abs(det(rows2 + pins()))
        m2, _ = sat_minor(rows2)
        same_flat = all(sum(a * b for a, b in zip(r, v)) == 0 for r in rows2 for v in N)
        print(f"   basis with y0 = y2 instead of y4 = y0: same flat {same_flat}, |det| = {d2}, "
              f"saturated minor = {m2}")


def solve(A, b):
    n = len(A)
    M = [[Fraction(x) for x in r] + [Fraction(y)] for r, y in zip(A, b)]
    for c in range(n):
        p = next(r for r in range(c, n) if M[r][c] != 0)
        M[c], M[p] = M[p], M[c]
        for r in range(n):
            if r != c and M[r][c] != 0:
                f = M[r][c] / M[c][c]
                M[r] = [a - f * bb for a, bb in zip(M[r], M[c])]
    return [M[i][n] / M[i][i] for i in range(n)]


if __name__ == "__main__":
    main()
