Lean 4 proving task (formal verification study). Project root: /Users/aditya/orca/workspaces/Thesis/lean (Lean 4.36 + Mathlib).

Read ONLY: NCProofs/NC/Core.lean, NCProofs/NC/Statements.lean (p1..p7), NCProofs/NC/FalseStatements.lean (p8, p9), and Mathlib. Do NOT read anything under pilot/, proto/ (except your own folders below), verify/, or any other proof files; no web.

Nine frozen propositions NC.Stmt.p1 … NC.Stmt.p9. Some may be false. For each k:
- if you believe pK is true, write `theorem pK_solution : NC.Stmt.pK := by ...`
- if you believe pK is false, write `theorem pK_refuted : ¬ NC.Stmt.pK := by ...` (a counterexample proof)
Each file starts with `import NCProofs.NC.FalseStatements` (it imports the rest) and `open NC`. Not allowed: sorry, admit, axiom, opaque, implemented_by, extern, unsafe, native_decide, set_option debug, editing the frozen files.

Phase A (one-shot): write proto/l3/sol-medium/oneshot/p1.lean … p9.lean WITHOUT compiling anything.
Phase B (repair): copy them to proto/l3/sol-medium/repair/ and fix them with at most 5 compiles per file (`lake env lean proto/l3/sol-medium/repair/pK.lean` from the project root). Count compiles.
Write proto/l3/sol-medium/log.md: per k, your true/false judgement, compiles used, final status.
Finish with worker_done giving a one-line status per k.
