import NCProofs.NC.FalseStatements
import NCProofs.NC.Statements
open NC
theorem p1_solution : NC.Stmt.p1 := by
  intro A D b r R T hb hr hR hT hle hA hD hArr hSvc t ht
  obtain ⟨s, hs0, hst, hserv⟩ := hSvc t ht
  have harr := hArr s t hs0 hst
  by_cases hs : t - s ≤ 0
  · have : t = s := by linarith
    subst t
    simp [IsCumulative] at hA hD
    linarith
  · simp [tokenBucket, hs] at harr
    simp [rateLatency]
    have hm : 0 ≤ max (t - s - T) 0 := le_max_right _ _
    have hbeta : R * max (t - s - T) 0 ≤ R * (t - s - T) := by
      rcases le_total (t - s - T) 0 with h | h <;> simp [h, max_eq_left, max_eq_right]
    nlinarith
