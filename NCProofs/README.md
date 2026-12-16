# NCProofs

## Overview

Lean 4 library (`[lakefile.toml:lean_lib.NCProofs]`) built against `mathlib` v4.36.0 containing proven real-arithmetic warm-up bounds in `Basic.lean` and the core network calculus definitions and frozen benchmark statements under `./NC/`.

## Interface

- `[Basic.lean:module]`, `[Basic.lean:public import Mathlib]`, and `[Basic.lean:@[expose] public section]`: Lean module-system file exposing all declarations in `namespace NCProofs`.
- `[Basic.lean:NCProofs.delay_ge_latency]`: `theorem delay_ge_latency (b R T : ℝ) (hR : 0 < R) (hb : 0 ≤ b) : T ≤ T + b / R`.
- `[Basic.lean:NCProofs.delay_antitone_in_rate]`: `theorem delay_antitone_in_rate (b R₁ R₂ T : ℝ) (hb : 0 ≤ b) (h₁ : 0 < R₁) (h : R₁ ≤ R₂) : T + b / R₂ ≤ T + b / R₁`.
- `[Basic.lean:NCProofs.backlog_ge_burst]`: `theorem backlog_ge_burst (b r T : ℝ) (hr : 0 ≤ r) (hT : 0 ≤ T) : b ≤ b + r * T`.
- `[lakefile.toml:lean_lib.NCProofs]`: Library and default Lake target (`defaultTargets = ["NCProofs"]`).
- Subdirectories:
  - `NC`: [./NC/README.md](./NC/README.md) - Minimal network calculus core definitions (`NC.IsCumulative`, `NC.HasArrivalCurve`, `NC.HasServiceCurve`, `NC.tokenBucket`, `NC.rateLatency`, `NC.hDev`) and frozen benchmark statements (`NC.Stmt.p1` through `NC.Stmt.p7`).

## Invariants

- `[Basic.lean:module]` and `[Basic.lean:@[expose] public section]`: All `NCProofs` warm-up theorems are publicly exposed under Lean's module system.
- `[Basic.lean:NCProofs.delay_ge_latency]`: Requires `0 < R` and `0 ≤ b` over `ℝ`.
- `[Basic.lean:NCProofs.delay_antitone_in_rate]`: Requires `0 ≤ b`, `0 < R₁`, and `R₁ ≤ R₂` over `ℝ`.
- `[Basic.lean:NCProofs.backlog_ge_burst]`: Requires `0 ≤ r` and `0 ≤ T` over `ℝ`.
- `[lakefile.toml:leanOptions.relaxedAutoImplicit]`: Enforces `relaxedAutoImplicit = false`.
- `[lakefile.toml:leanOptions.maxSynthPendingDepth]`: Sets `maxSynthPendingDepth = 3`.
- `[lakefile.toml:leanOptions.pp.unicode.fun]`: Sets `pp.unicode.fun = true`.

## Side Effects

- None

## Verification

- Run: `lake build`
- Run: `scripts/check.sh NCProofs/Basic.lean NCProofs.delay_ge_latency NCProofs.delay_antitone_in_rate NCProofs.backlog_ge_burst`
