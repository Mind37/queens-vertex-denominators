/-
An 11-queen vertex configuration with denominator 109 > F₁₁ = 89.

Queens 0..10 on the unit board [0,1]², queen i at (xᵢ, yᵢ). The 19 attack equations (same column, same row,
same diagonal x − y, same antidiagonal x + y) and the 3 boundary fixations in `C` determine the configuration
uniquely (`unique`); the solution satisfies them (`satisfies`), lies in [0,1]²² (`in_box`), and its least common
denominator is 109 (`integral_times_109`, `den_is_109`).

This contradicts Conjecture 6.1 of Chaiken, Hanusa and Zaslavsky, "A q-Queens Problem IV" (arXiv:1807.04741):
"The largest denominator that appears in any vertex configuration for q queens is F_q", since F₁₁ = 89.

Checked with Lean 4 + Mathlib, December 11, 2026; revised December 12 (one fixation replaced by the column relation
x₁ = x₀). See the paper, Section 3.
-/
import Mathlib

namespace Queens11

/-- The 22 constraints: 19 attack equations (all the attack relations the vertex satisfies) and 3 boundary
fixations. -/
def C (x0 x1 x2 x3 x4 x5 x6 x7 x8 x9 x10 y0 y1 y2 y3 y4 y5 y6 y7 y8 y9 y10 : ℝ) : Prop :=
  -- same column (x equal)
  x1 = x0 ∧ x3 = x2 ∧ x5 = x4 ∧ x7 = x6 ∧ x9 = x8 ∧
  -- same row (y equal)
  y10 = y4 ∧ y2 = y6 ∧ y8 = y1 ∧ y9 = y3 ∧
  -- same diagonal (x − y equal)
  x0 - y0 = x5 - y5 ∧ x2 - y2 = x7 - y7 ∧ x4 - y4 = x9 - y9 ∧ x6 - y6 = x8 - y8 ∧ x10 - y10 = x1 - y1 ∧
  -- same antidiagonal (x + y equal)
  x1 + y1 = x7 + y7 ∧ x10 + y10 = x8 + y8 ∧ x3 + y3 = x5 + y5 ∧ x2 + y2 = x9 + y9 ∧ x0 + y0 = x4 + y4 ∧
  -- boundary fixations
  x0 = 0 ∧ y5 = 1 ∧ y7 = 0

/-- The vertex satisfies all 22 constraints. Coordinates times 109:
x = (0, 0, 70, 70, 27, 27, 36, 36, 38, 38, 19), y = (82, 36, 34, 66, 55, 109, 34, 0, 36, 66, 55). -/
theorem satisfies :
    C 0 0 (70/109) (70/109) (27/109) (27/109) (36/109) (36/109) (38/109) (38/109) (19/109)
      (82/109) (36/109) (34/109) (66/109) (55/109) 1 (34/109) 0 (36/109) (66/109) (55/109) := by
  unfold C
  norm_num

/-- The vertex lies on the unit board. -/
theorem in_box :
    ∀ v ∈ ([0, 0, 70/109, 70/109, 27/109, 27/109, 36/109, 36/109, 38/109, 38/109, 19/109,
            82/109, 36/109, 34/109, 66/109, 55/109, 1, 34/109, 0, 36/109, 66/109, 55/109] : List ℝ),
      0 ≤ v ∧ v ≤ 1 := by
  intro v hv
  simp only [List.mem_cons, List.mem_nil_iff, or_false] at hv
  rcases hv with h | h | h | h | h | h | h | h | h | h | h | h | h | h | h | h | h | h | h | h | h | h <;>
    subst h <;> norm_num

/-- The constraints have no other solution, so they cut out a single point: a vertex. -/
theorem unique (x0 x1 x2 x3 x4 x5 x6 x7 x8 x9 x10 y0 y1 y2 y3 y4 y5 y6 y7 y8 y9 y10 : ℝ)
    (h : C x0 x1 x2 x3 x4 x5 x6 x7 x8 x9 x10 y0 y1 y2 y3 y4 y5 y6 y7 y8 y9 y10) :
    x0 = 0 ∧ x1 = 0 ∧ x2 = 70/109 ∧ x3 = 70/109 ∧ x4 = 27/109 ∧ x5 = 27/109 ∧ x6 = 36/109 ∧
    x7 = 36/109 ∧ x8 = 38/109 ∧ x9 = 38/109 ∧ x10 = 19/109 ∧
    y0 = 82/109 ∧ y1 = 36/109 ∧ y2 = 34/109 ∧ y3 = 66/109 ∧ y4 = 55/109 ∧ y5 = 1 ∧ y6 = 34/109 ∧
    y7 = 0 ∧ y8 = 36/109 ∧ y9 = 66/109 ∧ y10 = 55/109 := by
  obtain ⟨c0, c1, c2, c3, c4, r1, r2, r3, r4, d1, d2, d3, d4, d5, a1, a2, a3, a4, a5, f1, f2, f3⟩ := h
  refine ⟨?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_⟩ <;> linarith

/-- Every coordinate times 109 is an integer (the numerators listed in `satisfies`). -/
theorem integral_times_109 :
    ∀ n ∈ ([0, 0, 70, 70, 27, 27, 36, 36, 38, 38, 19, 82, 36, 34, 66, 55, 109, 34, 0, 36, 66, 55] : List ℤ),
      ((n : ℚ) / 109) * 109 = n := by
  intro n _
  field_simp

/-- No smaller common denominator: if d · (70/109) is an integer (d a positive integer), then 109 ∣ d.
So the least common denominator of the vertex is exactly 109. -/
theorem den_is_109 (d : ℕ) (n : ℤ) (h : (d : ℚ) * (70 / 109) = n) : 109 ∣ d := by
  have h' : (d : ℤ) * 70 = 109 * n := by
    have : (d : ℚ) * 70 = 109 * n := by
      field_simp at h
      linarith
    exact_mod_cast this
  omega

/-- F₁₁ = 89 < 109. -/
theorem exceeds_fib : Nat.fib 11 = 89 ∧ Nat.fib 11 < 109 := by
  decide

end Queens11
