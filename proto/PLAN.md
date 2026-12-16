# Prototype plan: "Right Bound, Wrong Proof?" (selected from the research design, Part E)

Goal: a scaled-down but complete run of the thesis design, end to end: generator → models → L1/L2/L3/L4 checks → statistics → verified report. It shows the direction and the hard parts. It is not the thesis: the expert gold labels, the final design decisions and the write-up remain the student's.

## Constraints
- No paid API calls. Models under test are Claude agents run through the harness: **Haiku 5.5, Sonnet 5.5 and Opus 5.5**, chosen for spread. Each runs in a fresh context with no tools except writing its answer file.
- Verifiers are separate model families: **Codex gpt-6.2-astra** (xhigh) and **Gemini 4 Neon** (xhigh) via Orca workers.
- No NC expert is available. The gold standard is the deterministic L2 verdict, plus coordinator adjudication of every disagreement, documented as a stand-in for the expert.
- Reference engine: our own exact rational min-plus code for the curve class used (token bucket, rate-latency, sums, minima), cross-checked against **panco** (TFA/SFA LPs, lp_solve). DNC and Nancy are not installed (no Maven / .NET); this is documented as a limitation.

## Selected scope (vs. the full design)

| Design element (Part E / Q9) | Prototype | Full thesis |
|---|---|---|
| Tiers | T1 single node, T2 tandem (PBOO), T3 tandem + cross traffic (blind multiplexing, strict service), T4 FIFO aggregate at one node | T1–T6 incl. FIFO networks, feed-forward, CBS/CQF |
| Item types | derive-and-bound (24), false-claim (6), find-the-error (6) = **36 items** | 150 + 30 + 30 |
| Samples | 3 per item per model (main condition) | ≥ 5 |
| Context (RQ3) | none (main) vs correct theorem card vs plausible-but-wrong card, on 18 items, Haiku and Sonnet, 1 sample | 5 levels × 2 formats |
| L1 | value vs reference (exact) + soundness + tightness ratio | + DNC / panco on every item |
| L2 | deterministic: closed theorem list, hypothesis discharge, step curve recomputation, final value | + Nancy, unit checks |
| L3 | the 7 frozen pilot statements; Haiku and Sonnet one-shot vs. repair (≤ 5 compiles) | 30–40 statements under comparator |
| L4 | Codex and Neon as step judges, blind to L2; κ vs gold and between judges | calibrated on ~150 expert-labelled proofs |
| Stats | McNemar (value-correct vs proof-correct, paired), item-clustered bootstrap 95% CIs, Cohen's κ, per-code P/R | + mixed-effects model, Holm correction |

## Closed theorem list (the "cards")
- `TH_DELAY`: token bucket (b,r) vs rate-latency (R,T), r ≤ R, R > 0 ⇒ delay ≤ T + b/R.
- `TH_BACKLOG`: same hypotheses ⇒ backlog ≤ b + rT.
- `TH_OUTPUT`: same hypotheses, causal server ⇒ output arrival curve γ(b + rT, r).
- `TH_CONCAT`: β(R₁,T₁) ⊗ β(R₂,T₂) = β(min R₁R₂, T₁+T₂).
- `TH_BLIND`: **strict** service curve β(R,T), cross traffic γ(b_c, r_c) with r_c < R ⇒ residual service β(R−r_c, (RT + b_c)/(R−r_c)).
- `TH_FIFO_AGG`: FIFO node with service β(R,T), aggregate γ(Σb, Σr), Σr ≤ R ⇒ delay of every flow ≤ T + Σb/R.
- `TH_TB_SUM`: γ(b₁,r₁) + γ(b₂,r₂) = γ(b₁+b₂, r₁+r₂).
- plus `ALGEBRA` and `DEFINITION` steps.

Required hypotheses per theorem (checked by L2): `stability` (rate ≤ service rate), `positive_rate`, `strict` (TH_BLIND), `fifo` (TH_FIFO_AGG), `causal` (TH_OUTPUT).

## Error codes used (subset of the design's E1–E12)
- E1 wrong theorem
- E2 missing or violated hypothesis
- E3 invalid min-plus step
- E4 burst propagation
- E5 residual-service misuse (blind vs FIFO)
- E7 toy-case generalisation
- E9 unsound value
- E10 valid but loose
- E12 theorem not in list

## Hypotheses tested (scaled versions of H1–H3)
- **H1**: value accuracy > L2 proof correctness, with a non-zero right-value/wrong-reasoning rate, at least for the smaller models.
- **H2**: the deterministic L2 agrees with the gold standard by construction on what it can decide; LLM judges reach κ ≥ 0.6 against gold.
- **H3**: a plausible-but-wrong theorem card increases E2 (missing or violated hypothesis) compared with no context.

## Pipeline and files

```
proto/
  gen/generate.py           seeded item generator → items/items.json (+ private reference)
  engine/nc.py              exact min-plus for the curve class; reference values and derivations
  engine/panco_check.py     cross-check of reference values with panco
  prompts/                  system prompt, theorem cards, output schema
  runs/<model>/<cond>/s<k>.json   model answers
  check/l1.py, l2.py        deterministic checkers
  judges/                   Codex / Neon judge verdicts
  l3/                       Lean runs (statements = NCProofs/NC/Statements.lean)
  stats/analyse.py          tables, McNemar, bootstrap, κ
  REPORT.md                 final direction report
```

## Verification by Codex and Neon
1. Review this plan (now).
2. L4 judging.
3. Audit of code + results + report before the report is final.
