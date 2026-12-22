# Evaluation design and evidence

**Development review · 13 December 2026**  
The [README](README.md) explains the math. This note records what ran, what the results support, and what still needs expert review.

## Research question

Among answers with a correct final result, how often does the stated reasoning fail? How often does a checker accept faulty reasoning or reject an alternative valid proof?

Treat these as two experiments. The first measures solvers on naturally generated answers. The second measures graders on labelled controls and independently rated natural answers. The grader must be credible before its scores can answer the first question.

## What was verified in the original work

GitHub's [recorded revision](https://github.com/Aditya-Raj-Tiwari/Pre_Thesis/tree/1dc5b8c01a7844c1ed75bfcf55ffa14758e194ce) contained 17 files. The full local Aditya/lean checkout also contained the experimental NC definitions, pilot, prototype, study and local reference material. Those additions were outside the published revision at review time. Answer keys, the blind-label mapping and the textbook copy are kept out of the public repository.

- The Lean 4.36 library built. The three warm-up proofs passed. The broken proof, placeholder proof and extra-axiom example each failed the checker as intended.
- panco returned 3.5 ms for the single node and 4.5 ms for the tandem SFA pilot. TFA returned 5.6 ms on the tandem. These are different methods. SymPy and Z3 smoke tests passed. Four selected Z3 inequalities held, and the negative control without stability gave a counterexample.
- In a temporary copy, main seed 2026 reproduced the 36 items, references and 40 gold cases. Scoring the stored 324 main and 88 extra answers exactly reproduced the saved 412 rows and statistics, and recomputed the judge tables from the frozen judge outputs (the LLM judges were not called again). This replays saved answers, with 13 documented reason overrides in the statistics. It does not regenerate the original model outputs.
- Three frozen Lean hashes matched. All 36 recorded L3 verdicts matched a fresh check, reusing results on byte-identical submissions (21 distinct task/file pairs). Luna had 0/9 in both rounds. Sol went from 6/9 to 9/9 with one shared helper correction. File names disclosed which two statements were false. This checks proof construction with that information available.
- The [draft rubric](../phase0/RUBRIC.md) is still v0.2. The [Phase 0 decisions](../phase0/GATE.md) and 25 blind ratings remain open. No human labels were filled or inferred.

### Repeated trials

[audit_legacy.py](audit_legacy.py) reads the old numeric subset and applies the July Senior SWE-Bench distinction between one-trial performance, success at least once, and success every time. Each configuration has 20 items and three stored samples per item. These descriptive counts include one output-curve task. The samples were generated in batches, so independence is uncertain.

| Configuration and metric | Passes among 60 answers | At least one pass among 20 items | All three pass among 20 items |
|---|---:|---:|---:|
| Luna low, value | 38 | 17 | 9 |
| Luna low, old L2 acceptance | 17 | 12 | 0 |
| Sol medium, value and old L2 each | 60 | 20 | 20 |
| Astra high, value and old L2 each | 60 | 20 | 20 |

Of Luna's 38 correct results, 21 lacked a valid derivation under the old scoring rules. (Added on 22 December 2026: this is not an error rate. By attempt it is 0 of 12, 9 of 14 and 12 of 12; see [CORRECTIONS](../CORRECTIONS.md).) Nine had no steps and twelve had a single boilerplate step. The five undecided Luna derivations in the full 60 had incorrect or nonmatching values. A model's name and reasoning effort varied together. Do not attribute the difference solely to the model.

### A controlled failure in the old grader

The [old grader](../../proto/check/score.py) accepts a curve if it appears somewhere in a set of allowed objects. It does not reconstruct each claimed result from its inputs. To test that distinction, [audit_legacy.py](audit_legacy.py) rebuilds the reference solutions in memory and keeps the final number and last step unchanged.

| Family | Deliberate change | Accepted by old L2 |
|---|---|---:|
| T2 | Use the first server as the exact concatenation | 4/4 |
| T3a | Exchange the residual service results of the two servers | 4/4 |
| T3b | Reuse the initial cross burst at the next node instead of the computed output | 4/4 |
| T4 | Report flow 1's bucket as the sum of all three flows | 4/4 |

All 16 unmodified controls passed too. The 16 modified cases are deliberately constructed tests of this specific weakness. They give no estimate of the prevalence of such errors in model output. In the new fragment the analogous incorrect concatenation on T2-05 and T2-06 fails at step 1. The other fourteen involve three servers or multiplexing outside its scope.

### Other issues to resolve before the study

1. **Numerical agreement.** The old comparison uses 0.002 times the greater of 1 and the reference magnitude. It accepts 0.1019 for 0.1 and 0.0019 for zero. The [draft tolerance](../phase0/RUBRIC.md#5-numeric-tolerance) differs. The pilot uses exact fractions to remove this confound.
2. **Labels.** The old scorer accepts either refusal for some tasks. FC-02 is keyed as insufficient information, and seven of nine main responses explicitly say so. Report the two verdicts separately from a refutation. Calling every trial a false claim rejected obscures this distinction.
3. **Review counts.** The last line of the [prototype statistics](../../proto/results/main/stats.md) calls all five queued answers below-reference SFA cases. The queue contains four loose per-hop responses and one nonmatching output curve. Seven rows across conditions actually have the below-method-reference category, all flagged invalid. Count by reason.
4. **Generation.** Seed 7 reproduces development prompts but the regenerated reference metadata differs. Six error-finding prompts repeat across development and main. Five of seeds 0 through 499 stopped at an unstable FIFO case, including seed 31. Validate the aggregate rate before computing a finite bound and split by problem family.
5. **Communication.** The [December update](../status/status.html) reports 86 of 100 exact CBS cases and 10 differing cases, leaving four unexplained. No local reproduction of this count was found in the reviewed benchmark. Reconcile it before citing it. (Resolved on 22 December 2026: the count is withdrawn, see [CORRECTIONS](../CORRECTIONS.md).) The original probe checks selected algebraic steps. The prototype does not run Z3 or Nancy on every model step. Lean permits new axioms, and the external verifier imposes the policy. The [L3 script](../../proto/l3/check_l3.py) records frozen-file mismatches without making them a condition for accepting a submission.
6. **Model boundaries.** The original TH_DELAY wording promises a per-bit delay without requiring FIFO. Use virtual delay unless the ordering assumptions warrant more. The zero-flow bound T is safe but generally not tight when b = r = 0. The source citations should distinguish output tightness in Theorem 1.4.5 from backlog and delay tightness in 1.4.4.

## New development experiment

[Six items](tasks.json) cover single-flow, two-server paths. A–C ask for derivations. D–F ask for repairs. A and D intentionally share a scenario. The six tasks are public practice material. The score for the general claim concerns fixed rates, positive b, and independently varying nonnegative T₁ and T₂. An instance-only answer in the earlier study was never asked to establish this generalization.

**Exact rule checks.** The [checker](check.py) represents supported formulas as typed linear forms with rational coefficients. A concatenation must give the correct rate and latency. It exports C and L to the next step. A sufficient horizontal shift d is certified by r ≤ C and C(d − L) ≥ b. Per-hop analysis must propagate B = b + rT₁. Unrecognized syntax, unsupported routes and prose remain undecided. The answer's value is checked independently. A diagnosis is required only for repairs. A full solve requires the requested best value, a certificate whose general formula is also the best one, and, if applicable, the correct location. A valid loose proof remains valid. Since the 13 December reviews, every rule is also checked at three other rate settings with the same slower server, so a rate rule that matches only by coincidence (R1 − R2 = 5 on task A) fails. (Note of 22 December 2026: this is a test at four fixed settings, not a proof for all rates. The odd rule max(R1, 3·R2) − 2·R2 gives the right rate at all four settings and still passes. At R1 = 20, R2 = 5 it gives 10 instead of 5. This hole is open. For bursts and latencies the comparison is exact.) Comments inside formulas, rounded JSON numbers and unexpected fields go to review. An unexplained mismatch between a derivation and its printed value violates this pilot's explicit reporting contract. It leaves the Phase 0 policy question open.

**Regression checks.** [run.py](run.py) builds 48 labelled checks. Six tasks each receive seven controls, and the three repair tasks receive two more. All matched expectations. Only one of the 15 INVALID controls (D, unrepaired) is a true coincidence case that passes at the displayed numbers; the 12 wrong-service and missing-latency controls already fail there. The coincidental-rate tests added on 13 December are harder.

| Control | Count | Expected outcome |
|---|---:|---|
| Reference proof and alternate route (same concatenation, shift step) | 12 | Both earn a full solve |
| Correct number without steps | 6 | NO_DERIVATION |
| Ambiguous explanation | 6 | UNDECIDED, solve left null |
| Wrong combined rate or missing latency, printed value preserved | 12 | INVALID |
| Sound per-hop route | 6 | VALID_LOOSE |
| Unrepaired draft | 3 | INVALID |
| Correct repair, wrong location | 3 | Proof valid, diagnosis fails |

The three concrete transformations increase T₂ by one, double b, or increase T₁ by one. They help explain errors. They are neither independent model attempts nor sufficient evidence of a universal identity. The coefficient check handles the universal part for this restricted language. The [twelve unit tests](test_pilot.py) include the defects found by the Neon and Astra reviews, 32 small parameter combinations checked by two routes and a method that passes all three perturbations but fails the general rule.

### What Lean establishes

[Tandem.lean](Tandem.lean) imports the existing NC core. The theorem `delay_bound` proves that every admissible input with token bucket (20, 2) through (10, 1) and (5, L) satisfies A(t) ≤ D(t + 1 + L + 4) for all t ≥ 0 and L ≥ 0. The proof uses the service witnesses at each hop and the arrival constraint. The theorem `seven_fails` exhibits cumulative curves for L = 3 satisfying causality, eventual delivery, both service conditions and the input constraint, with D(7.5) = 17.5 < A(0.5) = 20.

Both compiled and used only propext, Classical.choice and Quot.sound. The core assumes an attained service witness. The explicit witness curves are left-continuous by construction, though continuity is not a separate Lean predicate here. These theorems do not verify the Python implementation, the translation from prose, or all possible network models.

### What the requested models contributed

- Claude Opus 5.5 proposed the latency coincidence and cautioned that a translator might supply missing reasoning. The sufficient-shift example here explicitly treats the positive part of the service curve via the inequality for all t. The design review, solver and translation used separate contexts.
- One fresh Opus 5.5 solver at high effort was instructed to read only [the task contract](INSTRUCTIONS.md) and tasks. Its [saved answers](examples/opus55.json) matched all six values and all three repair locations. All six used concatenation followed by the delay formula. This was one batch with instruction-level isolation. Opus participated in the design, A gives a candidate number, and A and D share inputs. The result is a smoke test.
- A separate Opus 5.5 context at high effort transcribed [five synthetic responses](examples/prose.json) using [the recipe](TRANSLATION.md). Compare [the output](examples/transcribed.json) with each sentence. The mappings were checked one by one against the originals (AI-assisted; no human expert check yet). The replay checks quote presence, which alone cannot establish fidelity.
- On 12 December a Gemini 4 Neon request failed at the provider's quota limit. On 13 December Gemini 4 Neon (high) and GPT-6.3 Astra (xhigh) each reviewed the pilot independently, without seeing Claude's conclusions (reviews available on request). Claude Opus 5.5 reproduced every reported checker defect before fixing it. Neon found the coincidental-rate and hidden-slack bugs; Astra found the comment, rounding and extra-field bugs and the step-guess weakness. Both independently recommend starting the TSN tier with CQF.

| Response | Check of the transcription | Result |
|---|---|---|
| p1 | Keeps the extra b/R₁ and missing T₂ | Invalid general rule, correct value |
| p2 | Preserves the sufficient-shift argument with C and L | Valid |
| p3 | Keeps the ambiguous sum verbatim, infers no formula | Undecided |
| p4 | Preserves the maximum instead of changing it to minimum | Invalid first step |
| p5 | Supplies no steps for the number alone | No derivation |

These are five pipeline examples with one translation each. A stochastic validator would need repeated runs and independent human checks. Twelve passing unit tests and 48 controls are development evidence, not an expert accuracy estimate.

## Proposal to discuss with Dr. Debnath

1. **Agree on the target.** Separate answer accuracy, proof validity, tightness, format, diagnosis and repair. Keep ordinary single-instance tasks separate from requests for a reusable rule. Resolve the [eight pending rubric decisions](../phase0/GATE.md) before the main study.
2. **Calibrate on human labels.** Give the expert source material and anonymized examples without model names, AI ratings or reference keys. Label independently, document disagreements and timing, and reserve fresh examples for final evaluation. Do not reuse the visible teaching tasks or the historical model responses as a hidden test.
3. **Build matched families.** Include valid alternatives, weak valid bounds, omitted steps, wrong theorem hypotheses, correct values with faulty proofs and false claims with explicit counterexamples. Include strict versus ordinary service and FIFO versus unknown scheduling. Neutralize filenames, IDs and task metadata that reveal truth. Keep related parameter variations together in one split.
4. **Check the validator.** Have a model map claims to a fixed vocabulary with source spans. A second reviewer checks fidelity and may request one revision. Preserve unresolved cases as abstentions with reasons and counts. Before admitting a task, try the human-approved solution, alternative and unchanged bad submission three times each through the stochastic adapter. Investigate inconsistent outcomes. Repeating deterministic software adds no such evidence.
5. **Run the evaluation under fixed conditions.** Freeze the task version, assumptions, prompts, reference derivations, checker version, model settings and trial budget. Separate solver, validator and expert roles. Restrict each solver to its assigned inputs. Record exclusions, time and cost. Score unguided attempts separately from guided or repaired ones.
6. **Report uncertainty.** For each model report the share of all attempts that pass, the share of items solved at least once in three trials and the share solved in all three. Report human-labelled false acceptance, false rejection and coverage. For correct values, give counts for invalid derivations, missing derivations and unresolved cases separately. Bound the combined error fraction by treating unresolved cases first as all valid, then as all invalid. Resample whole task families for uncertainty after enough independent families exist.

This is a proposal for a review meeting. The main study is still pending. No model ranking or rubric approval is implied.
