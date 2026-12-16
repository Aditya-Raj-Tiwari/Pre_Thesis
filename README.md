# Pre-thesis: verifying LLM-generated network calculus proofs

## System Overview

Preparation work for my bachelor thesis on checking network calculus (NC)
proofs written by LLMs:

- `docs/NC_Proof_Verification_Findings.pdf`: findings, related work and the
  proposed verification framework (source: `docs/findings.html`).
- A Lean 4 + Mathlib project (`NCProofs`) defining warm-up bounds, a minimal
  network calculus specification core, and frozen benchmark statements, paired
  with a shell proof-checker (`scripts/check.sh`) and negative-case examples
  (`Examples/`).
- A Python environment (`nc-proofs-tools`, non-packaged `uv` project) with
  numeric and symbolic NC tools (`sympy`, `z3-solver`, `panco`) for answer
  checking (`tools/smoke_test.py`).

## Local Interface & Invariants

- `[NCProofs.lean:import NCProofs.Basic]`, `[NCProofs.lean:import NCProofs.NC.Core]`, and `[NCProofs.lean:import NCProofs.NC.Statements]`: Root library module re-exporting the warm-up lemmas, core NC definitions, and frozen benchmark statements.
- `[lakefile.toml:name]`, `[lakefile.toml:defaultTargets]`, and `[lakefile.toml:lean_lib]`: Declares Lake package and default library target `NCProofs` (version `0.1.0`, keywords `["math"]`).
- `[lakefile.toml:require]` and `[lean-toolchain:leanprover/lean4:v4.36.0]`: Pins Lean to `v4.36.0` and `mathlib` (`leanprover-community`) to matching `rev = "v4.36.0"`.
- `[lakefile.toml:leanOptions.pp.unicode.fun]`, `[lakefile.toml:leanOptions.relaxedAutoImplicit]`, and `[lakefile.toml:leanOptions.maxSynthPendingDepth]`: Enforces `pp.unicode.fun = true`, `relaxedAutoImplicit = false`, and `maxSynthPendingDepth = 3`.
- `[pyproject.toml:project]` and `[pyproject.toml:tool.uv.package]`: Declares Python environment `nc-proofs-tools` (`requires-python = ">=3.12,<3.14"`, `package = false`) with dependencies `sympy`, `z3-solver`, and `panco @ git+https://github.com/anne-bou/panco`.
- Local Side Effects: None.

## Subdirectories & System Boundaries

- `NCProofs`: [./NCProofs/README.md](./NCProofs/README.md) - Lean 4 `NCProofs` library containing real-arithmetic warm-up bounds (`Basic.lean`) and the `./NC/` network calculus core and frozen benchmark statements ([./NCProofs/NC/README.md](./NCProofs/NC/README.md)).
- `Examples`: [./Examples/README.md](./Examples/README.md) - Standalone negative-case Lean files (`Axiom.lean`, `Broken.lean`, `Sorry.lean`) excluded from `defaultTargets` to test proof-checker failure modes.
- `scripts`: [./scripts/README.md](./scripts/README.md) - Shell proof verifier (`check.sh`) checking Lean compilation, absence of `sorry`, and standard-axiom-only dependencies.

## Global Invariants

- `[lakefile.toml:require.rev]` and `[lean-toolchain:leanprover/lean4:v4.36.0]`: Lean toolchain and `mathlib` revisions remain locked to `v4.36.0` across the library.
- `[lakefile.toml:defaultTargets]`: Only `NCProofs` is built by default; intentionally invalid proof examples in `Examples/` stay outside `[lakefile.toml:lean_lib]` so `lake build` remains clean.
- `[Core.lean:@[expose] public section]`, `[Statements.lean:@[expose] public section]`, and `[Basic.lean:@[expose] public section]`: Library definitions and statements are publicly exposed under Lean's `module` system so candidate proof files can unfold definitions without modifying frozen statements.
- `[check.sh:status]`, `[check.sh:out]`, `[check.sh:line]`, and `[check.sh:axioms]`: Verification accepts a proof only when `lake env lean` exits `0`, emits no `sorry` warning, reports axioms for every named theorem, and depends solely on `propext`, `Classical.choice`, and `Quot.sound`.

## Global Side Effects

- `[check.sh:tmpdir]`, `[check.sh:tmp]`, `[check.sh:out]`, and `[check.sh:trap]`: Running `scripts/check.sh` creates a temporary directory (`mktemp -d`), copies the target `.lean` file with `#print axioms` commands appended, executes `lake env lean` in the repository root, writes compiler output and verdict (`PASS`/`FAIL`) to stdout (or usage to stderr), and removes the temporary directory on shell `EXIT`.

## System Verification

- Run: `lake build`
- Run: `scripts/check.sh NCProofs/Basic.lean NCProofs.delay_ge_latency`
- Run: `uv run python tools/smoke_test.py`

## What is installed

| Piece | Version | Purpose |
|---|---|---|
| elan (Homebrew `elan-init`) | 4.4.0 | Lean toolchain manager |
| Lean | 4.36.0 (pinned in `lean-toolchain`) | proof checker |
| Mathlib | v4.36.0 (pinned in `lakefile.toml`) | reals, inequalities, `linarith`, `nlinarith`, ... |
| VS Code extension `leanprover.lean4` | | live goals and errors in the editor |
| Python 3.12 venv (`uv`) | | `sympy`, `z3-solver`, `panco` |
| lp_solve (Homebrew) | 5.5.2.14 | LP solver that panco calls |

## Layout

```
docs/                 findings report (PDF + HTML source)
NCProofs/Basic.lean   proven NC warm-up lemmas (e.g. delay_ge_latency)
Examples/Broken.lean  proof that Lean rejects (linarith fails)
Examples/Sorry.lean   proof with `sorry`: compiles with a warning, must count as failure
Examples/Axiom.lean   proof that smuggles in an axiom: compiles silently, must count as failure
scripts/check.sh      the verifier: PASS / FAIL for a file + theorem names
tools/smoke_test.py   panco delay bound vs T + b/R, plus a SymPy and a Z3 check
```

## Everyday commands

```sh
lake build                                   # check the whole library
lake env lean Examples/Broken.lean           # check one file, show errors
scripts/check.sh Examples/Sorry.lean delay_ge_latency_sorry   # verdict: FAIL
scripts/check.sh NCProofs/Basic.lean NCProofs.delay_ge_latency  # verdict: PASS
uv run python tools/smoke_test.py            # Python tools work
lake exe cache get                           # re-download prebuilt Mathlib (after updating it)
```

`check.sh` passes a proof only if Lean reports no errors, no `sorry`, and each
named theorem depends on nothing beyond `propext`, `Classical.choice` and
`Quot.sound`. Checking that the LLM did not change the theorem *statement* is
not done yet; that belongs to the benchmark harness.

## In VS Code

Open this folder (not a parent folder) in VS Code, open `NCProofs/Basic.lean`,
and put the cursor inside a proof. The "Lean Infoview" panel shows the current
goal; "No goals" after the last tactic means the proof is done.
The first open takes a few seconds while Mathlib loads.

## Notes

- `NCProofs/Basic.lean` starts with `module` / `public import` / `public section`.
  That is Lean's new module system; it silences a build warning and has no
  effect on the proofs. Scratch files can use a plain `import Mathlib`.
- panco only looks for `lp_solve` on Linux and Windows. `tools/smoke_test.py`
  sets the path for macOS before importing panco's analyses; do the same in
  your own scripts.
