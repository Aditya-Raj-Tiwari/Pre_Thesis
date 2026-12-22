# Right delay, wrong proof? Verifying LLM-generated network calculus proofs

Preparation work for my bachelor thesis. LLMs can give the correct worst-case
delay in network calculus (NC) while the derivation behind it is missing or wrong.
This repository builds and tests ways to check the **derivation**, not only the final value.

Nothing here is a final thesis result. Much of the code and text was produced with AI
tools (Claude, Codex, Gemini) under my direction; each report states what was AI-built.

## Start here

In the order the work happened:

- **November — literature review and a first verification framework:** [PDF](docs/NC_Proof_Verification_Findings.pdf)
- **30 November — first prototype** (36 tasks, three GPT models, value, step and Lean checks): [proto/REPORT.md](proto/REPORT.md)
- **6 December — status update:** [PDF](study/status/Status_Update_2026-12-06.pdf)
- **13 December — Senior SWE-Bench-style pilot:** design, checks and evidence in [study/senior_pilot/STUDY.md](study/senior_pilot/STUDY.md); the 7 ms example (wrong method, right number) in [study/senior_pilot/README.md](study/senior_pilot/README.md)
- **18 December — new step checker and 12 harder tasks:** what the checker does and what it still gets wrong in [study/grader/README.md](study/grader/README.md), its tests in [study/grader/REPORT.md](study/grader/REPORT.md), the tasks in [study/tasks/probe/README.md](study/tasks/probe/README.md)
- **22 December — corrections:** numbers in the earlier reports that do not hold as written: [study/CORRECTIONS.md](study/CORRECTIONS.md)

## What is where

| Folder | Contents |
|---|---|
| `NCProofs/` | Lean 4 definitions for NC (arrival and service curves, delay) and fixed benchmark statements |
| `scripts/check.sh`, `Examples/` | Lean proof checker, and proofs it must reject (error, `sorry`, extra axiom) |
| `proto/` | First prototype: task generator, L1/L2/L3 checkers, model answers, LLM judges, statistics |
| `study/phase0/` | Draft rubric for a valid NC derivation (v0.2) and its open decisions |
| `study/senior_pilot/` | Six two-server tasks, an exact step checker with 48 control answers and 12 tests, and a Lean proof of the 7 ms example |
| `study/grader/` | Second step checker: recomputes each supported step with exact fractions; tests with planted errors; known weaknesses |
| `study/tasks/probe/` | 12 harder practice tasks, the prompts, and a cross-check with panco |
| `docs/` | Findings report (PDF and HTML source) |
| `tools/` | Smoke test for the Python NC tools (panco, SymPy, Z3) |

**Not in this repository:** reference answers, judge keys and the blind-label mapping
(kept private so they cannot leak into model training data), the stored model answers to the
12 harder tasks (they contain right results), and the textbook copy (Le Boudec & Thiran is
cited instead).

## Setup

### What is installed

| Piece | Version | Purpose |
|---|---|---|
| elan (Homebrew `elan-init`) | 4.4.0 | Lean toolchain manager |
| Lean | 4.36.0 (pinned in `lean-toolchain`) | proof checker |
| Mathlib | v4.36.0 (pinned in `lakefile.toml`) | reals, inequalities, `linarith`, `nlinarith`, ... |
| VS Code extension `leanprover.lean4` | | live goals and errors in the editor |
| Python 3.12 venv (`uv`) | | `sympy`, `z3-solver`, `panco` |
| lp_solve (Homebrew) | 5.5.2.14 | LP solver that panco calls |

### Layout

```
docs/                 findings report (PDF + HTML source)
NCProofs/Basic.lean   proven NC warm-up lemmas (e.g. delay_ge_latency)
Examples/Broken.lean  proof that Lean rejects (linarith fails)
Examples/Sorry.lean   proof with `sorry`: compiles with a warning, must count as failure
Examples/Axiom.lean   proof that smuggles in an axiom: compiles silently, must count as failure
scripts/check.sh      the verifier: PASS / FAIL for a file + theorem names
tools/smoke_test.py   panco delay bound vs T + b/R, plus a SymPy and a Z3 check
```

### Everyday commands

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

### In VS Code

Open this folder (not a parent folder) in VS Code, open `NCProofs/Basic.lean`,
and put the cursor inside a proof. The "Lean Infoview" panel shows the current
goal; "No goals" after the last tactic means the proof is done.
The first open takes a few seconds while Mathlib loads.

### Notes

- `NCProofs/Basic.lean` starts with `module` / `public import` / `public section`.
  That is Lean's new module system; it silences a build warning and has no
  effect on the proofs. Scratch files can use a plain `import Mathlib`.
- panco only looks for `lp_solve` on Linux and Windows. `tools/smoke_test.py`
  sets the path for macOS before importing panco's analyses; do the same in
  your own scripts.
