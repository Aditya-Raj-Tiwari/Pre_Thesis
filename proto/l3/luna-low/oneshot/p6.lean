import NCProofs.NC.FalseStatements
import NCProofs.NC.Statements
open NC
theorem p6_solution : NC.Stmt.p6 := by
  intro b r R₁ T₁ R₂ T₂ hb hr hR₁ hT₁ hR₂ hT₂
  have hm : 0 < min R₁ R₂ := lt_min hR₁ hR₂
  have h1 : min R₁ R₂ ≤ R₁ := min_le_left _ _
  have h2 : min R₁ R₂ ≤ R₂ := min_le_right _ _
  have := div_le_div_of_nonneg_left hb hm h1
  nlinarith [div_nonneg hb (le_of_lt h2)]
