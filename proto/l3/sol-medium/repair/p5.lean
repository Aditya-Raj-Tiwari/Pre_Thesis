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

private theorem node_delay : NC.Stmt.p2 := by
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

private theorem tandem_service : NC.Stmt.p4 := by
  intro A M D R₁ T₁ R₂ T₂ hR₁ hT₁ hR₂ hT₂ hA hM hD h₁ h₂ t ht
  obtain ⟨u, hu, hut, h₂u⟩ := h₂ t ht
  obtain ⟨s, hs, hsu, h₁s⟩ := h₁ u hu
  refine ⟨s, hs, hsu.trans hut, ?_⟩
  have hmin : 0 ≤ min R₁ R₂ := le_min hR₁.le hR₂.le
  have hparts : max (t - s - (T₁ + T₂)) 0 ≤
      max (u - s - T₁) 0 + max (t - u - T₂) 0 := by
    apply max_le_iff.mpr
    constructor
    · linarith [le_max_left (u - s - T₁) 0, le_max_left (t - u - T₂) 0]
    · exact add_nonneg (le_max_right _ _) (le_max_right _ _)
  have hscaled := mul_le_mul_of_nonneg_left hparts hmin
  rw [mul_add] at hscaled
  have hscaled₁ := mul_le_mul_of_nonneg_right (min_le_left R₁ R₂)
    (le_max_right (u - s - T₁) 0)
  have hscaled₂ := mul_le_mul_of_nonneg_right (min_le_right R₁ R₂)
    (le_max_right (t - u - T₂) 0)
  unfold rateLatency at h₁s h₂u ⊢
  linarith

theorem p5_solution : NC.Stmt.p5 := by
  intro A M D b r R₁ T₁ R₂ T₂ hb hr hR₁ hT₁ hR₂ hT₂ hrR hA hM hD harr h₁ h₂ t ht
  have hservice := tandem_service A M D R₁ T₁ R₂ T₂ hR₁ hT₁ hR₂ hT₂ hA hM hD h₁ h₂
  exact node_delay A D b r (min R₁ R₂) (T₁ + T₂) hb hr
    (lt_min hR₁ hR₂) (add_nonneg hT₁ hT₂) hrR hA hD harr hservice t ht
