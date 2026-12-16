import NCProofs.NC.FalseStatements
import NCProofs.NC.Statements
open NC
theorem p2_solution : NC.Stmt.p2 := by
  intro A D b r R T hb hr hR hT hle hA hD hArr hSvc t ht
  have hR0 : 0 < R := hR
  obtain ⟨s, hs0, hst, hserv⟩ := hSvc (t + (T + b / R)) (by positivity)
  have harr := hArr s (t + (T + b / R)) hs0 (by linarith)
  simp [tokenBucket] at harr
  simp [rateLatency] at hserv
  by_cases h : t + (T + b / R) - s ≤ 0
  · have : t + (T + b / R) = s := by linarith
    subst s
    have := hA.2 (show t ≤ t + (T + b / R) by linarith)
    linarith
  · nlinarith [max_nonneg (t + (T + b / R) - s - T) 0]
