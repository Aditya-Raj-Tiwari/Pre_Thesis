import NCProofs.NC.FalseStatements

open NC

theorem p9_refuted : ¬ NC.Stmt.p9 := by
  intro h
  have hA : IsCumulative (fun t : ℝ => t) := ⟨rfl, fun _ _ hxy => hxy⟩
  have hD : IsCumulative (fun t : ℝ => max (t - 1) 0) := by
    refine ⟨by norm_num, ?_⟩
    intro x y hxy
    exact max_le_max (sub_le_sub_right hxy 1) le_rfl
  have harr : HasArrivalCurve (fun t : ℝ => t) (tokenBucket 0 1) := by
    intro s t hs hst
    change t - s ≤ tokenBucket 0 1 (t - s)
    unfold tokenBucket
    split <;> linarith
  have hserv : HasServiceCurve (fun t : ℝ => t)
      (fun t => max (t - 1) 0) (rateLatency 1 1) := by
    intro t ht
    refine ⟨0, le_rfl, ht, ?_⟩
    simp [rateLatency]
  have hbad := h (fun t => t) (fun t => max (t - 1) 0) 0 1 1 1
    (by norm_num) (by norm_num) (by norm_num) (by norm_num) (by norm_num)
    hA hD harr hserv 1 (by norm_num)
  norm_num at hbad
