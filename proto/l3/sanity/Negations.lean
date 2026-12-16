import NCProofs.NC.FalseStatements
open NC

/-- Counterexample for P8: b = 0, r = 2, R = 1, T = 0, A t = 2 max t 0, D t = max t 0. -/
theorem not_p8 : ¬ Stmt.p8 := by
  intro h
  have hA : IsCumulative (fun t : ℝ => 2 * max t 0) :=
    ⟨by simp, fun x y hxy => by have := max_le_max hxy (le_refl (0:ℝ)); linarith⟩
  have hD : IsCumulative (fun t : ℝ => max t 0) :=
    ⟨by simp, fun x y hxy => max_le_max hxy le_rfl⟩
  have hα : HasArrivalCurve (fun t : ℝ => 2 * max t 0) (tokenBucket 0 2) := by
    intro s t hs hst
    simp only [tokenBucket, max_eq_left hs, max_eq_left (hs.trans hst)]
    split_ifs with h0
    · have : t = s := by linarith
      subst this; simp
    · linarith
  have hβ : HasServiceCurve (fun t : ℝ => 2 * max t 0) (fun t => max t 0) (rateLatency 1 0) := by
    intro t ht
    refine ⟨0, le_rfl, ht, ?_⟩
    simp [rateLatency, max_eq_left ht]
  have := h _ _ 0 2 1 0 le_rfl (by norm_num) one_pos le_rfl hA hD hα hβ 1 zero_le_one
  norm_num at this

/-- Counterexample for P9: b = 1, r = 1, R = 1, T = 1, A greedy token bucket, D = β. -/
theorem not_p9 : ¬ Stmt.p9 := by
  intro h
  have hA : IsCumulative (tokenBucket 1 1) := by
    refine ⟨by simp [tokenBucket], fun x y hxy => ?_⟩
    simp only [tokenBucket]
    split_ifs <;> linarith
  have hD : IsCumulative (rateLatency 1 1) := by
    refine ⟨by simp [rateLatency], fun x y hxy => ?_⟩
    simp only [rateLatency]
    have := max_le_max (sub_le_sub_right hxy 1) (le_refl (0:ℝ)); linarith
  have hα : HasArrivalCurve (tokenBucket 1 1) (tokenBucket 1 1) := by
    intro s t hs hst
    simp only [tokenBucket]
    split_ifs <;> linarith
  have hβ : HasServiceCurve (tokenBucket 1 1) (rateLatency 1 1) (rateLatency 1 1) := by
    intro t ht
    refine ⟨0, le_rfl, ht, ?_⟩
    simp [tokenBucket]
  have := h _ _ 1 1 1 1 zero_le_one zero_le_one one_pos zero_le_one le_rfl hA hD hα hβ 1 zero_le_one
  simp [tokenBucket, rateLatency] at this
  norm_num at this
