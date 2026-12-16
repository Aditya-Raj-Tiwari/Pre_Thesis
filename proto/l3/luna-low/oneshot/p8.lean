import NCProofs.NC.FalseStatements
import NCProofs.NC.Statements
open NC
theorem p8_refuted : ¬ NC.Stmt.p8 := by
  intro h
  let A : ℝ → ℝ := fun t => if t ≤ 0 then 0 else 2*t
  let D : ℝ → ℝ := fun t => if t ≤ 0 then 0 else t
  have hcA : IsCumulative A := by simp [A, IsCumulative, Monotone]; intro a b hab; split_ifs <;> linarith
  have hcD : IsCumulative D := by simp [D, IsCumulative, Monotone]; intro a b hab; split_ifs <;> linarith
  have ha : HasArrivalCurve A (tokenBucket 0 2) := by
    intro s t hs hst; simp [A, tokenBucket]; split_ifs <;> linarith
  have hs : HasServiceCurve A D (rateLatency 1 0) := by
    intro t ht; refine ⟨0, le_rfl, ht, ?_⟩; simp [A, D, rateLatency]; linarith
  have := h A D 0 2 1 0 (by norm_num) (by norm_num) (by norm_num) (by norm_num) hcA hcD ha hs 1 (by norm_num)
  norm_num [A, D] at this
