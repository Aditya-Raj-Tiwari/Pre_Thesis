import NCProofs.NC.FalseStatements
import NCProofs.NC.Statements

open NC

theorem p4_solution : NC.Stmt.p4 := by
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
