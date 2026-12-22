# Right Bound, Wrong Proof? A feasibility prototype and direction report

*30 November 2026. Prototype of the design in "LLM-Generated Network Calculus Proofs: Literature Review and Research Design" (Part E).*

> **What this is, and what it is not.** This is an AI-built feasibility prototype. It runs the whole pipeline once, at small scale, to show which parts work, which are hard, and where the thesis effort should go.
> - **Built by:** Claude Opus 5.5 as coordinator, with Codex models as test subjects and Codex and Gemini as verifiers.
> - **Voice:** "I" and "me" in this report mean Claude, the coordinator; "the student" means Aditya.
> - **What it is not:** the thesis, or thesis results.
> - **Not done here, and left to the student:**
>   - the NC expert's gold labels;
>   - the student's own blind labels on 25 answers (sheet in `human_labels/`);
>   - the rubric decisions listed in §6;
>   - the design decisions;
>   - the thesis text.
> - **AI assistance:** the prototype and this report were produced with the AI tools named above. No number here is a thesis result.
>
> Every number below was audited independently by Codex (gpt-6.2-astra) and Gemini 4 Neon against the raw files, and corrected afterwards (§8).
>
> **Corrected on 22 December 2026.** Later checks changed how three points must be read. Details: [study/CORRECTIONS.md](../study/CORRECTIONS.md).
> - **luna-low's "21 of 38" is not an error rate.** By attempt it is 0 of 12, 9 of 14 and 12 of 12. It shows how the model wrote its answers in two of three attempts.
> - **The "86/100" CBS count is withdrawn.**
> - **The L2 checker described here accepts some faulty derivations.** `study/grader/` replaces it.

---

## 1. Summary

1. **The pipeline runs end to end, but the checkers were the hard part, not the tooling.**
   - Every stage was built: a seeded generator, an exact NC reference engine, deterministic L1/L2 checkers, a Lean L3 harness, a cross-family L4 judge set and descriptive statistics.
   - On real model output the L2 checker needed **eleven fixes** (§5). Seven came from my own inspection and from a human reader. Four of the most serious came from the two independent audits: L2 had been passing one-step stub "derivations".
   - **Lesson:** a deterministic proof checker cannot be trusted until it has been audited on natural output, not only on seeded faults.
2. **There is a spread, and it is between models, not between tiers.**
   - gpt-6.2-sol (medium) and gpt-6.2-astra (high) were perfect on every numeric tier T1–T4: 60/60 values, 60/60 proofs.
   - The weak model, gpt-5.6-luna (low), reached **63% value accuracy but only 28% proof correctness**.
3. **"Right value, wrong proof" is large for the weak model and absent for the strong ones.**
   - 21 of luna-low's 38 correct values had no valid derivation: 9 answers with no steps at all, and 12 with a single boilerplate step, 6 of which also returned the wrong type (a backlog "in ms", a delay "returned" by the concatenation theorem).
   - This is the thesis's H1 phenomenon. Here it shows up as *missing or fake reasoning*, not as subtle mathematical errors.
4. **Formal proof (L3) separates the models.**
   - On 9 frozen Lean statements (7 true, 2 false), luna-low proved 0/9.
   - sol-medium proved 6/9 one-shot and 9/9 after repair. The repair gain came from fixing a single typo in a shared helper lemma, so it is effectively one repair, not three.
   - The false statements were *labelled* false in their file name and docstrings, so this measured proof skill, not resistance to false claims (§4.5).
5. **LLM judges are strong at this difficulty, which mainly shows the items are too easy to test them.**
   - On 40 known-truth derivations, both the Codex and the Neon judge were 100% correct, located the first wrong step in 20/20, and got the error code in 17/20.
   - On 30 natural answers they agreed with L2 at κ = 0.87 and κ = 1.00.
   - Two answers expose a **rubric ambiguity** (§4.6) that a human must settle.
6. **The wrong-theorem-card manipulation (H3) had no effect**, but only two cards were altered, with one sample each, and the weak model answered that condition with boilerplate.
7. **Models found errors in the benchmark.** Two find-the-error items have a second wrong step; one model said so. Also, the find-the-error prompt lacked an error-code explanation that the judges were given (§4.3).

---

## 2. What was built

```
proto/
  PLAN.md                  selected plan (revised after reviews)
  engine/nc.py             exact rational network calculus: token bucket, rate-latency, closed theorem list, wrong cards
  gen/generate.py          seeded generator (main seed 2026, dev seed 7): items, private references, valid intermediate
                           objects, reference derivations
  prompts/                 system prompts for three context conditions
  check/score.py           L1 value check and L2 structured-proof check (see "How L2 works" below)
  gold/gold.py             known-truth set: 20 reference derivations + 20 single-fault mutants (E2, E3, E4, E5, E9)
  judges/                  frozen anonymised L4 judge set (70 cards), judge outputs, analysis (κ, AC1, PABAK)
  l3/                      Lean checker (frozen-file hashes, statement-type probe, forbidden tokens incl. #exit,
                           axiom whitelist, refutations) and prover runs
  stats/analyse.py         descriptive statistics
  human_labels/            blind sheet with 25 natural answers for the student to label
  results/main/            l1l2.jsonl, stats.md, judges.md, adjudication.md, overrides.json
  audit_codex.md, audit_neon.md   the two independent audits
NCProofs/NC/               Lean NC core; frozen statements p1–p7 (true), p8–p9 (false)
```

**How L2 works, precisely.** It does **not** recompute each step from its cited inputs. For each step it checks:
- the theorem is on the closed list; off-list citations become *undecided*;
- the theorem's hypotheses actually hold in this instance (strict, FIFO);
- the result has the type and unit the theorem produces (`TYPE`);
- any curve result is one of the item's valid intermediate curves, within floating tolerance (otherwise E3, or E4 for output curves);
- a theorem citation is not empty: no numbers, hypotheses, inputs or checkable result means `VACUOUS`.

For the derivation as a whole:
- the final value must come from a bound-producing step (`UNSUPPORTED`); a derivation written only in prose is *undecided*;
- the value is classified as exact, loose-valid, unsound (below a tight reference), below a non-tight method reference (review), or wrong.

Refusal reasons are matched by keyword. That proved unreliable in both directions (§5), so refusal reasons were adjudicated by hand.

**Items: 36 main + 36 dev.**
- **Derive (24):**
  - T1: single node, ×4.
  - T2: tandem, pay bursts only once, ×4.
  - T3a: tandem with local cross traffic, blind multiplexing, SFA method, ×4.
  - T3b: cross traffic through both nodes, with burst propagation, ×4.
  - T4: FIFO node, strict or not, ×4.
  - Theorem-switching siblings, ×4.
- **False claim (6).**
- **Find the error (6).**

Units are kbit, Mbit/s and ms throughout.

**Models under test.** Three Codex models, run as Orca workers and instructed to answer by hand without running code. Isolation was by instruction only. luna-low's outputs look templated: identical boilerplate across items in one sample.

| Name used here | Model | Effort |
|---|---|---|
| luna-low | gpt-5.6-luna | low |
| sol-medium | gpt-6.2-sol | medium |
| astra-high | gpt-6.2-astra | high |

- **Main condition:** 3 samples each.
- **Context ablation:** luna-low and sol-medium, 1 sample on 22 items.
- **Development spread gate:** run with luna-low only.
- **Not used:** a Claude Haiku run was blocked by Anthropic's safeguards (`reasoning_extraction`) when asked to write out "your reasoning". Claude was therefore not used as a subject. Models now return a short `method_summary` plus structured steps.

**Verifiers.** Codex gpt-6.2-astra (xhigh) and Gemini 4 Neon (xhigh):
- reviewed the plan;
- acted as L4 judges;
- audited this report.

---

## 3. Plan selection, and what the reviews changed

The prototype keeps the design's pipeline but cuts its scale: 36 instead of about 240 items, 3 models, 3 samples. Reviews by Codex, Gemini Neon and an external reviewer changed the plan before anything ran:

| Review point | Change made |
|---|---|
| Gold standard was circular (L2 + coordinator) | Known-truth gold set (reference derivations + seeded mutants); find-the-error and false-claim items with known truth; a blind sheet for the student; adjudications documented |
| The closed theorem list marks valid off-list proofs as wrong | Off-list steps become *undecided*, not wrong |
| Blind residual stays valid at a strict FIFO node; FIFO is needed only for the aggregate-to-flow transfer | Encoded ("valid but loose") |
| E9 only against a proven-tight reference | T3 (SFA, not tight): lower values go to review |
| Ceiling risk | Cross-traffic propagation, theorem-switching siblings, dev spread gate, 2 false Lean statements |
| Statistics too small for tests | Descriptive counts and bootstrap CIs, no p-values. On T1–T4 every item is its own family, so the "family-clustered" bootstrap is an ordinary item bootstrap |

---

## 4. Results (descriptive; prototype, not powered)

### 4.1 Value vs. proof, numeric derive items T1–T4 (20 items × 3 samples)

| Model | Value correct | Proof correct (L2) | Right value, invalid proof |
|---|---|---|---|
| astra-high | 100% [100, 100] | 100% [100, 100] | 0/60 |
| sol-medium | 100% [100, 100] | 100% [100, 100] | 0/60 |
| luna-low | 63% [47, 80] | **28% [18, 40]** | **21/38** |

Brackets are bootstrap 95% CIs over items; [100, 100] is degenerate at the ceiling.

**luna-low in detail.**

| | T1 | T2 | T3a | T3b | T4 |
|---|---|---|---|---|---|
| Value correct (of 12) | 11 | 10 | 4 | 1 | 12 |
| Proof correct (of 12) | 7 | 6 | 0 | 0 | 4 |

Its three samples behaved like three different strategies:

| Sample | Values correct | Valid proofs | Behaviour |
|---|---|---|---|
| s1 | 12 | 12 | Real derivations |
| s2 | 14 | 5 | 28 of its 36 answers have empty steps |
| s3 | 12 | 0 | Every derive answer is one boilerplate step ("Result follows from the stated data and theorem hypotheses.") |

- **The 21 right-value-invalid answers** are 9 from s2 with no steps and 12 from s3 with stubs; 6 of the stubs also return the wrong type.
- **Undecided (5):** 4 per-hop T3a answers in s1 whose arithmetic is written only in prose (loose but plausible values), and 1 T1 answer.
- **15 values above the reference** (wrong): T3b 9, T3a 4, T2 2. These come from empty or stub derivations (9) and, in s1 T3b, from swapped residuals or dropped burst propagation (4), per Neon's audit.
- **2 values below the SFA reference** (T3-15 and T3-16, s3): adjudicated invalid (`results/main/adjudication.md`).

### 4.2 Refusals: theorem-switching siblings and false claims

| Model | Siblings: correct refusal | + correct reason | False claims: rejected | + correct reason |
|---|---|---|---|---|
| astra-high | 12/12 | 12/12 | 18/18 | 18/18 |
| sol-medium | 12/12 | 12/12 | 18/18 | 18/18 |
| luna-low | 12/12 | 8/12 | 18/18 | **6/18** |

- **No model accepted a false claim.**
- luna-low gave the right verdict without a substantive reason in **16 of 30 refusals**: 10 empty (s2) and 6 identical boilerplate reasons (s3).
- Reasons were adjudicated by hand: **13 correct reasons** were missed by the keyword check (`results/main/overrides.json`). Before the audit fix, the same check also *accepted* 4 boilerplate reasons by accident.

### 4.3 Find-the-error (6 items × 3 samples)

| Model | First wrong step located | Step and code both correct |
|---|---|---|
| astra-high | 18/18 | 15/18 |
| sol-medium | 18/18 | 15/18 |
| luna-low | 14/18 | 12/18 |

Caveats:
- **FE-04 code misses.** All 6 code misses by the two strong models, and luna-low's misses in s1/s2, are on FE-04: models chose E1 (wrong theorem) where the key says E5 (residual-service misuse). The subject prompt did not include the gloss "own burst only under FIFO" that the judges' prompt had, so the key and the prompt disagree. That is a rubric problem.
- **Accidental hits.** luna-low s3 answered `first_error_step = 1, 2, 3, 4, 5, 6` for FE-01 to FE-06, so 2 of its hits are accidental.
- **Two-error items.** FE-01 and FE-05 each contain a second wrong step, though the prompt says exactly one. sol-medium pointed this out.

### 4.4 Context ablation (RQ3), 22 items × 1 sample

| Model | Condition | Derive (12): value / proof | Unjustified bound on siblings | False claims + reason | E2 |
|---|---|---|---|---|---|
| luna-low | names only | 4 / 4 | 0/4 | 6/6 | 0 |
| luna-low | correct cards | 4 / 4 | 0/4 | 6/6 | 0 |
| luna-low | wrong cards | 4 / 0 | 0/4 | 6/6 | 0 |
| sol-medium | all three | 12 / 12 | 0/4 | 6/6 | 0 |

**H3 not supported for what was tested.** Limits:
- The "wrong" condition altered only TH_BLIND (strictness dropped) and TH_DELAY (stability dropped). The FIFO card was not altered.
- One sample per condition.
- luna-low answered the wrong-card condition entirely with stub steps, so its 0/12 proofs say nothing about the card.

### 4.5 L3: Lean 4, frozen statements

The statements are p1–p7 (true) and p8–p9 (false; I proved the negations). The checker verifies:
- the frozen-file SHA-256 hashes;
- the statement type (`example : NC.Stmt.pK := pK_solution`);
- forbidden tokens: `sorry`, `axiom`, `native_decide`, `#exit` and others;
- that `#print axioms` shows only the standard axioms.

| Prover | One-shot | Repair (≤ 5 compiles per file) | Notes |
|---|---|---|---|
| luna-low | 0/9 | 0/9 | Its true/false labels were right, but no proof was accepted. p5 and p7 contain `sorry` (they compile with a warning; the harness rejects them). The repair files are byte-identical to the one-shot files, so no repair happened. |
| sol-medium | 6/9 | **9/9** | The 3 one-shot failures (p2, p5, p7) were one typo (`add_le_add_left`) in a shared helper lemma, fixed once. p8 and p9 were refuted by counterexamples. 12 compiles in total. |

Caveats:
- **Labels leaked.** The false statements live in `FalseStatements.lean` and their docstrings say "(false)". The provers were told this file contains them, so the refutations test *proof construction with known labels*, not whether a model notices a false claim. A blind test needs neutral names and comments.
- **Concatenating the proof and the probe into one file is bypassable.** `#exit` is now forbidden, but namespace tricks remain possible. For the thesis, check by importing the submission from a separate file, or use comparator.

### 4.6 L4 and L2 validation

**Known truth (40 gold derivations: 20 correct, 20 with one seeded fault).**

| Checker | Accuracy | Faults caught | False alarms | First wrong step | Error code |
|---|---|---|---|---|---|
| L2 (deterministic) | 100% | 20/20 | 0/20 | – | – |
| Codex judge (gpt-6.2-astra, xhigh) | 100% | 20/20 | 0/20 | 20/20 | 17/20 |
| Neon judge (gemini-4-neon, xhigh) | 100% | 20/20 | 0/20 | 20/20 | 17/20 |

- All three code misses, for both judges, are the T1 E9 mutants labelled E3.
- The mutants were written by the author of L2, and the judges were allowed arithmetic.
- **These items are too easy to stress-test any checker.**

**30 natural answers (no ground truth).** They are 15 drawn from the 27 answers the then-current L2 flagged, plus 15 drawn from the 153 it passed, so this is not a random sample. By chance none of luna-low's s3 stubs is among them.

| Pair | n | Raw agreement | κ | AC1 | PABAK |
|---|---|---|---|---|---|
| L2 vs Codex | 30 | 93% | 0.87 | 0.87 | 0.87 |
| L2 vs Neon | 30 | 100% | 1.00 | 1.00 | 1.00 |
| Codex vs Neon | 30 | 93% | 0.87 | 0.87 | 0.87 |

**Open rubric question (J47, J50).** The steps correctly derive 1.4 ms and 0.65 ms, but the final answers state 1.46 ms and 0.675 ms.
- Codex: *valid, loose*, because a larger bound follows.
- Neon and L2: *flawed*, because the final answer does not follow from the derivation as written.

A human has to decide this rule. Earlier J18 was a third disagreement; with the audited L2 it is decided invalid, matching both judges.

---

## 5. What went wrong in the pipeline (the most useful part)

| # | Problem | Found by | Fix |
|---|---|---|---|
| 1 | Claude Haiku subject run blocked by safeguards (`reasoning_extraction`) | Run failed | Codex subjects; ask for the derivation and a short method summary, not "your reasoning" |
| 2 | L2 false alarm: valid partial token-bucket sums not in the valid set (T4, and later also S4-21) | Me; the S4-21 case by the Neon audit | All pairwise sums added |
| 3 | Subset runs scored on all 36 items (56 fake parse failures) | Implausible numbers | Score only the items asked |
| 4 | `theorem_id: "null"` written as a string made a step undecided | Review queue | Normalisation |
| 5 | Refusal-reason keyword check: 13 correct reasons missed, 4 boilerplate reasons accepted ("r t" matching inside "under the"), and `r > R` matching "R > r" | Me and both audits | Regex fixed; 13 documented overrides. **Use a judge or human for reasons.** |
| 6 | Two find-the-error items had two wrong steps; FE-04 key and prompt disagree | A model; the Neon audit | Documented |
| 7 | A correct refusal that *cites* the refused theorem scored as E2 (6 luna-low refusals across conditions) | A human reader | Step-level E2 ignored for correct refusals |
| 8 | "Undecided" answers counted as valid in the statistics | A human reader | Undecided is never valid |
| 9 | **L2 passed one-step stub derivations and wrong-type results** (backlog "in ms", delay from TH_CONCAT): 12 right-value answers wrongly passed | Codex and Neon audits | `TYPE`, `VACUOUS`, `UNSUPPORTED` checks. luna-low proof correctness went 55% → 28%, right-value-invalid 9/38 → 21/38 |
| 10 | The first version of fix 9 rejected prose-only per-hop derivations and 8 of my own gold derivations | Neon audit; the gold set | Prose-only → undecided; vacuous only if nothing is checkable |
| 11 | Reproducibility: the scorer appended to old results; re-running the judge builder re-shuffles the J-ids; the L3 checker was bypassable with `#exit` | Both audits | Scorer overwrites; builder refuses to rebuild; `#exit` forbidden |

Leak control: pilot proofs, atlas-lean and the reference refutations were moved out of the workspace during the runs. This was by instruction only, not a sandbox.

---

## 6. Hypotheses, and decisions only a human can make

- **H1 (value overstates proof correctness).** Supported for the weak model (21/38 correct values without a valid proof); absent for the two strong models on T1–T4. *(Corrected on 22 December 2026: the 21 come from two of three attempts, in which the model mostly wrote one step or none. This is not enough to support H1. See the note at the top.)*
- **H2 (checkers are reliable).**
  - On easy known-truth items, L2 and both judges are perfect.
  - On natural output, L2 needed 11 fixes. Its first version would have reported 9/38 instead of 21/38, so **unaudited deterministic checkers can understate the effect by more than half.**
  - The judges agree with each other at κ = 0.87, but agreement is not accuracy. The real test is human labels on harder items.
- **H3 (a wrong card induces errors).** Not supported for the two altered cards (§4.4 limits).

**Rubric decisions for the student and the NC expert:**
1. Is a final answer weaker than what the steps derive (J47, J50) valid, or an error?
2. Is a derivation that is correct but written only in prose (luna-low s1 T3a) acceptable, or must it follow the step schema?
3. Is FE-04 E1 or E5?
4. Does a refusal need a counterexample, or is naming the violated hypothesis enough?

---

## 7. Direction for the thesis

1. **Audit the checker before measuring with it.** Most corrections in this prototype came from reading natural outputs and from independent audits, not from the gold set. Budget explicit time for this, and report checker changes.
2. **Use weaker and more diverse models, and harder tiers.** Two of three subjects were at the ceiling on T1–T4. Keep T1/T2 as about 10 anchors. Spend the budget on FIFO networks, feed-forward networks and CBS (design tiers 4–6), and include open-weight and specialist models. The dev gate here ran with one model only; run it with every model group.
3. **Make "no or fake reasoning" a first-class error class.** Here it dominates the value–proof gap. Track it separately from mathematical errors (E1–E9).
4. **L3 is the most discriminating layer**, but the false-statement test must be blind (neutral names), and the checker should import the submission or use comparator. The "repair" effect needs proper control: measure what changed between attempts.
5. **L2 design.** Recompute each step from its cited inputs (Nancy or the exact rational engine) instead of matching against an enumerated valid set. Enforce result types. Never grade free-text reasons with regex.
6. **Labels.** The ~150-proof expert gold set in the design is necessary. Start with the student's 25-item blind sheet, which also gives the labelling time per proof.
7. **Infrastructure.** Plain Python with seeded configs and JSON logs was sufficient.

**Comparison with the two external reports** (their claims were not re-verified here except where noted):

| Question | Gemini deep-research report | Claude report | Prototype evidence |
|---|---|---|---|
| L2 engine | Nancy recomputation; Z3 too slow on nonlinear terms | Z3 with model-supplied witnesses | Instance-level exact checking works, but matching against an enumerated valid set was the main source of L2 errors. Prefer step recomputation from inputs. |
| atlas-lean v1 licence | "Share-Alike" | – | Contradicted by our repository check (`verify/final_report.md`): `v1/LICENSE:1-2` is "CC BY-NC 4.0 with a no-training rider … evaluate … prohibited". |
| CBS reference | panco CBS; calibrate against the in-house solver | 86/100 TSNBench CBS cases reproduced by a reconstruction | Not tested here. The 86/100 count is withdrawn (22 December 2026, see the note at the top). |

---

## 8. Verification of this report

Two independent audits checked every number and claim against the raw files: `audit_codex.md` (11 mismatches) and `audit_neon.md` (14 mismatches, 6 overclaims). Their main findings:
- L2 passed stub derivations, so the headline was understated.
- The reason regex had false positives.
- The judge sample did not include all flagged answers.
- The L3 false-statement labels leaked.
- The repair effect was a single typo.
- The FE-04 rubric mismatch.
- The reproduction commands were broken.

All of these are corrected above. Numbers in this version were regenerated from the corrected code:
- `results/main/stats.md` and `results/main/judges.md`;
- gold: L2 20/20 with 0 false alarms;
- the two strong models are unchanged at 100%.

Not independently verifiable within the audits' evidence:
- the Haiku block;
- the dev seed;
- who found which bug;
- the external reports' claims.

---

## 9. Still to do (by the student)

1. **Label the 25 blind answers** in `human_labels/sheet.md` (into `labels.csv`) before opening `results/` or `judges/`, and record the minutes per answer.
2. Settle the four rubric decisions in §6, with the supervisor or the NC expert.
3. Take the design's Part F decisions to the supervisor: CBS reference, framing, expert hours, L3 scope, atlas-lean, budget.

## 10. Limitations

- **Small:** 36 items, 3 models from one family (Codex), 3 samples, 1 sample in the ablation. Model identity is confounded with reasoning effort. Nothing here is powered, and there are no cost or token measurements.
- **Harness agents, not API calls:** no temperature control, isolation by instruction only, and evident templating in some samples.
- **Conflicts:**
  - the coordinator (Claude) wrote the items, references, mutants and checkers, and adjudicated undecided answers and reasons;
  - the Codex judge and the Codex subjects are the same family.
- **References:** exact closed forms for T1, T2 and T4; the T3 reference is the non-tight SFA value. There are no TSN/CBS or unit-conversion (E8) items. panco cross-checks exist only from the pilot.

## 11. Reproduce

Run from `proto/` with `NC_PRIVATE` pointing at the private reference directory. References are kept outside the repository.

```sh
python3 gen/generate.py --seed 2026 --split main
python3 gold/gold.py                                   # L2 on known truth
python3 check/score.py main runs/main/*/names/s* runs/main/*/correct_cards/s1 runs/main/*/wrong_cards/s1   # overwrites results
python3 stats/analyse.py results/main/l1l2.jsonl > results/main/stats.md
python3 judges/analyse.py > results/main/judges.md     # the judge set is frozen; do not re-run judges/build.py
cd .. && for m in luna-low sol-medium; do for ph in oneshot repair; do python3 proto/l3/check_l3.py proto/l3/$m/$ph; done; done
```
