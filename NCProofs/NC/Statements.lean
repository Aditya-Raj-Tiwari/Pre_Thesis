module

public import NCProofs.NC.Core

/-!
# Frozen benchmark statements (pilot)

Each problem is a `Prop`. A solution is a file containing
`theorem pK_solution : NC.Stmt.pK := by ...`. Because the statement lives in
this compiled module, a solution cannot change it.
-/

@[expose] public section

namespace NC.Stmt

/-- P1 (single node, backlog): token bucket `(b, r)` through rate-latency
`(R, T)` with `r ≤ R` has backlog at most `b + r T`. -/
def p1 : Prop :=
  ∀ (A D : ℝ → ℝ) (b r R T : ℝ), 0 ≤ b → 0 ≤ r → 0 < R → 0 ≤ T → r ≤ R →
    IsCumulative A → IsCumulative D →
    HasArrivalCurve A (tokenBucket b r) → HasServiceCurve A D (rateLatency R T) →
    ∀ t, 0 ≤ t → A t - D t ≤ b + r * T

/-- P2 (single node, delay): same setting, virtual delay at most `T + b / R`. -/
def p2 : Prop :=
  ∀ (A D : ℝ → ℝ) (b r R T : ℝ), 0 ≤ b → 0 ≤ r → 0 < R → 0 ≤ T → r ≤ R →
    IsCumulative A → IsCumulative D →
    HasArrivalCurve A (tokenBucket b r) → HasServiceCurve A D (rateLatency R T) →
    ∀ t, 0 ≤ t → A t ≤ D (t + (T + b / R))

/-- P3 (single node, output arrival curve): a causal server (`D ≤ A`) turns
token bucket `(b, r)` into token bucket `(b + r T, r)`. -/
def p3 : Prop :=
  ∀ (A D : ℝ → ℝ) (b r R T : ℝ), 0 ≤ b → 0 ≤ r → 0 < R → 0 ≤ T → r ≤ R →
    IsCumulative A → IsCumulative D → (∀ t, D t ≤ A t) →
    HasArrivalCurve A (tokenBucket b r) → HasServiceCurve A D (rateLatency R T) →
    HasArrivalCurve D (tokenBucket (b + r * T) r)

/-- P4 (composition): two rate-latency servers in tandem offer the
rate-latency service curve `(min R₁ R₂, T₁ + T₂)`. -/
def p4 : Prop :=
  ∀ (A M D : ℝ → ℝ) (R₁ T₁ R₂ T₂ : ℝ), 0 < R₁ → 0 ≤ T₁ → 0 < R₂ → 0 ≤ T₂ →
    IsCumulative A → IsCumulative M → IsCumulative D →
    HasServiceCurve A M (rateLatency R₁ T₁) → HasServiceCurve M D (rateLatency R₂ T₂) →
    HasServiceCurve A D (rateLatency (min R₁ R₂) (T₁ + T₂))

/-- P5 (composition, pay bursts only once): end-to-end virtual delay of a
token-bucket flow through two rate-latency servers is at most
`T₁ + T₂ + b / min R₁ R₂`. -/
def p5 : Prop :=
  ∀ (A M D : ℝ → ℝ) (b r R₁ T₁ R₂ T₂ : ℝ), 0 ≤ b → 0 ≤ r →
    0 < R₁ → 0 ≤ T₁ → 0 < R₂ → 0 ≤ T₂ → r ≤ min R₁ R₂ →
    IsCumulative A → IsCumulative M → IsCumulative D →
    HasArrivalCurve A (tokenBucket b r) →
    HasServiceCurve A M (rateLatency R₁ T₁) → HasServiceCurve M D (rateLatency R₂ T₂) →
    ∀ t, 0 ≤ t → A t ≤ D (t + (T₁ + T₂ + b / min R₁ R₂))

/-- P6 (relation): the pay-bursts-only-once bound is never worse than adding
the per-hop bounds (second hop sees burst `b + r T₁`). -/
def p6 : Prop :=
  ∀ (b r R₁ T₁ R₂ T₂ : ℝ), 0 ≤ b → 0 ≤ r → 0 < R₁ → 0 ≤ T₁ → 0 < R₂ → 0 ≤ T₂ →
    T₁ + T₂ + b / min R₁ R₂ ≤ (T₁ + b / R₁) + (T₂ + (b + r * T₁) / R₂)

/-- P7 (hard probe, exact delay bound): for a strictly positive burst, the
horizontal deviation between token bucket and rate-latency is exactly
`T + b / R` (this needs both validity and tightness). -/
def p7 : Prop :=
  ∀ (b r R T : ℝ), 0 < b → 0 ≤ r → 0 < R → 0 ≤ T → r ≤ R →
    hDev (tokenBucket b r) (rateLatency R T) = T + b / R

end NC.Stmt
