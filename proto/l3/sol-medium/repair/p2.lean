import NCProofs.NC.FalseStatements
import NCProofs.NC.Statements

open NC

private theorem linear_le_shifted_service (b r R T x : ℝ) (hR : 0 < R)
    (hrR : r ≤ R) (hx : 0 ≤ x) :
    b + r * x ≤ rateLatency R T (x + (T + b / R)) := by
  have hmul := mul_le_mul_of_nonneg_right hrR hx
  have hdiv := div_mul_cancel₀ b hR.ne'
  have hmax : R * (x + (T + b / R) - T) ≤ rateLatency R T (x + (T + b / R)) := by
    unfold rateLatency
    exact mul_le_mul_of_nonneg_left (le_max_left _ _) hR.le
  calc
    b + r * x ≤ b + R * x := by linarith only [hmul]
    _ = R * (x + (T + b / R) - T) := by nlinarith only [hdiv]
    _ ≤ _ := hmax

theorem p2_solution : NC.Stmt.p2 := by
  intro A D b r R T hb hr hR hT hrR hA hD harr hserv t ht
  have hd : 0 ≤ T + b / R := add_nonneg hT (div_nonneg hb hR.le)
  obtain ⟨s, hs, _, hservice⟩ := hserv (t + (T + b / R)) (add_nonneg ht hd)
  by_cases hts : t ≤ s
  · have hnonneg : 0 ≤ rateLatency R T (t + (T + b / R) - s) := by
      unfold rateLatency
      exact mul_nonneg hR.le (le_max_right _ _)
    linarith [hA.2 hts]
  · have hst : s < t := lt_of_not_ge hts
    have harrival := harr s t hs hst.le
    have hservice' := linear_le_shifted_service b r R T (t - s) hR hrR (sub_nonneg.mpr hst.le)
    rw [show t - s + (T + b / R) = t + (T + b / R) - s by ring] at hservice'
    rw [tokenBucket, ite_eq_right (not_le.mpr (sub_pos.mpr hst))] at harrival
    linarith
