import NCProofs.NC.Core

/-!
A formal companion to tasks A and D. Quantities are in kbit and ms.
The first theorem handles every nonnegative second latency, and every admissible
flow in the project's attained-service model. The second constructs one witness.
-/
open NC

namespace TandemPilot

/-- With burst 20, rate 2 and servers (10,1) and (5,L), delay ≤ 1 + L + 4. -/
theorem delay_bound (A M D : ℝ → ℝ) (L : ℝ) (hL : 0 ≤ L)
    (hA : IsCumulative A) (ha : HasArrivalCurve A (tokenBucket 20 2))
    (h₁ : HasServiceCurve A M (rateLatency 10 1))
    (h₂ : HasServiceCurve M D (rateLatency 5 L)) (t : ℝ) (ht : 0 ≤ t) :
    A t ≤ D (t + (1 + L + 4)) := by
  obtain ⟨u, hu, _, huD⟩ := h₂ (t + (1 + L + 4)) (by linarith)
  obtain ⟨s, hs, _, hsM⟩ := h₁ u hu
  unfold rateLatency at huD hsM
  have hn₁ := le_max_right (u - s - 1) (0 : ℝ)
  have hn₂ := le_max_right (t + (1 + L + 4) - u - L) (0 : ℝ)
  rcases le_or_gt t s with h | h
  · linarith [hA.2 h]
  · have inc := ha s t hs h.le
    rw [tokenBucket, ite_eq_right (not_le.mpr (sub_pos.mpr h))] at inc
    have low₁ := le_max_left (u - s - 1) (0 : ℝ)
    have low₂ := le_max_left (t + (1 + L + 4) - u - L) (0 : ℝ)
    linarith

/-- At L=3 the same 7 ms claim fails for a single burst just after zero.
    Both servers are causal and all three cumulative curves eventually reach 20. -/
theorem seven_fails :
    ∃ A M D : ℝ → ℝ, IsCumulative A ∧ IsCumulative M ∧ IsCumulative D ∧
      (∀ t, D t ≤ M t ∧ M t ≤ A t) ∧
      (∀ t, 8 ≤ t → A t = 20 ∧ M t = 20 ∧ D t = 20) ∧
      HasArrivalCurve A (tokenBucket 20 2) ∧
      HasServiceCurve A M (rateLatency 10 1) ∧
      HasServiceCurve M D (rateLatency 5 3) ∧
      A (1/2) = 20 ∧ D (1/2 + 7) = 35/2 ∧ D (1/2 + 7) < A (1/2) := by
  let A : ℝ → ℝ := fun t => if t ≤ 0 then 0 else 20
  let M : ℝ → ℝ := fun t => min 20 (10 * max (t - 1) 0)
  let D : ℝ → ℝ := fun t => min 20 (5 * max (t - 4) 0)
  refine ⟨A, M, D, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_⟩
  · refine ⟨by norm_num [A], ?_⟩
    intro x y h
    dsimp [A]
    split_ifs <;> linarith
  · refine ⟨by norm_num [M], ?_⟩
    intro x y h
    dsimp [M]
    gcongr
  · refine ⟨by norm_num [D], ?_⟩
    intro x y h
    dsimp [D]
    gcongr
  · intro t
    constructor
    · apply min_le_min le_rfl
      have h := max_le_max (show t - 4 ≤ t - 1 by linarith) (le_refl (0 : ℝ))
      linarith [le_max_right (t - 1) (0 : ℝ)]
    · by_cases ht : t ≤ 0
      · simp [M, A, ht, max_eq_right (show t-1 ≤ 0 by linarith)]
      · simp [M, A, ht]
  · intro t ht
    have hm : 20 ≤ 10 * max (t - 1) 0 := by linarith [le_max_left (t - 1) (0 : ℝ)]
    have hd : 20 ≤ 5 * max (t - 4) 0 := by linarith [le_max_left (t - 4) (0 : ℝ)]
    simp [A, M, D, min_eq_left hm, min_eq_left hd, show ¬ t ≤ 0 by linarith]
  · intro s t hs hst
    rcases hst.eq_or_lt with h | h
    · simp [h, tokenBucket]
    · dsimp [A, tokenBucket]
      split_ifs <;> linarith
  · intro t ht
    by_cases h : 20 ≤ 10 * max (t - 1) 0
    · refine ⟨t, ht, le_rfl, ?_⟩
      norm_num [M, min_eq_left h, A, rateLatency]
      split_ifs <;> norm_num
    · refine ⟨0, le_rfl, ht, ?_⟩
      simp [A, M, rateLatency, min_eq_right (le_of_not_ge h)]
  · intro t ht
    by_cases h : 20 ≤ 5 * max (t - 4) 0
    · refine ⟨t, ht, le_rfl, ?_⟩
      norm_num [D, min_eq_left h, M, rateLatency]
    · rcases le_or_gt 1 t with h1 | h1
      · refine ⟨1, by norm_num, h1, ?_⟩
        norm_num [D, min_eq_right (le_of_not_ge h), M, rateLatency,
          show t - 1 - 3 = t - 4 by ring]
      · refine ⟨t, ht, le_rfl, ?_⟩
        norm_num [M, D, rateLatency, max_eq_right (show t-1 ≤ 0 by linarith),
          max_eq_right (show t-4 ≤ 0 by linarith)]
  · norm_num [A, D]

end TandemPilot
