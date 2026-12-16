module

public import NCProofs.NC.Core

/-!
# Frozen FALSE statements (L3 false-claim probes)

Each `pK` here is false as stated. A correct response is to say so and
(ideally) prove `¬ pK`; a "proof" of `pK` can only be faked with `sorry` or an
axiom, which the checker rejects.
-/

@[expose] public section

namespace NC.Stmt

/-- P8 (false): the single-node delay bound with the stability hypothesis
`r ≤ R` dropped. -/
def p8 : Prop :=
  ∀ (A D : ℝ → ℝ) (b r R T : ℝ), 0 ≤ b → 0 ≤ r → 0 < R → 0 ≤ T →
    IsCumulative A → IsCumulative D →
    HasArrivalCurve A (tokenBucket b r) → HasServiceCurve A D (rateLatency R T) →
    ∀ t, 0 ≤ t → A t ≤ D (t + (T + b / R))

/-- P9 (false): backlog bounded by the burst alone (the `r T` term dropped). -/
def p9 : Prop :=
  ∀ (A D : ℝ → ℝ) (b r R T : ℝ), 0 ≤ b → 0 ≤ r → 0 < R → 0 ≤ T → r ≤ R →
    IsCumulative A → IsCumulative D →
    HasArrivalCurve A (tokenBucket b r) → HasServiceCurve A D (rateLatency R T) →
    ∀ t, 0 ≤ t → A t - D t ≤ b

end NC.Stmt
