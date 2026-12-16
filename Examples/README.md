# Examples

## Overview

Standalone negative-case Lean 4 proof files exercising proof-checker failure modes (smuggled custom axiom, failing tactic, and `sorry`) against the warm-up inequality `T ≤ T + b / R`. Excluded from default Lake library builds (`[lakefile.toml:defaultTargets]` only includes `NCProofs`).

## Interface

- `[Axiom.lean:cheat]`: `axiom cheat : ∀ (b R T : ℝ), T ≤ T + b / R` (imports `Mathlib`).
- `[Axiom.lean:delay_ge_latency_axiom]`: `theorem delay_ge_latency_axiom (b R T : ℝ) (hR : 0 < R) (hb : 0 ≤ b) : T ≤ T + b / R := cheat b R T`.
- `[Broken.lean:delay_ge_latency_broken]`: `theorem delay_ge_latency_broken (b R T : ℝ) (hR : 0 < R) (hb : 0 ≤ b) : T ≤ T + b / R := by linarith` (imports `Mathlib`).
- `[Sorry.lean:delay_ge_latency_sorry]`: `theorem delay_ge_latency_sorry (b R T : ℝ) (hR : 0 < R) (hb : 0 ≤ b) : T ≤ T + b / R := by sorry` (imports `Mathlib`).

## Invariants

- `[Axiom.lean:cheat]` and `[Axiom.lean:delay_ge_latency_axiom]`: Introduces an unguarded custom axiom `cheat` and delegates `delay_ge_latency_axiom` (requiring `hR : 0 < R` and `hb : 0 ≤ b`) directly to it so axiom inspection (`#print axioms`) must mark the proof failed.
- `[Broken.lean:delay_ge_latency_broken]`: Invokes `by linarith` directly under `hR : 0 < R` and `hb : 0 ≤ b` without supplying `0 ≤ b / R`, so Lean must reject compilation.
- `[Sorry.lean:delay_ge_latency_sorry]`: Closes the goal under `hR : 0 < R` and `hb : 0 ≤ b` with `by sorry`, so compilation warns about `sorry` and the proof checker must mark it failed.
- `[lakefile.toml:defaultTargets]`: Keeps `Examples` outside the `NCProofs` default Lake library target (`[lakefile.toml:lean_lib]` only declares `NCProofs`) so intentionally broken/invalid files do not break `lake build`.

## Side Effects

- None

## Verification

- Run: `lake env lean Examples/Broken.lean` (expected non-zero exit)
- Run: `scripts/check.sh Examples/Sorry.lean delay_ge_latency_sorry` (expected `FAIL`)
- Run: `scripts/check.sh Examples/Axiom.lean delay_ge_latency_axiom` (expected `FAIL`)
