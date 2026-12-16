import NCProofs.NC.FalseStatements
import NCProofs.NC.Statements

open NC

theorem p6_solution : NC.Stmt.p6 := by
  intro b r R₁ T₁ R₂ T₂ hb hr hR₁ hT₁ hR₂ hT₂
  have hburst : 0 ≤ r * T₁ := mul_nonneg hr hT₁
  have hsecond := div_nonneg (add_nonneg hb hburst) hR₂.le
  have hfirst := div_nonneg hb hR₁.le
  rcases le_total R₁ R₂ with h | h
  · rw [min_eq_left h]
    linarith
  · rw [min_eq_right h]
    have hle : b / R₂ ≤ (b + r * T₁) / R₂ :=
      div_le_div_of_nonneg_right (le_add_of_nonneg_right hburst) hR₂.le
    linarith
