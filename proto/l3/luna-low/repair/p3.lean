import NCProofs.NC.FalseStatements
import NCProofs.NC.Statements
open NC
theorem p3_solution : NC.Stmt.p3 := by
  intro A D b r R T hb hr hR hT hle hA hD hca hArr hSvc s t hs hst
  have hdt : D t - D s ≤ A t - A s := by linarith [hca t, hca s]
  have ha := hArr s t hs hst
  simp [tokenBucket] at ha
  exact le_trans hdt (by simpa [tokenBucket] using ha)
