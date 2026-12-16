You are an independent auditor (verifier). Audit the report /Users/aditya/orca/workspaces/Thesis/lean/proto/REPORT.md against the raw evidence. Do not edit REPORT.md or any file except your audit output.

Evidence you may read and re-run (read-only; do not modify): proto/runs/ (raw model answers), proto/results/main/ (l1l2.jsonl, stats.md, judges.md, adjudication.md, overrides.json), proto/judges/ (input, out, disagreements.md), proto/l3/ (prover files, logs; you may run `python3 proto/l3/check_l3.py proto/l3/<model>/<phase>` from /Users/aditya/orca/workspaces/Thesis/lean), proto/check/score.py, proto/stats/analyse.py, proto/gen/, proto/gold/, proto/engine/, the Lean files under NCProofs/NC/. The private references are not available to you; where a number depends on them, check consistency between l1l2.jsonl and the tables instead. Do not read other auditors' output.

Check:
1. Every number in the report's tables and summary: recompute from l1l2.jsonl / judges.md / l3 outputs and list any mismatch (report value, your value, file).
2. Every qualitative claim (e.g. "all 9 right-value-invalid cases have empty steps", "no model accepted a false claim", "no prover faked a proof"): verify against the raw files.
3. Overclaiming or missing caveats a supervisor would object to.
4. Bugs in score.py / analyse.py that would change a reported number.

Write /Users/aditya/orca/workspaces/Thesis/lean/proto/audit_codex.md: a table (claim | report says | evidence says | verdict OK/MISMATCH/OVERCLAIM) followed by the top issues ranked. Finish with worker_done giving the number of mismatches.
