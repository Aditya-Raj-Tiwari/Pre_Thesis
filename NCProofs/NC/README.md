# NCProofs/NC

## Overview

Defines the minimal Lean 4 network calculus specification core (`Core.lean`) over real-valued cumulative flows and a frozen set of seven `Prop`-valued benchmark problem statements (`Statements.lean`). Both modules belong to the `NCProofs` Lean library (`[lakefile.toml:lean_lib.NCProofs]`) built against `mathlib` v4.36.0 (`[lakefile.toml:require.mathlib]`).

## Interface

- `[Core.lean:module]` and `[Core.lean:public import Mathlib]`: Lean module-system file importing `Mathlib` publicly.
- `[Core.lean:@[expose] public section]`: Exposes all `NC` declarations and definition bodies publicly.
- `[Core.lean:NC]`: Public namespace defining core network calculus primitives:
  - `[Core.lean:NC.IsCumulative]`: `def IsCumulative (A : ℝ → ℝ) : Prop := A 0 = 0 ∧ Monotone A`.
  - `[Core.lean:NC.HasArrivalCurve]`: `def HasArrivalCurve (A α : ℝ → ℝ) : Prop := ∀ s t, 0 ≤ s → s ≤ t → A t - A s ≤ α (t - s)`.
  - `[Core.lean:NC.HasServiceCurve]`: `def HasServiceCurve (A D β : ℝ → ℝ) : Prop := ∀ t, 0 ≤ t → ∃ s, 0 ≤ s ∧ s ≤ t ∧ A s + β (t - s) ≤ D t`.
  - `[Core.lean:NC.tokenBucket]`: `noncomputable def tokenBucket (b r : ℝ) (t : ℝ) : ℝ := if t ≤ 0 then 0 else b + r * t`.
  - `[Core.lean:NC.rateLatency]`: `noncomputable def rateLatency (R T : ℝ) (t : ℝ) : ℝ := R * max (t - T) 0`.
  - `[Core.lean:NC.hDev]`: `noncomputable def hDev (α β : ℝ → ℝ) : ℝ := sInf {d : ℝ | 0 ≤ d ∧ ∀ t, 0 ≤ t → α t ≤ β (t + d)}`.
- `[Statements.lean:module]` and `[Statements.lean:public import NCProofs.NC.Core]`: Lean module-system file importing `NCProofs.NC.Core` publicly.
- `[Statements.lean:@[expose] public section]`: Exposes all `NC.Stmt` problem propositions publicly.
- `[Statements.lean:NC.Stmt]`: Public namespace containing seven `Prop` benchmark statements:
  - `[Statements.lean:NC.Stmt.p1]`: Single-node backlog bound `A t - D t ≤ b + r * T` for token bucket `(b, r)` through rate-latency `(R, T)`.
  - `[Statements.lean:NC.Stmt.p2]`: Single-node virtual delay bound `A t ≤ D (t + (T + b / R))`.
  - `[Statements.lean:NC.Stmt.p3]`: Single-node output arrival curve `HasArrivalCurve D (tokenBucket (b + r * T) r)`.
  - `[Statements.lean:NC.Stmt.p4]`: Tandem composition of rate-latency servers `(R₁, T₁)` and `(R₂, T₂)` yielding `HasServiceCurve A D (rateLatency (min R₁ R₂) (T₁ + T₂))`.
  - `[Statements.lean:NC.Stmt.p5]`: Tandem pay-bursts-only-once virtual delay bound `A t ≤ D (t + (T₁ + T₂ + b / min R₁ R₂))`.
  - `[Statements.lean:NC.Stmt.p6]`: Algebraic inequality `T₁ + T₂ + b / min R₁ R₂ ≤ (T₁ + b / R₁) + (T₂ + (b + r * T₁) / R₂)`.
  - `[Statements.lean:NC.Stmt.p7]`: Exact horizontal deviation `hDev (tokenBucket b r) (rateLatency R T) = T + b / R`.

## Invariants

- `[lakefile.toml:relaxedAutoImplicit]`: Unbound identifiers are not implicitly generalized (`relaxedAutoImplicit = false`).
- `[Core.lean:@[expose] public section]` and `[Statements.lean:@[expose] public section]`: Under Lean's module system (`[Core.lean:module]`, `[Statements.lean:module]`), definitions in `NC` and `NC.Stmt` remain publicly exposed so downstream proof files can unfold them without modifying the frozen statements.
- `[Core.lean:NC.IsCumulative]`: Cumulative flows satisfy `A 0 = 0` and `Monotone A`.
- `[Core.lean:NC.HasServiceCurve]`: Service curves use attained-infimum form (`∃ s, 0 ≤ s ∧ s ≤ t ∧ A s + β (t - s) ≤ D t`).
- `[Core.lean:NC.tokenBucket]`: Evaluates to `0` for `t ≤ 0` and `b + r * t` for `t > 0`.
- `[Core.lean:NC.rateLatency]`: Clamps shifted time at zero via `max (t - T) 0`.
- `[Core.lean:NC.hDev]`: Takes `sInf` strictly over non-negative shifts `0 ≤ d` satisfying `∀ t, 0 ≤ t → α t ≤ β (t + d)`.
- `[Statements.lean:NC.Stmt.p1]` through `[Statements.lean:NC.Stmt.p7]`: Service rates (`R`, `R₁`, `R₂`) are strictly positive (`0 < ...`), latencies (`T`, `T₁`, `T₂`) and arrival rate `r` are non-negative, stability (`r ≤ R` or `r ≤ min R₁ R₂`) is required in `p1`, `p2`, `p3`, `p5`, `p7`, causality (`∀ t, D t ≤ A t`) is required in `p3`, and strict burst (`0 < b`) is required in `p7`.

## Side Effects

- None

## Verification

- Run: `lake build`
