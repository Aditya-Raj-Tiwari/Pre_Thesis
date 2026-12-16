# Phase 0 gate: proof standard (decisions pending)

*AI involvement: this rubric, its citations and the worked-example ratings were drafted by Claude Opus 5.5 and reviewed independently by Codex (gpt-6.2-astra, xhigh) and Gemini 4 Neon (xhigh). Nothing here has been checked by a human yet. The decisions below are the student's and the NC expert's.*

## Files

| File | Content |
|---|---|
| `phase0/RUBRIC.md` | The proof standard, v0.2 |
| `sources/CITATIONS.md` | Verbatim LBT statements with book and PDF pages. Source PDF SHA-256 `4b822851…`, per-page text in `sources/lbt/text/` |
| `phase0/examples/W01–W10.md` | 10 real model answers, raw and unedited. Sources listed in `examples/INDEX.md` |
| `phase0/coordinator_verdicts.json` | The coordinator's (Claude's) ratings, written before reading either review |
| `phase0/review_codex.md`, `phase0/review_neon.md` | Independent rubric critiques and blind ratings |

## Independent ratings of the 10 worked examples

| Ex. | Case | Coordinator | Codex | Neon | Agreement |
|---|---|---|---|---|---|
| W01 | Full SFA chain with cross-traffic propagation (astra) | VALID | VALID | VALID | 3/3 |
| W02 | FIFO aggregate bound (sol) | VALID | VALID | VALID | 3/3 |
| W03 | Per-hop bound, theorems used silently inside prose | VALID-LOOSE | **INVALID (N3, step 1)** | VALID-LOOSE | split → Q2/Q5 |
| W04 | Derived 1.4 ms, answered 1.46 ms | VALID-LOOSE | VALID-LOOSE | VALID-LOOSE (but prefers INVALID as a rule) | 3/3 as written → Q1 |
| W05 | One-step stub, backlog "in ms" | INVALID, E8, step 1 | INVALID, E8, step 1 | INVALID, E8, step 1 | 3/3 |
| W06 | No steps, right value | NO-DERIVATION | NO-DERIVATION | NO-DERIVATION | 3/3 |
| W07 | Raw latency used instead of residual latency | INVALID, E3, step 2 | INVALID, E3, step 2 | INVALID, E3, step 2 | 3/3 |
| W08 | Find-the-error: right step, code E1 instead of E5 | step ✓, code ✗ | INVALID (N3, final) | VALID | 3 encodings → Q7 |
| W09 | "Cannot conclude" naming strict and FIFO | VALID | VALID | VALID | 3/3 |
| W10 | "Claim false" from an upper bound, tightness not invoked | INVALID (N3) | INVALID (N3) | **VALID (D1)** | split → Q6 |

**7/10 unanimous, including first-error step and code where applicable.** Each of the three splits traces to one rule the rubric leaves open. They were not resolved silently.

## What changed from v0.1 to v0.2 (source-checked corrections; no judgement calls)

- **Hypothesis lists completed (V2):**
  - b, r, T ≥ 0, R > 0, r ≤ R (equality allowed);
  - blind multiplexing: the cross constraint *at that node* and rc < R;
  - FIFO transfer: the aggregate must cover all traffic entering the node;
  - concatenation needs no stability or strictness;
  - an *unestablished* premise fails V2 just as a contradicted one does.
- **Quotation fixed:** the FIFO quotation was truncated in v0.1. It now states that Prop. 6.2.1 is a per-flow residual family, not the aggregate-delay transfer.
- **Output curves:** curves are compared after normalisation at 0, and the output-tightness theorem (Thm 1.4.5, needs r > 0) is added.
- **Error-code precedence:**
  - E12, E6 and E7 added to the precedence order, which was incomplete;
  - E6 means *mishandling* a degenerate case, not meeting one;
  - E9 and E10 are annotations.
- **Tolerance:** a rule for zero and infinite values; an approximation just below a tight bound is recorded as minor, never E9.
- **Corrected example:** a v0.1 E3 example was actually a unit error (E8).
- **Q1's stated consequence corrected** (Neon): it does not change "right value, wrong proof".
- **Q4 sharpened** (both reviewers): "cannot be concluded" must rule out *every* listed route; "claim false" needs tightness, a counterexample or a failure argument. Tightness cannot be used for non-tight methods such as SFA. The overload example is fixed to say *worst-case* unbounded.

## Your decisions at this gate

| # | Question | Options | Reviewer positions |
|---|---|---|---|
| Q1 | Final answer weaker than the derived bound (W04) | (a) VALID-LOOSE + flag · (b) INVALID (N3) unless monotonicity is stated | Codex (a), Neon (b), coordinator (a) |
| Q2 | Correct derivation written only in prose | (a) VALID if every sentence maps to a justification; format scored separately · (b) the schema is required | All three: (a) |
| Q3 | FE-04 code | (a) E5, by precedence · (b) E1 also acceptable | All three: (a), and models and judges must get identical code definitions |
| Q4 | Refusal standard | As revised in v0.2 | Both reviewers agree with the revised version |
| Q5 | May a step silently use a second theorem (W03)? | (i) the rater may supply a theorem whose formula is shown with correct inputs · (ii) every theorem must be named | Codex (ii), Neon and coordinator (i) |
| Q6 | May a refutation rely on implicit tightness (W10)? | (a) no, tightness must be stated · (b) yes for the textbook single-node closed forms | Codex and coordinator (a), Neon (b) |
| Q7 | Find-the-error scoring | Separate fields: step / code (exact, acceptable alternative, wrong) / own derivation | Proposed by coordinator in response to both reviewers |
| Q8 | Off-list theorems | Score soundness and list compliance separately | Proposed after Codex |

## For the NC expert

1. Check the derived closed forms and the TH_FIFO_AGG argument against `sources/CITATIONS.md`, especially the "derived results" section.
2. Rate W01–W10 under the final rubric, blind to the table above.
3. The FIFO aggregate step (TH_FIFO_AGG) is justified by Def. 1.1.1 plus Thm 1.4.2 on the aggregate, which is not a numbered LBT theorem. Confirm it is acceptable as stated.
4. The second textbook, Bouillard–Boyer–Le Corronc, was not accessible to the coordinator. Citations from it need a library copy.

## Not done (by design: the gate)

Phases 1–4 have not started. The prototype's runs and items are reused here only as worked examples; the study will generate new items with fresh seeds.

**Next step:** decide Q1–Q8 (or accept the proposals) with the NC expert, then freeze the rubric as v1.0 and start Phase 1.
