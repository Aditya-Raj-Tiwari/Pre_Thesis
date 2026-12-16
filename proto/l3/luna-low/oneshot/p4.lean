import NCProofs.NC.FalseStatements
import NCProofs.NC.Statements
open NC
theorem p4_solution : NC.Stmt.p4 := by
  intro A M D R₁ T₁ R₂ T₂ hR₁ hT₁ hR₂ hT₂ hA hM hD hS₁ hS₂ t ht
  obtain ⟨u, hu0, hut, hu⟩ := hS₁ t ht
  obtain ⟨v, hv0, hvu, hv⟩ := hS₂ (t-u) (by linarith)
  refine ⟨u+v, by linarith, by linarith, ?_⟩
  simp [rateLatency] at hu hv ⊢
  have hmin : min R₁ R₂ ≤ R₁ := min_le_left _ _
  have hmin' : min R₁ R₂ ≤ R₂ := min_le_right _ _
  nlinarith [max_nonneg (t-u-T₁) 0, max_nonneg (t-u-v-T₂) 0]
