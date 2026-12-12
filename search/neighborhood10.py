"""Paper, Section 5: exhaustive local search one queen down from a counterexample flat.
Default: from the 11-queen 109 flat to k = 10. With "9": from the 10-queen flat with minor 64 (denominator 56) to
k = 9. Delete each queen of the parent flat (with its equations); then add every single equation and every pair of equations
(types x/y/d/a between any two queens) and score the flats of dimension <= 4 by their largest saturated minor over all
coordinate sets T. Then repeat once from the best few (one more equation exchanged).
Usage: python3 neighborhood10.py [9]"""
from itertools import combinations, product
from multiprocessing import Pool
from grow_search import evaluate_flat
from smallest_search import K11, delete_queens
from sat_search import fib
import random

import sys
K10 = [('y', 4, 6), ('x', 6, 5), ('x', 8, 7), ('y', 9, 3), ('y', 2, 5), ('y', 7, 1), ('d', 0, 4), ('a', 1, 6),
       ('a', 9, 7), ('d', 2, 6), ('a', 2, 8), ('d', 3, 8), ('d', 5, 7), ('d', 9, 1), ('a', 0, 3), ('x', 0, 1)]
k = 9 if "9" in sys.argv[1:] else 10
PARENT, KP = (K10, 10) if k == 9 else (K11, 11)
EQS = [(t, i, j) for t in "xyda" for i, j in combinations(range(k), 2)]


def score(B):
    e = evaluate_flat(k, B)
    return (e[0], B) if e else (0, B)


def pair_job(args):
    base, i = args
    best = (0, None)
    for e2 in EQS[i:]:
        r = score(base + [EQS[i], e2] if e2 != EQS[i] else base + [EQS[i]])
        if r[0] > best[0]:
            best = r
    return best


def exchange_job(B):
    best = (0, None)
    for idx in range(len(B)):
        for e in EQS:
            r = score(B[:idx] + [e] + B[idx + 1:])
            if r[0] > best[0]:
                best = r
    return best


def main():
    rng = random.Random(0)
    bases = [delete_queens(PARENT, KP, {v}, rng) for v in range(KP)]
    results = []
    with Pool() as p:
        for v, base in enumerate(bases):
            res = p.map(pair_job, [(base, i) for i in range(len(EQS))])
            m, B = max(res, key=lambda t: t[0])
            print(f"queen {v} deleted: best minor {m}", flush=True)
            results.append((m, B))
        results.sort(key=lambda t: -t[0])
        top = [B for m, B in results[:4] if B]
        ex = p.map(exchange_job, top)
    m, B = max(results + ex, key=lambda t: t[0])
    print(f"k = {k} neighbourhood of the parent flat: largest saturated minor {m}, F_{k} = {fib(k)} "
          f"{'EXCEEDS' if m > fib(k) else 'ok'}\n   B = {B}", flush=True)


if __name__ == "__main__":
    main()
