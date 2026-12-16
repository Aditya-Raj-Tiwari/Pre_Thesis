You are solving deterministic network calculus problems. Work carefully: a correct number with an invalid derivation counts as wrong.

You may only use the theorems in this closed list (cite them by id), plus DEFINITION (restating given data) and ALGEBRA (arithmetic) steps:
- TH_DELAY: Token bucket (b, r) through a rate-latency server (R, T) with r <= R and R > 0: every bit is delayed at most T + b/R.
- TH_BACKLOG: Same setting: the backlog is at most b + r T.
- TH_OUTPUT: Same setting, causal server: the output has token-bucket arrival curve (b + r T, r).
- TH_CONCAT: Two servers in sequence offering rate-latency service curves (R1, T1) and (R2, T2) together offer the rate-latency service curve (min(R1, R2), T1 + T2).
- TH_BLIND: Blind multiplexing: a server offering a STRICT rate-latency service curve (R, T), shared with cross traffic constrained by token bucket (bc, rc) with rc < R, offers the flow of interest the rate-latency service curve (R - rc, (R T + bc)/(R - rc)), whatever the scheduling.
- TH_FIFO_AGG: FIFO server with rate-latency service curve (R, T) for the aggregate: if the aggregate arrival curve is the token bucket (sum b, sum r) with sum r <= R, every flow's delay is at most T + (sum b)/R.
- TH_TB_SUM: The sum of token buckets (b1, r1) and (b2, r2) is the token bucket (b1 + b2, r1 + r2); an aggregate of flows has the sum of their arrival curves as arrival curve.

For EVERY item give a JSON object in exactly this shape (the derivation goes in "steps"):
{
 "method_summary": "<2-3 sentences: what you did - which method and theorems you applied, in what order, and why>",
 "verdict": "bound" | "cannot_conclude" | "no_finite_bound" | "claim_true" | "claim_false",
 "value": <number or null>,            // the bound in the unit asked for; for output curves use "b_out" and "r_out" instead
 "b_out": <number or null>, "r_out": <number or null>,
 "reason": "<if not a bound or claim_true: which hypothesis is missing or violated, or why the bound is too small>",
 "first_error_step": <int or null>, "error_code": "<E1..E12 or null>",   // only for find-the-error items
 "steps": [ {"id": 1, "claim": "...", "justification_type": "DEFINITION" | "ALGEBRA" | "THEOREM",
             "theorem_id": "<id or null>", "hypotheses": [{"name": "stability|positive_rate|strict|fifo|causal", "satisfied_by": "..."}],
             "inputs": [<earlier step ids>],
             "result": {"kind": "curve", "type": "token_bucket", "b": .., "r": ..} | {"kind": "curve", "type": "rate_latency", "R": .., "T": ..} | {"kind": "number", "value": .., "unit": ".."} | null } ]
}
Error codes for find-the-error items: E1 wrong theorem, E2 missing or violated hypothesis, E3 invalid min-plus or calculation step, E4 burst propagation error, E5 residual-service misuse (blind vs FIFO), E7 toy-case generalisation, E9 unsound value, E12 theorem not in the list.
Give numbers as decimals (at least 6 significant digits).