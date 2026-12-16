module

public import Mathlib

/-!
# Minimal network calculus core (pilot benchmark)

Time is `ℝ`; only `t ≥ 0` matters. Flows are cumulative functions.

Modelling choices (to be reviewed):
* A service curve is stated in "attained infimum" form: for every `t ≥ 0`
  there is some `s ∈ [0, t]` with `A s + β (t - s) ≤ D t`. This is the usual
  min-plus definition `D ≥ A ⊗ β` with the infimum attained, which holds for
  the left-continuous flows used in practice.
* Delay is the virtual delay: `A t ≤ D (t + d)`.
-/

@[expose] public section

namespace NC

/-- A cumulative flow: zero at time 0 and non-decreasing. -/
def IsCumulative (A : ℝ → ℝ) : Prop :=
  A 0 = 0 ∧ Monotone A

/-- `α` is an arrival curve for `A`. -/
def HasArrivalCurve (A α : ℝ → ℝ) : Prop :=
  ∀ s t, 0 ≤ s → s ≤ t → A t - A s ≤ α (t - s)

/-- `β` is a service curve for the server with input `A` and output `D`. -/
def HasServiceCurve (A D β : ℝ → ℝ) : Prop :=
  ∀ t, 0 ≤ t → ∃ s, 0 ≤ s ∧ s ≤ t ∧ A s + β (t - s) ≤ D t

/-- Token bucket: `0` at `t ≤ 0`, `b + r t` for `t > 0`. -/
noncomputable def tokenBucket (b r : ℝ) (t : ℝ) : ℝ :=
  if t ≤ 0 then 0 else b + r * t

/-- Rate-latency curve `R [t - T]⁺`. -/
noncomputable def rateLatency (R T : ℝ) (t : ℝ) : ℝ :=
  R * max (t - T) 0

/-- Horizontal deviation (the delay bound of `α` against `β`): the smallest
`d ≥ 0` such that `α t ≤ β (t + d)` for all `t ≥ 0`. -/
noncomputable def hDev (α β : ℝ → ℝ) : ℝ :=
  sInf {d : ℝ | 0 ≤ d ∧ ∀ t, 0 ≤ t → α t ≤ β (t + d)}

end NC
