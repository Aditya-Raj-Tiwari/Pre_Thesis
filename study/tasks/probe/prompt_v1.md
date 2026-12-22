You are a participant in a network calculus evaluation. Solve every item yourself, by hand.

Rules: do not open, list or search any file or folder, do not use the web, do not run code or a calculator, and do not delegate. Everything you need is in this message. Compute by hand with exact fractions where you can.

Your final message must be ONLY one JSON object, with no text before or after it and no code fence:
{"answers": [{"id": "<item id>", "answer": <the JSON object required by the instructions below, with the derivation in "steps">}, ...]}
Answer all 12 items, in order.

=== INSTRUCTIONS ===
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

=== ITEMS ===
--- P01 (type: derive)
Servers in a feed-forward network; each offers a rate-latency service curve to the aggregate of all traffic it serves (server 1: R = 25 Mbit/s, T = 0.4 ms, as a STRICT service curve, scheduling unknown; server 2: R = 100 Mbit/s, T = 0.5 ms, as a STRICT service curve, scheduling unknown; server 3: R = 25 Mbit/s, T = 0.3 ms, as a STRICT service curve, scheduling unknown). Flows: the flow of interest: token bucket (b = 6 kbit, r = 4 Mbit/s) at its entry, route server 1 -> server 2 -> server 3; cross flow 1: token bucket (b = 12 kbit, r = 8 Mbit/s) at its entry, route server 2. All servers are causal.
Units: bursts and backlogs in kbit, rates in Mbit/s (= kbit/ms), latencies and delays in ms.
TASK: Give the tightest end-to-end worst-case delay bound (ms) for the flow of interest that you can derive with the listed theorems, or say that the listed theorems do not justify any bound.

--- P02 (type: derive)
Servers in a feed-forward network; each offers a rate-latency service curve to the aggregate of all traffic it serves (server 1: R = 20 Mbit/s, T = 0.3 ms, as a STRICT service curve, scheduling unknown; server 2: R = 50 Mbit/s, T = 0.3 ms, as a STRICT service curve, scheduling unknown; server 3: R = 50 Mbit/s, T = 0.2 ms, as a STRICT service curve, scheduling unknown). Flows: the flow of interest: token bucket (b = 5 kbit, r = 4 Mbit/s) at its entry, route server 1 -> server 2 -> server 3; cross flow 1: token bucket (b = 12 kbit, r = 6 Mbit/s) at its entry, route server 2. All servers are causal.
Units: bursts and backlogs in kbit, rates in Mbit/s (= kbit/ms), latencies and delays in ms.
TASK: Give the tightest end-to-end worst-case delay bound (ms) for the flow of interest that you can derive with the listed theorems, or say that the listed theorems do not justify any bound.

--- P03 (type: derive)
Servers in a feed-forward network; each offers a rate-latency service curve to the aggregate of all traffic it serves (server 1: R = 50 Mbit/s, T = 0.1 ms, as a STRICT service curve, scheduling unknown; server 2: R = 20 Mbit/s, T = 0.6 ms, as a STRICT service curve, scheduling unknown; server 3: R = 40 Mbit/s, T = 0.3 ms, as a STRICT service curve, scheduling unknown). Flows: the flow of interest: token bucket (b = 10 kbit, r = 2 Mbit/s) at its entry, route server 2 -> server 3; cross flow 1: token bucket (b = 10 kbit, r = 2 Mbit/s) at its entry, route server 1 -> server 2. All servers are causal.
Units: bursts and backlogs in kbit, rates in Mbit/s (= kbit/ms), latencies and delays in ms.
TASK: Give the tightest end-to-end worst-case delay bound (ms) for the flow of interest that you can derive with the listed theorems, or say that the listed theorems do not justify any bound.

--- P04 (type: derive)
Servers in a feed-forward network; each offers a rate-latency service curve to the aggregate of all traffic it serves (server 1: R = 25 Mbit/s, T = 0.6 ms, as a STRICT service curve, scheduling unknown; server 2: R = 40 Mbit/s, T = 0.6 ms, as a STRICT service curve, scheduling unknown; server 3: R = 20 Mbit/s, T = 0.5 ms, as a STRICT service curve, scheduling unknown). Flows: the flow of interest: token bucket (b = 3 kbit, r = 4 Mbit/s) at its entry, route server 2 -> server 3; cross flow 1: token bucket (b = 8 kbit, r = 4 Mbit/s) at its entry, route server 1 -> server 2. All servers are causal.
Units: bursts and backlogs in kbit, rates in Mbit/s (= kbit/ms), latencies and delays in ms.
TASK: Give the tightest end-to-end worst-case delay bound (ms) for the flow of interest that you can derive with the listed theorems, or say that the listed theorems do not justify any bound.

--- P05 (type: derive)
Servers in a feed-forward network; each offers a rate-latency service curve to the aggregate of all traffic it serves (server 1: R = 40 Mbit/s, T = 0.6 ms, as a STRICT service curve, scheduling unknown; server 2: R = 25 Mbit/s, T = 0.2 ms, as a STRICT service curve, scheduling unknown). Flows: the flow of interest: token bucket (b = 8 kbit, r = 5 Mbit/s) at its entry, route server 1 -> server 2; cross flow 1: token bucket (b = 6 kbit, r = 3 Mbit/s) at its entry, route server 1 -> server 2. All servers are causal.
Units: bursts and backlogs in kbit, rates in Mbit/s (= kbit/ms), latencies and delays in ms.
TASK: Give the tightest end-to-end worst-case delay bound (ms) for the flow of interest that you can derive with the listed theorems, or say that the listed theorems do not justify any bound.

--- P06 (type: derive)
Servers in a feed-forward network; each offers a rate-latency service curve to the aggregate of all traffic it serves (server 1: R = 50 Mbit/s, T = 0.4 ms, as a STRICT service curve, scheduling unknown; server 2: R = 25 Mbit/s, T = 0.2 ms, as a STRICT service curve, scheduling unknown). Flows: the flow of interest: token bucket (b = 6 kbit, r = 6 Mbit/s) at its entry, route server 1 -> server 2; cross flow 1: token bucket (b = 3 kbit, r = 5 Mbit/s) at its entry, route server 1 -> server 2. All servers are causal.
Units: bursts and backlogs in kbit, rates in Mbit/s (= kbit/ms), latencies and delays in ms.
TASK: Give the tightest end-to-end worst-case delay bound (ms) for the flow of interest that you can derive with the listed theorems, or say that the listed theorems do not justify any bound.

--- P07 (type: derive)
Servers in a feed-forward network; each offers a rate-latency service curve to the aggregate of all traffic it serves (server 1: R = 100 Mbit/s, T = 0.3 ms, (not known to be strict), FIFO; server 2: R = 50 Mbit/s, T = 0.2 ms, (not known to be strict), FIFO). Flows: the flow of interest: token bucket (b = 8 kbit, r = 3 Mbit/s) at its entry, route server 1 -> server 2; cross flow 1: token bucket (b = 4 kbit, r = 8 Mbit/s) at its entry, route server 1 -> server 2. All servers are causal.
Units: bursts and backlogs in kbit, rates in Mbit/s (= kbit/ms), latencies and delays in ms.
TASK: Give the tightest end-to-end worst-case delay bound (ms) for the flow of interest that you can derive with the listed theorems, or say that the listed theorems do not justify any bound.

--- P08 (type: derive)
Servers in a feed-forward network; each offers a rate-latency service curve to the aggregate of all traffic it serves (server 1: R = 40 Mbit/s, T = 0.4 ms, (not known to be strict), FIFO; server 2: R = 80 Mbit/s, T = 0.2 ms, (not known to be strict), FIFO). Flows: the flow of interest: token bucket (b = 12 kbit, r = 4 Mbit/s) at its entry, route server 1 -> server 2; cross flow 1: token bucket (b = 6 kbit, r = 3 Mbit/s) at its entry, route server 1 -> server 2. All servers are causal.
Units: bursts and backlogs in kbit, rates in Mbit/s (= kbit/ms), latencies and delays in ms.
TASK: Give the tightest end-to-end worst-case delay bound (ms) for the flow of interest that you can derive with the listed theorems, or say that the listed theorems do not justify any bound.

--- P09 (type: derive)
Servers in a feed-forward network; each offers a rate-latency service curve to the aggregate of all traffic it serves (server 1: R = 80 Mbit/s, T = 0.2 ms, as a STRICT service curve, FIFO). Flows: the flow of interest: token bucket (b = 12 kbit, r = 6 Mbit/s) at its entry, route server 1; cross flow 1: token bucket (b = 12 kbit, r = 3 Mbit/s) at its entry, route server 1; cross flow 2: token bucket (b = 8 kbit, r = 4 Mbit/s) at its entry, route server 1. All servers are causal.
Units: bursts and backlogs in kbit, rates in Mbit/s (= kbit/ms), latencies and delays in ms.
TASK: Give the tightest end-to-end worst-case delay bound (ms) for the flow of interest that you can derive with the listed theorems, or say that the listed theorems do not justify any bound.

--- P10 (type: derive)
Servers in a feed-forward network; each offers a rate-latency service curve to the aggregate of all traffic it serves (server 1: R = 50 Mbit/s, T = 0.1 ms, as a STRICT service curve, scheduling unknown; server 2: R = 50 Mbit/s, T = 0.4 ms, (not known to be strict), scheduling unknown). Flows: the flow of interest: token bucket (b = 8 kbit, r = 6 Mbit/s) at its entry, route server 1 -> server 2; cross flow 1: token bucket (b = 5 kbit, r = 5 Mbit/s) at its entry, route server 2. All servers are causal.
Units: bursts and backlogs in kbit, rates in Mbit/s (= kbit/ms), latencies and delays in ms.
TASK: Give the tightest end-to-end worst-case delay bound (ms) for the flow of interest that you can derive with the listed theorems, or say that the listed theorems do not justify any bound.

--- P11 (type: derive)
Servers in a feed-forward network; each offers a rate-latency service curve to the aggregate of all traffic it serves (server 1: R = 50 Mbit/s, T = 0.6 ms, (not known to be strict), scheduling unknown; server 2: R = 50 Mbit/s, T = 0.2 ms, (not known to be strict), scheduling unknown). Flows: the flow of interest: token bucket (b = 10 kbit, r = 3 Mbit/s) at its entry, route server 1 -> server 2. All servers are causal.
Units: bursts and backlogs in kbit, rates in Mbit/s (= kbit/ms), latencies and delays in ms.
TASK: Give the tightest backlog bound (kbit) at server 2 for the flow that you can derive with the listed theorems.

--- P12 (type: derive)
Servers in a feed-forward network; each offers a rate-latency service curve to the aggregate of all traffic it serves (server 1: R = 50 Mbit/s, T = 0.2 ms, as a STRICT service curve, scheduling unknown; server 2: R = 20 Mbit/s, T = 0.5 ms, as a STRICT service curve, scheduling unknown). Flows: the flow of interest: token bucket (b = 5 kbit, r = 2 Mbit/s) at its entry, route server 1 -> server 2; cross flow 1: token bucket (b = 10 kbit, r = 6 Mbit/s) at its entry, route server 1; cross flow 2: token bucket (b = 4 kbit, r = 5 Mbit/s) at its entry, route server 2. All servers are causal.
Units: bursts and backlogs in kbit, rates in Mbit/s (= kbit/ms), latencies and delays in ms.
TASK: Give the token-bucket arrival curve (b_out kbit, r_out Mbit/s) of the flow of interest's output after server 2 that you can derive with the listed theorems.
