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

theorem p7_solution : NC.Stmt.p7 := by
  intro b r R T hb hr hR hT hrR
  let delays : Set ℝ := {d | 0 ≤ d ∧ ∀ t, 0 ≤ t → tokenBucket b r t ≤ rateLatency R T (t + d)}
  have hdiv : 0 < b / R := div_pos hb hR
  have hmem : T + b / R ∈ delays := by
    refine ⟨add_nonneg hT hdiv.le, ?_⟩
    intro t ht
    rcases eq_or_lt_of_le ht with he | hp
    · subst t
      simp only [tokenBucket, le_refl, ite_true, zero_add]
      unfold rateLatency
      exact mul_nonneg hR.le (le_max_right _ _)
    · rw [tokenBucket, ite_eq_right (not_le.mpr hp)]
      exact linear_le_shifted_service b r R T t hR hrR ht
  have hbdd : BddBelow delays := ⟨0, fun _ hd => hd.1⟩
  change sInf delays = T + b / R
  apply le_antisymm (csInf_le hbdd hmem)
  refine le_csInf ⟨_, hmem⟩ ?_
  intro d hd
  by_contra! hsmall
  let t := (T + b / R - d) / 2
  have ht : 0 < t := by dsimp [t]; linarith
  have hdiff : t + d - T < b / R := by dsimp [t]; linarith
  have hmax : max (t + d - T) 0 < b / R := max_lt_iff.mpr ⟨hdiff, hdiv⟩
  have hlt := mul_lt_mul_of_pos_left hmax hR
  have hcancel := div_mul_cancel₀ b hR.ne'
  have htest := hd.2 t ht.le
  rw [tokenBucket, ite_eq_right (not_le.mpr ht), rateLatency] at htest
  nlinarith only [htest, hlt, hcancel, mul_nonneg hr ht.le]
