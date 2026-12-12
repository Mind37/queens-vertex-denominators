# Counterexamples to the Fibonacci conjecture for vertex denominators of nonattacking queens

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25109041.svg)](https://doi.org/10.5281/zenodo.25109041)

Archived at Zenodo: [10.5281/zenodo.25109041](https://doi.org/10.5281/zenodo.25109041) always resolves to the latest
version.
- **Version 1.0.3** revises the paper after a review: a new title; a hand proof of the nine-queen case that reduces
  to a 2 × 2 determinant; all three configurations shown to lie on dimension-3 flats (the ten- and eleven-queen
  systems now use the column relation each satisfies in place of a redundant fixation, also in `check/` and
  `lean/`); the computation for q ≤ 8 now in exact integer arithmetic (`exhaustive/vv_lowdim.py`); a completeness
  argument for the enumeration; corrections to the open questions.
- **Version 1.0.2** expands the paper's introduction (history of the problem, the related results and conjectures of
  Chaiken, Hanusa and Zaslavsky, periods versus denominators); the code is unchanged.
- **Version 1.0.1** adds this DOI to the paper; the code is unchanged.
- **Version 1.0.0** is [10.5281/zenodo.25109042](https://doi.org/10.5281/zenodo.25109042).

The number of ways to place q nonattacking queens on an n × n board is a quasipolynomial in n. Chaiken, Hanusa and
Zaslavsky ([Part IV, arXiv:1807.04741](https://arxiv.org/abs/1807.04741)) showed that its denominator is governed by
the vertices of an inside-out polytope, constructed vertices with denominator F_q (the discrete Fibonacci spiral),
and conjectured that no vertex has a larger denominator (Conjecture 6.1) and that the denominator of the polytope is
lcm(1, …, F_q) (Conjecture 6.5).

This repository holds the paper [`paper/queens-denominators.pdf`](paper/queens-denominators.pdf) and the programs and
proofs behind it. Its results:

- **Theorem 1.** For q = 9, 10, 11 there are vertex configurations with denominators **37 > F₉ = 34**,
  **56 > F₁₀ = 55** and **109 > F₁₁ = 89**. Each is the unique solution of an integer linear system whose
  determinant is, up to sign, exactly the denominator. For nine queens the system reduces by hand to the 2 × 2
  determinant −37 (paper, Proposition 4). All three lie on attack flats of dimension 3, like the Fibonacci spiral.
- **Corollary 2.** Conjecture 6.1 fails for q = 9, 10, 11 and Conjecture 6.5 for q = 9 and 11. The primes 37 and
  109 divide the denominator for every q ≥ 9, respectively q ≥ 11.
- **Theorem 3.** For every q ≤ 8 the largest vertex denominator is exactly F_q. So nine is the smallest number of
  queens for which the Fibonacci bound fails.

Kotěšovec's conjecture that the *period* of the counting quasipolynomial is lcm(1, …, F_q) is not settled: a period
can be smaller than the denominator.

The nine-queen configuration, in integral form on [0, 37]²:

| queen | P₀ | P₁ | P₂ | P₃ | P₄ | P₅ | P₆ | P₇ | P₈ |
|---|---|---|---|---|---|---|---|---|---|
| x | 24 | 0 | 37 | 24 | 14 | 14 | 18 | 18 | 21 |
| y | 27 | 23 | 24 | 37 | 23 | 37 | 27 | 5 | 24 |

Relations: column P₀P₃, P₄P₅, P₆P₇; row P₀P₆, P₁P₄, P₂P₈, P₃P₅; diagonal (x − y) P₀P₈, P₁P₅, P₂P₇, P₄P₆;
antidiagonal (x + y) P₀P₅, P₁P₇, P₂P₃, P₆P₈; fixations x₁ = 0, x₂ = 37, y₃ = 37.

## Check the counterexamples in a second

```
python3 check/check_integral.py
```

Only Python 3 is needed. For each of the three configurations it checks, by substitution, every relation and
fixation, that the point lies in the box and the queens are on distinct squares, that the constraints have full rank
(so the point is a vertex), that no smaller multiplier makes it integral, and prints the determinant.

Two further checks:
- `python3 check/verify_flat.py 9 "<relations>"` rebuilds the flat from the relations alone and solves every choice
  of fixations exactly (strict vertex definition: fixations at 0 or 1, point in the cube).
- `python3 check/k11_109_check.py` does the same from scratch for eleven queens, over all coordinate sets.

## Lean proofs

`lean/Queens9Vertex.lean` and `lean/Queens11Vertex.lean` prove, in Lean 4 with Mathlib, that the system has exactly
the stated solution (`unique`), that it satisfies the system (`satisfies`) and lies in the unit cube (`in_box`), that
its denominator is exactly 37, respectively 109 (`integral_times_*`, `den_is_*`), and that it exceeds F_q
(`exceeds_fib`). They use only Lean's standard axioms. Build with

```
cd lean && lake exe cache get && lake build
```

(`lakefile.toml` pins the Mathlib revision the proofs were checked against; the toolchain is Lean 4.33.1.)

## The exhaustive computation for q ≤ 8

NumPy is needed.

```
cd exhaustive
python3 virtual_vertices_fast.py 7                                 # every connected class, every T  (~1 min)
python3 vv_lowdim.py 7                                             # dimension 3 and 4 only (Lemma 6), exact (~10 s)
python3 vv_lowdim.py 8 ../data/classes_q8_dim34.tsv.gz             # q = 8, exact                      (~12 min, 10 cores)
```

`data/classes_q<k>.tsv` are the classes of flats of the attack arrangement under queen permutations and the
symmetries of the square, with their partitions of the queens by column, row, diagonal and antidiagonal. They were
made by `canon_flats.cpp` of [Mind37/eight-queens](https://github.com/Mind37/eight-queens). The full list for q = 8
is 226 MB; `classes_q8_dim34.tsv.gz` keeps the connected classes of dimension at most 4 (1,216,854 of 3,886,592),
which is all that Lemma 6 requires.

## The searches

`search/` holds the programs that found the configurations (paper, Section 5): `grow_search.py` (spiral-like
growth; reaches exactly F_q for q ≤ 12), `sat_search.py` and `smallest_search.py` (hill-climbing on the saturated
minor), `neighborhood10.py` (exhaustive search one queen down from a counterexample), and `queen11_check.py`
(the eleven-queen instance with 90 forest pairs whose minor is only 30). `outputs/` has the logs.

## Contents

| Path | What it is |
|---|---|
| `paper/` | The paper: Markdown source, generated LaTeX and PDF, the TikZ figures and the script that draws and checks them. |
| `check/` | Exact checks of the three configurations (standard library only). |
| `lean/` | Lean 4 + Mathlib proofs for nine and eleven queens. |
| `exhaustive/` | The computation behind Theorem 3. |
| `search/` | The searches of Section 5. |
| `data/` | Classes of flats for q ≤ 8 (see above). |
| `outputs/` | Logs of the runs reported in the paper. |

## License and citation

Code: MIT License (see `LICENSE`). The paper in `paper/` is © 2026 Bill Parker. It is included so the archive is
self-contained.

If you use this, please cite the paper and this archive (see `CITATION.cff`).
