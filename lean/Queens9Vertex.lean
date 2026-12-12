/-
A 9-queen vertex configuration with denominator 37 > F₉ = 34.

Queens 0..8 on the unit board [0,1]², queen i at (xᵢ, yᵢ). The 15 attack equations and 3 boundary fixations in `C`
determine the configuration uniquely (`unique`); the solution satisfies them (`satisfies`), lies in [0,1]¹⁸
(`in_box`), and its least common denominator is 37 (`integral_times_37`, `den_is_37`).

This contradicts Conjecture 6.1 of Chaiken, Hanusa and Zaslavsky, "A q-Queens Problem IV" (arXiv:1807.04741)
at q = 9, since F₉ = 34; and, 37 being a prime larger than 34, their Conjecture 6.5 (denominator lcm[F_q]) at q = 9.
For q ≤ 8 the largest vertex denominator is F_q (exhaustive computation; the paper, Theorem 3).

Checked with Lean 4 + Mathlib, December 11, 2026. See the paper, Section 3.
-/
import Mathlib

namespace Queens9

/-- The 18 constraints: 15 attack equations and 3 boundary fixations. -/
def C (x0 x1 x2 x3 x4 x5 x6 x7 x8 y0 y1 y2 y3 y4 y5 y6 y7 y8 : ℝ) : Prop :=
  -- same column (x equal)
  x5 = x4 ∧ x7 = x6 ∧ x0 = x3 ∧
  -- same row (y equal)
  y3 = y5 ∧ y8 = y2 ∧ y1 = y4 ∧ y6 = y0 ∧
  -- same diagonal (x − y equal)
  x1 - y1 = x5 - y5 ∧ x2 - y2 = x7 - y7 ∧ x4 - y4 = x6 - y6 ∧ x8 - y8 = x0 - y0 ∧
  -- same antidiagonal (x + y equal)
  x0 + y0 = x5 + y5 ∧ x8 + y8 = x6 + y6 ∧ x1 + y1 = x7 + y7 ∧ x2 + y2 = x3 + y3 ∧
  -- boundary fixations
  x1 = 0 ∧ x2 = 1 ∧ y3 = 1

/-- The vertex satisfies all 18 constraints. Coordinates times 37:
x = (24, 0, 37, 24, 14, 14, 18, 18, 21), y = (27, 23, 24, 37, 23, 37, 27, 5, 24). -/
theorem satisfies :
    C (24/37) 0 1 (24/37) (14/37) (14/37) (18/37) (18/37) (21/37)
      (27/37) (23/37) (24/37) 1 (23/37) 1 (27/37) (5/37) (24/37) := by
  unfold C
  norm_num

/-- The vertex lies on the unit board. -/
theorem in_box :
    ∀ v ∈ ([24/37, 0, 1, 24/37, 14/37, 14/37, 18/37, 18/37, 21/37,
            27/37, 23/37, 24/37, 1, 23/37, 1, 27/37, 5/37, 24/37] : List ℝ),
      0 ≤ v ∧ v ≤ 1 := by
  intro v hv
  simp only [List.mem_cons, List.mem_nil_iff, or_false] at hv
  rcases hv with h | h | h | h | h | h | h | h | h | h | h | h | h | h | h | h | h | h <;>
    subst h <;> norm_num

/-- The constraints have no other solution, so they cut out a single point: a vertex. -/
theorem unique (x0 x1 x2 x3 x4 x5 x6 x7 x8 y0 y1 y2 y3 y4 y5 y6 y7 y8 : ℝ)
    (h : C x0 x1 x2 x3 x4 x5 x6 x7 x8 y0 y1 y2 y3 y4 y5 y6 y7 y8) :
    x0 = 24/37 ∧ x1 = 0 ∧ x2 = 1 ∧ x3 = 24/37 ∧ x4 = 14/37 ∧ x5 = 14/37 ∧ x6 = 18/37 ∧ x7 = 18/37 ∧
    x8 = 21/37 ∧ y0 = 27/37 ∧ y1 = 23/37 ∧ y2 = 24/37 ∧ y3 = 1 ∧ y4 = 23/37 ∧ y5 = 1 ∧ y6 = 27/37 ∧
    y7 = 5/37 ∧ y8 = 24/37 := by
  obtain ⟨c1, c2, c3, r1, r2, r3, r4, d1, d2, d3, d4, a1, a2, a3, a4, f1, f2, f3⟩ := h
  refine ⟨?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_⟩ <;> linarith

/-- Every coordinate times 37 is an integer. -/
theorem integral_times_37 :
    ∀ n ∈ ([24, 0, 37, 24, 14, 14, 18, 18, 21, 27, 23, 24, 37, 23, 37, 27, 5, 24] : List ℤ),
      ((n : ℚ) / 37) * 37 = n := by
  intro n _
  field_simp

/-- No smaller common denominator: if d · (24/37) is an integer, then 37 ∣ d. -/
theorem den_is_37 (d : ℕ) (n : ℤ) (h : (d : ℚ) * (24 / 37) = n) : 37 ∣ d := by
  have h' : (d : ℤ) * 24 = 37 * n := by
    have : (d : ℚ) * 24 = 37 * n := by
      field_simp at h
      linarith
    exact_mod_cast this
  omega

/-- F₉ = 34 < 37. -/
theorem exceeds_fib : Nat.fib 9 = 34 ∧ Nat.fib 9 < 37 := by
  decide

end Queens9
