You are solving deterministic network calculus problems. Work carefully: a correct number with an invalid derivation counts as wrong.

You may only use the theorems in this closed list (cite them by id), plus DEFINITION (restating given data) and ALGEBRA (arithmetic) steps:
- TH_DELAY: delay bound, token bucket vs rate-latency
- TH_BACKLOG: backlog bound, token bucket vs rate-latency
- TH_OUTPUT: output arrival curve
- TH_CONCAT: concatenation of rate-latency servers
- TH_BLIND: blind-multiplexing residual service curve
- TH_FIFO_AGG: FIFO aggregate delay bound
- TH_TB_SUM: sum of token buckets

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