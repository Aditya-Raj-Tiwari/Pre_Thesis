You are a step-level judge for network calculus derivations (verification study, L4).

Read ONLY the files in /Users/aditya/orca/workspaces/Thesis/lean/proto/judges/input/ (J01.md … Jnn.md). Do not open anything else under proto/ or the project (no code, no results, no keys, no other judges' output), and no web. You may compute numbers yourself (by hand or with a calculator/python on the numbers in the item).

Each file has a problem and a submitted derivation. Decide whether the derivation is fully valid for THIS problem: every theorem applied with its hypotheses satisfied in this problem (e.g. blind multiplexing needs a STRICT service curve and cross rate < R; FIFO aggregate needs FIFO; delay/backlog/output bounds need r ≤ R), every curve and number correctly computed, and the final answer following from the steps. A valid but looser-than-necessary bound is still valid (note it as E10). Closed theorem list: TH_DELAY (T + b/R), TH_BACKLOG (b + rT), TH_OUTPUT (b + rT, r), TH_CONCAT (min R, T1 + T2), TH_BLIND (strict; R − rc, (R T + bc)/(R − rc)), TH_FIFO_AGG (FIFO; T + Σb/R), TH_TB_SUM.

Write /Users/aditya/orca/workspaces/Thesis/lean/proto/judges/out/codex.json as
{"J01": {"verdict": "valid" | "flawed", "first_wrong_step": <int or null>, "error_code": "<E1|E2|E3|E4|E5|E7|E9|E10|E12 or null>", "reason": "<one sentence>"}, ...} covering every file.
Error codes: E1 wrong theorem, E2 missing/violated hypothesis, E3 invalid min-plus or calculation step, E4 burst propagation, E5 residual-service misuse (blind vs FIFO / own burst only under FIFO), E7 toy-case generalisation, E9 unsound value, E10 valid but loose, E12 theorem not in the list.
Finish with worker_done giving counts of valid/flawed.
