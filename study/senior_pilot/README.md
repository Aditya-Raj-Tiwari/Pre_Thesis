# Can an AI get the right delay for the wrong reason?

**A teaching pilot for the network calculus thesis · 13 December 2026**

Start with [the interactive example](lesson.html). Change the second server's latency. Predict which calculation will change before you move the slider.

The thesis asks how well a correct answer predicts a correct derivation. This pilot tests the measuring instrument first. Can it accept two sound routes, detect a mathematical error that leaves the answer unchanged, and say when it cannot decide?

## 1. Understand the problem in five minutes

Imagine two servers in a row. A flow can send a short burst of 20 kbit and continues at up to 2 kbit per millisecond. Server 1 guarantees a rate of 10 kbit/ms after a latency of 1 ms. Server 2 guarantees 5 kbit/ms after 2 ms.

- An **arrival curve** limits what can enter during any interval. Here the token bucket allows at most 20 + 2t kbit in an interval of length t > 0. At zero its value is zero.
- A **service curve** is a guarantee. A rate-latency curve has the form R max(t − T, 0). The server can deliver more.
- **Virtual delay** asks how long until cumulative departures cover the amount that had arrived by a given time. Interpreting this as individual bit delay requires an ordering assumption such as FIFO.

The sustained rate 2 is below both service rates. The same flow goes through both servers. Concatenation gives a guaranteed service curve with the slower rate and the sum of the latencies.

    C = min(10, 5) = 5 kbit/ms
    L = 1 + 2 = 3 ms
    d = L + b/C = 3 + 20/5 = 7 ms

Why divide only once? We applied a single delay theorem to the combined service. A separate per-hop calculation is possible and typically looser.

**A second proof.** Shift the service curve to the left by d. We want the service available at t + d to cover the arrival bound at t. For t > 0,

    5(t + 7 − 3) = 5t + 20 ≥ 2t + 20.

At t = 0 the arrival curve is zero. The inequality works for every nonnegative interval, so the horizontal deviation is at most 7 ms. For a smaller shift, the available service falls short as t tends to zero from above. This explains the best bound from these curves. The pilot checks the sufficient shift and scores the best value separately.

**An incorrect general rule.** Another solver also writes 7 ms.

    T₁ + b/R₁ + b/R₂ = 1 + 20/10 + 20/5 = 7 ms

The solver dropped T₂ and charged the original burst twice. The missing term and the extra term both happen to be 2 ms. The arithmetic is correct on this instance. Its proposed identity fails as a rule for other latencies and bursts. That distinction matters because these tasks explicitly ask for a reusable method.

**Try changing T₂ to 3 ms.** The justified bound becomes 8 ms. The faulty formula stays at 7 ms. A larger upper bound by itself does not disprove a smaller one. Here is the missing evidence.

A permitted input sends a single 20 kbit burst just after zero. The first server outputs at rate 10 from time 1 until it has served the burst. The second outputs at rate 5 from time 4 until time 8. At t = 0.5 ms the entire 20 kbit has entered. At t + 7 = 7.5 ms, only 5 × 3.5 = 17.5 kbit has left. So 7 ms of waiting was not enough for the data that arrived by 0.5 ms. (Lean proves exactly D(7.5) < A(0.5). Because this D is continuous, the virtual delay at 0.5 ms is 7.5 ms, but Lean does not define virtual delay itself.) This single admissible example refutes a universal guarantee.

[Lean proof](Tandem.lean) checks both the bound for any nonnegative T₂ at these fixed rates and burst, and the particular counterexample at T₂ = 3. See [the precise scope](STUDY.md#what-lean-establishes).

**What about a sound but loose answer?** At the original settings, hop 1 gives 1 + 20/10 = 3 ms. The output burst becomes 20 + 2 × 1 = 22 kbit. Hop 2 gives 2 + 22/5 = 6.4 ms. Their sum, 9.4 ms, is a valid bound. It misses the best requested value. This is why the benchmark records validity and tightness separately.

## 2. What the project had already done

| Stage | What to open | What you learn |
|---|---|---|
| Initial research | [Findings](../../docs/findings.html) | Why running a formula only tests that calculation. The mathematical statement and the reasoning need their own checks. |
| First Lean work | [Warm-ups](../../NCProofs/Basic.lean), [definitions](../../NCProofs/NC/Core.lean), [statements](../../NCProofs/NC/Statements.lean) | A proposition states a claim. A proof establishes it from specified assumptions. The checker cannot decide whether we translated the intended claim faithfully. |
| Early pilot | [Seven problems](../../pilot/RESULTS.md) | The first tasks were easy for the tested models. The definition of service and the zero-flow case mattered. This folder is local. |
| Larger prototype | [Report](../../proto/REPORT.md), [scorer](../../proto/check/score.py) | 36 items, three configurations with three samples each, plus 88 extra responses to test changes in context. The saved 412 scores can be reproduced. |
| Proof standard | [Draft rubric](../phase0/RUBRIC.md), [decisions](../phase0/GATE.md) | Eight decisions remain open. Three AI raters agreed on 7 of 10 worked examples. Human judgement is still needed. |
| This pilot | [Study design and evidence](STUDY.md) | We test whether the grader can distinguish submissions even when the final answer is held fixed. |

The old four levels have different jobs. **L1** compares the reported value with a reference. **L2** checks intermediate mathematical claims. **L3** asks Lean to verify a formal statement. **L4** asks reviewers to assess explanations and disagreements. The earlier Lean tasks were a separate set. A Lean proof of an NC theorem does not automatically validate a model's prose on a numeric problem.

## 3. What Senior SWE-Bench changes

[Snorkel's article](https://senior-swe-bench.snorkel.ai/blog/2026-06-16-how-it-works) is a useful reference for evaluation design. Its most useful question here is whether the test recognizes correct work even when its form changes. We use NC theorems to decide the mathematics.

| Senior SWE-Bench | What we try here | Why |
|---|---|---|
| Design-and-Build | Derive a reusable bound for a stated scenario | Tests constructive reasoning without prescribing a single proof route. |
| Investigate-and-Fix | Find the first wrong step and deliver a complete repair | A guessed step number alone cannot earn a full solve. A guess plus an independently correct proof still can: always answering "step 1" solves E and F. A stated reason for the failure is still needed. |
| Behavioral tests | Replay the mathematical claims at the given inputs and three variants | A coincidental number becomes visible. |
| Pass-to-pass checks | Keep the draft's steps that were already correct. Only D's draft also prints the right value (E's gives 1.25 ms, F's 3.6 ms) | A repair should keep what already works. |
| Fail-to-pass checks | The violated rule must fail before correction and pass afterwards | This is the evidence that the repair addressed the error. |
| Adaptive validation | A separate model transcribes prose into stated operations, with quoted evidence | The aim is to accept different wording without letting the translator silently improve the proof. The code only checks that each quote exists; fidelity was checked by hand on five synthetic examples. |
| Rubrics and expert review | Human review for ambiguity, explanation quality and disputed conventions | Fluency cannot rescue an incorrect identity. |
| Oracle and no-op controls | Sound reference and alternate methods, answer-only submissions, and unchanged faulty drafts | We evaluate the grader before drawing conclusions about solvers. |

A deliberate difference is that the math assumptions stay explicit. Hiding a needed hypothesis can change whether a proposition is true. The pilot uses a restricted formula language to get exact checks. It is an experiment in grading, with six development tasks and no hidden holdout.

## 4. Run and explain it yourself

From the Lean project root, run these offline commands with Python 3.12. The Python pilot needs only the standard library.

```sh
cd study/senior_pilot
python3 -B check.py A examples/reference.json
python3 -B check.py A examples/coincidence.json
python3 -B check.py D examples/repair.json
python3 -B run.py
python3 -B -m unittest -v
python3 -B audit_legacy.py
```

Open [the coincidental answer](examples/coincidence.json). Read the output in this order.

1. `value_matches` is true. The final number matches the reference.
2. `instance.ok` is true. On this particular input the claimed formula equals the right number.
3. `method.ok` is false at step 2. The asserted equality fails when the parameters vary.
4. `variants` identifies examples of the failure. Changing T₁ alone does not catch it.
5. The final `status` is INVALID because the task asks for a general method. In an audit, `diagnosis_ok` separately records whether the solver found the first error in the draft.

For the Lean companion, run from the project root with the pinned Lean and Mathlib installed.

```sh
lake build
scripts/check.sh study/senior_pilot/Tandem.lean TandemPilot.delay_bound TandemPilot.seven_fails
```

Expected verdict is PASS. The pilot sits outside the default library build, so the second command matters. To run your own proof, use [the exact task format](INSTRUCTIONS.md) and substitute its JSON file in the first command. To replay everything without making model calls, `python3 -B run.py --json` prints all controls, variant results and saved model trials.

## 5. How the code decides

[check.py](check.py) reads formulas and checks units. At fixed rates, every supported result is a linear combination of b, T₁ and T₂. For the original task the correct coefficient triple is (1/5, 1, 1). The faulty one is (1/10 + 1/5, 1, 0). Substituting (20, 1, 2) gives 7 for both. The triples differ, so the formulas cannot agree on every allowed input.

This is stronger than trying three nearby points. For a sufficient upper bound, each coefficient of the difference from the required expression must be nonnegative because the parameters can grow independently. The [tests](test_pilot.py) include a wrong method that passes the displayed point and all three perturbations.

For independent practice, explain why doubling the burst gives 11 ms by the service formula and 13 ms by the faulty formula. Then explain why 13 ms can still be safe while the claimed equality is false. If you can do both, you can explain the main research question to Dr. Debnath.

## Reading and attribution

- Le Boudec and Thiran, [Network Calculus](https://leboudec.github.io/netcal/latex/netCalBook.pdf), Definition 1.1.1, Theorems 1.4.2–1.4.4 and 1.4.6, and §1.4.3, especially printed pages 28–29. The local [source index](../sources/CITATIONS.md) records the edition and page offset.
- Henry Kiss Ehrenberg, [How Senior SWE-Bench works](https://senior-swe-bench.snorkel.ai/blog/2026-06-16-how-it-works) and [the July 30 update](https://senior-swe-bench.snorkel.ai/blog/2026-07-30-refresh). The update describes repeated trials and a judge panel.
- This is an AI-assisted development artifact. Codex implemented and tested the pilot. Claude Opus 5.5 proposed the coincidence example and participated in separate solver and transcription trials. The earlier [Neon rubric critique](../phase0/review_neon.md) informed the model conventions. On 13 December Gemini 4 Neon and GPT-6.3 Astra reviewed the pilot independently ([Neon](review_neon_2026-12-13.md), [Astra](review_astra_2026-12-13.md)); Claude Opus 5.5 reproduced and fixed the checker defects they found. No human expert approval is implied.
