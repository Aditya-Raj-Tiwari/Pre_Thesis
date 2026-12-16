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

theorem p3_solution : NC.Stmt.p3 := by
  intro A D b r R T hb hr hR hT hrR hA hD hcausal harr hserv s t hs hst
  by_cases he : s = t
  · subst t
    simp [tokenBucket]
  · have hlt : s < t := lt_of_le_of_ne hst he
    obtain ⟨u, hu, hus, hservice⟩ := hserv s hs
    have hut : u ≤ t := hus.trans hst
    have harrival := harr u t hu hut
    have hbucket := tokenBucket_le_linear b r (t - u) hb hr (sub_nonneg.mpr hut)
    have hrate := rateLatency_ge_rate r R T (s - u) hr hrR
    rw [tokenBucket, if_neg (not_le.mpr (sub_pos.mpr hlt))]
    linarith [hcausal t]
