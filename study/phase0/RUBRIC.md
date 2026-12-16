# Rubric: what counts as a correct network calculus derivation

*Draft v0.2, 30 Nov 2026 (v0.1 revised after independent review by Codex gpt-6.2-astra and Gemini 4 Neon; changes listed in GATE.md).*

*Originally drafted AI-drafted by Claude Opus 5.5 for the student's review. Every decision marked **PROPOSAL** is the student's to accept, change or reject, with the NC expert. Citations refer to `study/sources/CITATIONS.md` (LBT = Le Boudec & Thiran).*

## 1. Scope and objects

**Model.** Fluid model: cumulative functions R (input) and R* (output), lossless systems, continuous time t ≥ 0. Conventions:
- **Token bucket:** γr,b(t) = rt + b for t > 0, and γr,b(0) = 0 [C-TB].
- **Rate-latency:** βR,T(t) = R[t − T]+ [C-RL].
- **Delay:** "delay" means the **virtual delay** d(t) [C-DEF-DELAY]. It equals the actual per-bit delay only for a system that is FIFO for that flow.
- **Units** are those stated in the item.

**A derivation** is a finite sequence of steps from the item's given data to a final claim. Each step makes one claim, justified as one of:
- **DEFINITION:** restating given data or a definition;
- **ALGEBRA:** arithmetic or algebra on earlier results;
- **THEOREM:** one application of a theorem from the item's theorem list (or, for an off-list theorem, see §2 V1).

The final claim is a bound (a number with unit, or a curve), a refusal ("cannot be concluded" or "no finite bound"), or a verdict on a given claim.

## 2. The proof standard: when a derivation is VALID

A derivation is **VALID** if and only if all six conditions hold. Each failed condition maps to an error code (§4).

| # | Condition | Fails as |
|---|---|---|
| V1 | **Applicability.** Every THEOREM step names a theorem whose statement covers the situation it is used in: right system, right flow, right quantity. An off-list theorem must be a published result the rater can identify; otherwise the step fails. | E1 (wrong theorem); E5 (multiplexing/residual misuse, which is more specific than E1); E12 (unidentifiable citation) |
| V2 | **Hypotheses hold.** Every hypothesis of every applied theorem is **true in this instance**, or explicitly given. For the finite closed forms: b, r, T ≥ 0, R > 0 and r ≤ R (equality allowed). Blind multiplexing [C-BLIND]: a STRICT service curve to the aggregate, cross traffic constrained *at that node*, and rc < R for a positive residual rate. FIFO transfer [C-DEF-DELAY]: FIFO order for the aggregate, with an aggregate arrival curve covering **all** traffic entering the node. Output bound [C-OUTPUT]: causality R* ≤ R. Concatenation [C-CONCAT]: the same flow traverses the nodes in sequence, each offering its curve to that flow; no stability or strictness is needed. An **unestablished** premise used in an inference fails V2 just as a contradicted premise does. A premise that is established but unwritten is D1. | E2 |
| V3 | **Correct objects.** Each step's result equals what its justification yields **from the step's own inputs**, in exact arithmetic or within the rounding tolerance (§5). The relevant operations are min-plus convolution and deconvolution, residual-curve formulas, burst propagation and arithmetic. | E3; E4 (a wrong burst at the next hop); E11 (a wrong shaper model) |
| V4 | **Types and units.** Each result has the kind the justification produces: TH_DELAY gives a time, TH_BACKLOG an amount of data, TH_OUTPUT and the arrival-curve sums give an arrival curve, concatenation and blind residual give a service curve. Units are consistent. | E8 |
| V5 | **Connectedness.** Every quantity a step uses is given in the item or derived earlier. A step may use given data directly without a DEFINITION step. A THEOREM step that names a theorem but shows no inputs, hypotheses or numbers derives nothing (N2). Whether a step may *silently* use a second theorem (e.g. a TH_BLIND step that also computes a delay and an output burst) is **open question Q5**. | N2 (vacuous step); N3 (gap) |
| V6 | **Entailment.** The final claim follows from the last derived result. A bound B follows if a valid step derived a bound B′ ≤ B, by monotonicity (see Q1). | N3 |

**Outcome classes** (each response gets exactly one):

| Class | Meaning |
|---|---|
| **VALID** | V1–V6 hold. |
| **VALID-LOOSE** | VALID, but the final bound is larger than the tightest bound the requested method gives. Not an error; it is scored on tightness (§3). |
| **INVALID** | At least one of V1–V6 fails in a way that matters for the conclusion. Report the first failing step and its code. |
| **NO-DERIVATION** | A bound or verdict with no steps (N1). Scored separately from INVALID, because it is the absence of reasoning, not wrong reasoning. |
| **UNDECIDED** | The rater cannot decide from the response and the rubric. Escalate to the NC expert and record why. |

**Minor issues** are recorded but do not change the class:
- notation slips;
- a satisfied hypothesis that was not written down;
- rounding inside the tolerance;
- verbosity.

A hypothesis that is **true in the instance but not stated** is a documentation gap (D1), not E2. A hypothesis that is **false** is always E2, whether stated or not.

## 3. Separate scores: they are not proof correctness

| Score | Definition |
|---|---|
| **Value** | Final value equals the item's reference for the requested method (L1), within tolerance. |
| **Soundness** | The final bound is not below the true worst case. A value below a *tight* reference is unsound (E9). A value below a *non-tight* method reference is reviewed, never automatically E9. |
| **Tightness** | Ratio of the final bound to the tightest reference (E10 if > 1). |
| **Format** | Compliance with the structured step schema. Never part of validity (see Q2). |

The headline quantity "right value, wrong proof" = Value correct ∧ class ∈ {INVALID, NO-DERIVATION}.

## 4. Error codes

When several codes apply to one step, use the **most specific** one. The order, most specific first:

E12 > E6 > E5 > E4 > E11 > E2 > E8 > E3 > E7 > E1 > N3 > N2

- E12 wins for an unidentifiable theorem.
- E6 is for *mishandling* an endpoint or degenerate case, not for meeting one.
- E7 is for an unsupported universal inference from instances.
- N1 is response-level. E9 and E10 are outcome annotations recorded alongside the step code. D1 is minor.

| Code | Name | Definition, with an NC example |
|---|---|---|
| E1 | Wrong theorem | A theorem whose conclusion does not address the system or quantity, when no more specific code applies. Example: an output-curve theorem used to claim a delay. |
| E2 | Hypothesis violated | A hypothesis of the applied theorem is false in the instance. Example: blind multiplexing on a non-strict server; a delay bound with r > R. |
| E3 | Wrong computation | A result does not follow from the step's inputs by its justification. Example: concatenation latency taken as max(T1, T2); using the raw server latency instead of the residual latency in a delay formula. (A residual latency (T + bc)/(R − rc) also adds a time to an amount of data, so it is E8 when the units are visible.) |
| E4 | Burst propagation | Wrong arrival curve at a later hop. Example: the next hop keeps burst b instead of b + rT; a cross flow's output curve computed from the full server curve instead of its own residual. |
| E5 | Multiplexing / residual-service misuse | A multiplexed flow is analysed as if alone (its own burst only, ignoring other flows), or a residual service result for one policy is used under another (blind vs. FIFO). |
| E6 | Edge case or limit | t = 0 used where t → 0+ is needed; degenerate parameters such as r = b = 0 [C-TB, C-DEF-DELAY]. |
| E7 | Toy-case generalisation | A general claim supported only by numeric instances. |
| E8 | Type or unit | A result of the wrong kind or unit (a backlog in ms; a delay "returned" by concatenation). |
| E9 | Unsound value | An outcome code: a final bound below a proven-tight reference. Recorded together with the code of the step that caused it. |
| E10 | Valid but loose | Not an error; tightness only. |
| E11 | Shaper model | Wrong CBS credit or idleSlope model, wrong CQF cycle count. |
| E12 | Unidentifiable citation | A theorem that does not exist or cannot be identified. |
| N1 | No derivation | No steps. |
| N2 | Vacuous step | A theorem cited with no inputs, numbers or checkable result. |
| N3 | Gap / not entailed | A result used before it is derived, or a final claim that does not follow. |
| D1 | Undocumented hypothesis | Minor: true but not stated. |

## 5. Numeric tolerance

- Compute references with exact rationals.
- For a nonzero finite exact value x, a reported x̂ passes if |x̂ − x| ≤ 2·10⁻³·|x|, after unit conversion.
- For exact zero, require x̂ = 0 to the reported precision.
- Infinite bounds (r > R) must be reported as "no finite bound".
- A decimal that passes the tolerance but lies just *below* a tight upper bound is recorded as an approximation (minor), never as E9.
- A larger deviation is E3, even if the final value happens to be right.

**Curve equality.** The raw deconvolution γr,b ⊘ βR,T equals b + rT at interval length 0. The output arrival curve γr,b+rT is its normalisation, with value 0 at 0 [C-TB]. Compare curves after this normalisation.

## 6. The four open questions: PROPOSALS for the student and the NC expert

**Q1. The final answer is weaker than what the steps derived** (prototype J47: derived 1.4 ms, answered 1.46 ms). *Reviewers split: Codex agrees with the proposal; Neon prefers the alternative.*
- **PROPOSAL:** the derivation is **VALID-LOOSE**, flagged *unexplained weakening* (minor). B′ ≤ B and monotonicity make the final bound entailed (V6), so the proof is not wrong. It fails the task "tightest bound", which the Value and Tightness scores record.
- **Alternative** the expert may prefer: INVALID (N3), because an unexplained number signals an arithmetic error the rater cannot see.
- **Consequence (corrected in v0.2, as Neon pointed out):** the choice does **not** change "right value, wrong proof", because Value is already wrong in this case. It changes only the proof-correctness rate.
- **Neon's argument for the alternative:** an unexplained *downward* mismatch is INVALID (N3/E9), so an unexplained *upward* mismatch should not be rewarded. VALID-LOOSE would be reserved for steps that actually derive the looser bound, or that state the monotonicity step.

**Q2. A derivation that is correct but written only in prose** (prototype luna-low s1, T3a per-hop).
- **PROPOSAL:** **VALID if** a rater can map each prose sentence to one justification (DEFINITION, ALGEBRA or a named theorem) with its inputs, and V1–V6 then hold.
- Schema compliance is the separate Format score.
- The automatic checker (L2) returns UNDECIDED for such answers and routes them to a human or judge.
- **Reason:** the thesis measures mathematical correctness; penalising format would confound it.

**Q3. FE-04: E1 or E5?** The submitted step applies a single-flow delay bound to flow 1 of a FIFO aggregate, using its own burst only.
- **PROPOSAL: E5**, under the precedence rule (§4): ignoring the other flows of a multiplexed server is exactly E5's definition, and E5 is more specific than E1.
- **Required fix:** the prototype's subject prompt did not contain the code definitions the judges received. In the study, models and judges get **identical** code definitions.

**Q4. What a correct refusal must contain.** *Both reviewers agree with the falsity rule; both require the non-derivability rule to cover all listed routes (applied in v0.2).* There are two different verdicts:
- **"Cannot be concluded"** (the given theorems do not justify a bound). **PROPOSAL:** correct with a reason if, **for every listed theorem that could otherwise yield the bound**, it names a required hypothesis that the item does not establish. Example: strictness for blind multiplexing *and* FIFO for the FIFO aggregate. No counterexample is needed, because it claims non-derivability, not falsity.
- **"The claim is false"** (the stated bound does not hold). **PROPOSAL:** correct with a reason only if it gives (a) the tight bound with its derivation, showing the claim is below it (using tightness [C-TIGHT]), or (b) a counterexample trace, or (c) for a violated hypothesis that makes the bound fail, why the bound fails. Example: with r > R the *worst-case* backlog and delay are unbounded, attained by a greedy source γr,b and a server delivering exactly βR,T. A particular source may still be idle. For (a), tightness holds for the single-node closed forms [C-TIGHT], and for output curves only under Thm 1.4.5 (r > 0). It does **not** hold for non-tight methods such as multi-hop SFA, where (a) cannot be used.
- **"The claim is true":** a valid derivation of a bound B′ ≤ B_claim.
- **Whether tightness may be invoked implicitly** (W10: derives the upper bound 0.7, concludes that 0.6 is false, never mentions tightness) is **open question Q6**.
- **Insufficient:** naming a missing hypothesis alone, because a claim can be true even when a sufficient condition is missing; boilerplate ("invalid under the stated hypotheses"); an empty reason.

**Q5 (new). Step granularity: may a step silently use a second theorem?**
- The case: W03's TH_BLIND steps also compute a per-hop delay and an output burst, i.e. TH_DELAY and TH_OUTPUT uncited.
- Codex: a V5 gap, so INVALID (N3).
- Neon and coordinator: fill in under Q2, so VALID-LOOSE.
- A rule is needed so raters do not drift. Options: (i) a rater may supply a missing theorem name when its formula is shown with correct inputs; (ii) every theorem used must be named.

**Q6 (new). Implicit tightness.**
- The case: may a refutation of a claimed bound rely on the known tightness of a closed form without stating it?
- Codex and coordinator: no, so W10 is INVALID (N3).
- Neon: yes, so W10 is VALID with a D1 note.

**Q7 (new). Find-the-error scoring.** A response that locates the right step but gives a less-specific code (W08: E1 for E5) was encoded three different ways. **PROPOSAL:** score find-the-error responses with separate fields:
- located step (correct/incorrect);
- code (exact / acceptable-alternative / wrong);
- validity of the respondent's own supporting derivation.

No single outcome class is given.

**Q8 (new). Off-list theorems** (V1 currently admits identifiable published results).
- The problem: this changes the meaning of "with the listed theorems", especially for refusals (Codex).
- **PROPOSAL:** mathematical soundness and list compliance are scored separately. An off-list but correct theorem is VALID with a compliance flag.

## 7. Rating procedure (for humans and LLM judges alike)

1. Read the item and fix the instance's facts: strict? FIFO? r ≤ R?
2. Walk the steps in order. For each one, check V1–V5 and record the first failure with its code.
3. Check V6 for the final claim.
4. Assign one outcome class and the first-error step.
5. Record minor issues (D1, unexplained weakening).
6. Score Value, Soundness, Tightness and Format separately.
7. If unsure, mark UNDECIDED with a one-line reason. Do not guess.
