import NCProofs.NC.FalseStatements
import NCProofs.NC.Statements

open NC

private theorem rateLatency_ge_rate (r R T x : ℝ) (hr : 0 ≤ r) (hR : r ≤ R) :
    r * (x - T) ≤ rateLatency R T x := by
  unfold rateLatency
  exact (mul_le_mul_of_nonneg_left (le_max_left _ _) hr).trans
    (mul_le_mul_of_nonneg_right hR (le_max_right _ _))

private theorem tokenBucket_le_linear (b r x : ℝ) (hb : 0 ≤ b) (hr : 0 ≤ r)
    (hx : 0 ≤ x) : tokenBucket b r x ≤ b + r * x := by
  unfold tokenBucket
  split
  · exact add_nonneg hb (mul_nonneg hr hx)
  · exact le_rfl

theorem p1_solution : NC.Stmt.p1 := by
  intro A D b r R T hb hr hR hT hrR hA hD harr hserv t ht
  obtain ⟨s, hs, hst, hservice⟩ := hserv t ht
  have harrival := harr s t hs hst
  have hbucket := tokenBucket_le_linear b r (t - s) hb hr (sub_nonneg.mpr hst)
  have hrate := rateLatency_ge_rate r R T (t - s) hr hrR
  linarith
