import NCProofs.NC.FalseStatements

open NC

theorem p8_refuted : ¬ NC.Stmt.p8 := by
  intro h
  have hA : IsCumulative (fun t : ℝ => 2 * t) := by
    refine ⟨by norm_num, ?_⟩
    intro x y hxy
    exact mul_le_mul_of_nonneg_left hxy (by norm_num)
  have hD : IsCumulative (fun t : ℝ => t) := ⟨rfl, fun _ _ hxy => hxy⟩
  have harr : HasArrivalCurve (fun t : ℝ => 2 * t) (tokenBucket 0 2) := by
    intro s t hs hst
    change 2 * t - 2 * s ≤ tokenBucket 0 2 (t - s)
    unfold tokenBucket
    split <;> linarith
  have hserv : HasServiceCurve (fun t : ℝ => 2 * t) (fun t => t) (rateLatency 1 0) := by
    intro t ht
    refine ⟨0, le_rfl, ht, ?_⟩
    simp [rateLatency, max_eq_left ht]
  have hbad := h (fun t => 2 * t) (fun t => t) 0 2 1 0
    (by norm_num) (by norm_num) (by norm_num) (by norm_num) hA hD harr hserv 1 (by norm_num)
  norm_num at hbad
