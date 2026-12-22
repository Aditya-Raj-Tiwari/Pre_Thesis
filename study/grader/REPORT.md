# Grader v2: report (18 December 2026)

Claude (AI) wrote this report and the code. "I" means Claude. The student (Aditya) and the
NC expert have not reviewed it yet, so no number here is a thesis result. Every number
below can be reproduced with the commands in section 7. The per-answer outputs are in
`private/`, which is git-ignored because it quotes reference values.

> **Added on 22 December 2026, after harder tests. The code is unchanged.** Four points below are too strong as written:
>
> - **Section 3, "no answer with a correct final value contains a mathematically wrong step".** Right is: the checker
>   *found* none. Of the 327 right answers (263 values or curves, 64 refusals), 150 have at least one step that it
>   could not check, and it does not read the explanations.
> - **Sections 3 and 6, luna-low's 21, 26 or 15 of 38.** These are not error rates. By attempt they are 0, 9, 12 (old
>   checker), 0, 14, 12 (strict) and 0, 9, 6 (lenient), out of 12, 14 and 12 right values. In attempts 2 and 3 the
>   model mostly wrote one step or none.
> - **Section 5, "errors are systematic".** In two later runs with theorem names only, Sonnet was right on 12 and on 5
>   of the 12 tasks. So it does not use the wrong formula every time.
> - **Section 2.3, note [c].** In 10 of the 14 accepted answers, a later step still cites the deleted one. The checker
>   finds the missing result by itself and does not check the citation.
>
> The [README](README.md) lists the known weaknesses of the checker.

## 1. Why a new checker

The prototype's L2 check (`proto/check/score.py`) accepted a step if its curve appeared
anywhere in the item's list of allowed curves. It never asked *which* server or flow the
curve described. So a derivation could swap two residual curves, or reuse a cross flow's
entry curve at the second server, and still pass. The pilot built 16 such decoys (one
step changed, final value kept), and L2 accepted all 16 (`study/senior_pilot/audit_legacy.py`).

Grader v2 keeps a proof state of typed facts:

- `ARR(flows, position)`: an arrival curve of these flows at a server's input or output.
- `SVC(flows, segment)`: the service these flows receive over a run of servers.
- `BOUND(quantity, flows, segment)`: a delay or backlog bound.

It accepts a step only if the cited theorem, applied to given data or earlier results,
yields exactly that fact. The arithmetic is exact (fractions). Its interpretation search
covers every server and flow a step could be about. A claim that names a server
restricts the search to that server. The design, the diagnosis order and the verdicts
are documented at the top of `grade.py`.

## 2. Is the checker itself right?

### 2.1 References

The grader computes its own reference: the tightest bound derivable with the seven
listed theorems. It does this by closing the given facts under the theorems, at most
about 5,000 facts per instance, in under 1 s.

- **48/48** prototype derive items (main seed 2026 and dev seed 7) give the same
  reference as the prototype generator. The two are independent implementations; the
  grader's code shares nothing with `proto/engine/nc.py`.
- Every "loose alternative" the generator recorded (per-hop sums, the aggregate-output
  variant) is in the grader's closure.
- **12/12** probe items (`study/tasks/probe`) give the same exact reference as the probe
  builder.

### 2.2 Instances

The prototype stored only problem texts. `instances.py` reads the numbers from each
text and builds a structured instance. It then re-renders the text with the generator's
templates and requires a character-for-character match. All 48 match. It also checks
that `build(seed)` reproduces the stored items.

### 2.3 Known-truth sets

All sets are built from the generator's reference derivations, main and dev splits
together. "Strict" is the default policy (gaps and unlisted hypotheses are errors).
"Lenient" accepts both.

| Set | n | Truth | Strict | Lenient |
|---|---|---|---|---|
| Reference derivations | 40 | valid | 40/40 VALID | 40/40 VALID |
| Same, every number rounded to 4 significant digits | 40 | valid | 40/40 VALID | 40/40 VALID |
| Prototype mutants (`proto/gold/gold.py`, error propagated) | 40 | flawed | 40/40 flagged at the true step; code 40/40 | same |
| Decoys the old L2 accepted (one step changed, value kept) | 32 | flawed | **32/32** flagged at the true step | 32/32 |
| Each step's result scaled by 1.07, later steps unchanged | 192 | flawed | 192/192 at the true step | 192/192 |
| A THEOREM step cites another theorem of the same result type | 122 | flawed (E1) | 122/122 flagged, 114 at the step [a] | 21/122 [b] |
| A required hypothesis removed from the list | 88 | flawed (E2_UNLISTED) | 88/88 at the step | 0/88 [b] |
| One THEOREM step deleted (not the last) | 84 | depends | 70 GAP, 14 VALID [c] | 84 VALID [b] |

The old L2 accepted the 32 decoys (16 per split).

- [a] The 8 others are T4 items where `TH_FIFO_AGG` was relabelled `TH_DELAY`. That
  step is a true statement about the *aggregate*, so the error shows up where the
  aggregate's bound is used as flow 1's bound (reported at "final", code E1).
  The code agrees in 109/122 cases. In the other 13, the swapped-in theorem's
  hypothesis also fails, so E2 is reported instead of E1.
- [b] By design: the lenient policy accepts wrong theorem labels, unlisted hypotheses
  and unstated intermediate steps.
- [c] 14 deleted steps were not needed by any later step.

**Unit tests: 17, all pass** (`python3 -m unittest discover -s study/grader/tests`, about 10 s).
They cover:
- the references;
- the mutants and decoys;
- the T3b trap (cross flow's entry curve reused at server 2 → E4);
- `TH_BLIND` on a non-strict server → E2;
- `TH_FIFO_AGG` on a non-FIFO server → E2;
- a claim naming the wrong server;
- both policies;
- prose → UNDECIDED, and no steps → NO_DERIVATION;
- wrong result type;
- precision-aware matching;
- the five probe rules from the coordinator (section 5).

### 2.4 Number matching

A number from an answer matches an exact value if:
- its relative error is at most 1e-3, **and**
- its error is at most 5 units in the last digit it writes (never tighter than 1e-6
  relative).

With only the flat 1e-3 rule, the large closures produced chance matches. In the
known-truth sets under the lenient policy, two perturbed steps matched *other* true
facts within 1e-3. In the
stored answers, three luna-low sums matched a different true bound within 1e-3, even
though the values were wrong in the 4th or 5th significant digit. With the
precision-aware rule, those 3 verdicts change from UNDECIDED to INVALID (E3). No other
verdict depends on the rule.

## 3. Re-grade of the 448 stored prototype answers

- 144 false-claim and find-the-error answers are not derivations. They keep the old
  key-based grading, so their results are unchanged.
- The other 304 derive answers were graded by v2.

**Value (L1):** v2 and the old checker agree on all **304/304**.

**The stored old results are stale in 4 places.** `proto/results/dev/l1l2.jsonl` marks
4 dev luna-low one-step stubs (T4-17 to T4-20) as valid. The current `score.py` marks
them invalid (VACUOUS). The main split reproduces exactly. So the prototype's headline
numbers, all from main, are unaffected.

**Agreement on proof status** (valid / invalid / undecided):

| Policy | vs stored old results | vs old checker re-run |
|---|---|---|
| strict (default) | 282/304 (93%) | 286/304 (94%) |
| hypotheses not required | 289/304 (95%) | 293/304 (96%) |
| gaps allowed | 278/304 (91%) | 282/304 (93%) |
| lenient (both) | 285/304 (94%) | 289/304 (95%) |

**Every disagreement under strict (22, vs stored).** Listed one by one in
`private/disagreements.md`.

| n | Old → new | What happened | Which is right |
|---|---|---|---|
| 17 | valid → INVALID E2_UNLISTED | luna-low cites `TH_DELAY`/`TH_BACKLOG`/`TH_OUTPUT` (or the stub cites `TH_FIFO_AGG`) without listing *stability* (or *fifo*). The old checker recorded this but did not fail it. 4 of the 17 are the stale dev rows | Policy decision (section 6). Without the hypothesis requirement, 13 of the 17 agree with the old checker; the 4 stale rows stay INVALID |
| 3 | invalid → VALID | Correct refusals on S2-22 (r > R). The old checker's regular expression looked only at the `reason` field and missed "can persist indefinitely" (astra) and "stability fails" written in a step (luna, sol) | v2. The stability failure is stated |
| 1 | undecided → INVALID E3 | luna-low T3-11 s1: the per-hop sum is wrong in the 5th significant digit (an arithmetic slip in the second hop) | v2 at its stated precision; a 1e-3 tolerance would accept it |
| 1 | undecided → INVALID | luna-low T1-03 s2: the steps establish one output burst, the final answer gives a smaller one (below the reference) | v2 |

Under "hypotheses not required" and against the re-run old checker, 11 answers
disagree:
- the 3 refusals and 2 luna-low cases above;
- **6 luna-low one-step stubs.** For example, `TH_DELAY` with the right typed result
  and the boilerplate claim "Result follows from the stated data and theorem
  hypotheses". The old checker failed these as VACUOUS. For a one-step item a stub is a
  complete typed application of the right theorem, so v2 accepts it unless the
  hypothesis list is required.

### Corrected headline numbers (names condition, T1-T4, 20 items × 3 samples)

| Model | Right value | Proof valid: old | strict | hyps not required | gaps allowed | lenient |
|---|---|---|---|---|---|---|
| astra-high | 60/60 | 60/60 | 60/60 | 60/60 | 60/60 | 60/60 |
| sol-medium | 60/60 | 60/60 | 60/60 | 60/60 | 60/60 | 60/60 |
| luna-low | 38/60 | 17/60 | 12/60 | 23/60 | 16/60 | 27/60 |

"Right value, invalid proof" for luna-low: **old 21/38; v2 strict 26/38; v2 lenient
15/38.** For astra and sol it is 0 under every policy.

The 26 under strict:
- 9 have no steps (s2);
- 6 are one-step stubs with the wrong result type (s3);
- 11 have correct steps but do not list *stability*: 6 s3 stubs and 5 two-step s2 answers.

The 15 under lenient are the 9 with no steps plus the 6 wrongly typed stubs.

**The finding that matters most for the paper.** In all 304 stored derive answers and
all 96 probe answers, **no answer with a correct final value contains a mathematically
wrong step** (E2, E3, E4, E5 or E9). Every "right value, invalid proof" case is one of:
- no derivation at all;
- a wrongly typed or empty stub;
- an unlisted hypothesis;
- unstated intermediate steps.

So the data so far support "a correct number often comes **without** a checkable
derivation". They do **not** yet support "a correct number often hides **wrong**
reasoning". Every wrong step v2 found (E3, E4, E5, the wrong `TH_BLIND` formulas) led to
a wrong final value.

## 4. Error codes in the stored answers (strict, first error)

Among the 61 INVALID derive answers:

| Code | Count | Meaning |
|---|---|---|
| E2_UNLISTED | 26 | Hypothesis not listed |
| TYPE | 21 | Wrong result type, mostly stubs |
| E3 | 11 | Wrong value |
| E9 | 1 | Unsound bound |
| E1 | 1 | Wrong theorem |
| GAP | 1 | Unstated intermediate step |

In addition, 28 answers are NO_DERIVATION and 3 are UNDECIDED (prose only).

## 5. Probe grading

The coordinator asked me to grade the difficulty-probe answers (`study/tasks/probe/runs/`,
12 items, one sample per model) under five rules. All five are implemented and tested:

1. `TH_BLIND` on a `TH_CONCAT` result is E2, even when the value is the tight one.
2. A FIFO tandem crossed end to end by every flow counts as FIFO for the aggregate,
   so `TH_CONCAT` + `TH_FIFO_AGG` is VALID and the per-hop sum is VALID_LOOSE.
3. The wrong `TH_BLIND` latency forms are flagged as E3 and named.
4. Both refusal verdicts are correct on P10.
5. Extra hypothesis names are harmless.

Per-answer results are in `private/probe_grades.json`.

| Model | Right value | VALID strict | hyps not required | gaps allowed | lenient (+ loose) | Right value, invalid (strict → lenient) | First errors (strict) |
|---|---|---|---|---|---|---|---|
| gpt-6.2-sol-medium | 12/12 | 12 | 12 | 12 | 12 | 0 → 0 | none |
| gemini-4-hydrogen-medium | 12/12 | 12 | 12 | 12 | 12 | 0 → 0 | none |
| claude-sonnet-5-5-medium, with theorem cards | 12/12 | 12 | 12 | 12 | 12 | 0 → 0 | none |
| gemini-4-carbon-medium | 10/12 | 10 | 10 | 10 | 10 (+2) | 0 → 0 | none; P07/P08 per-hop, VALID_LOOSE |
| claude-haiku-5-5-medium | 10/12 | 4 | 8 | 6 | 10 (+2) | 6 → 0 | E2_UNLISTED 6, GAP 2 |
| claude-sonnet-5-5-medium | 5/12 | 5 | 5 | 5 | 5 | 0 → 0 | E3 7: `T + bc/(R - rc)` |
| gpt-5.6-luna-low | 5/12 | 4 | 5 | 4 | 5 | 1 → 0 | E2_UNLISTED 3, E3 5; `T + bc/R` appears in 7 answers in all (once with the entry curve reused) |
| gpt-5.6-luna-low, with theorem cards | 3/12 | 2 | 3 | 2 | 3 (+4) | 1 → 0 | E2_UNLISTED 9, E3 1 [d] |

- [d] Hard errors behind the unlisted hypotheses: E3 3, E5 2 (cross traffic ignored at
  the second server on P05/P06).

What the probe shows:

- **Errors are systematic.** Each weaker model repeats one wrong `TH_BLIND` formula on
  every blind item. Sonnet uses `T + bc/(R - rc)` in all 7 failures; luna uses
  `T + bc/R` in 7 answers. With the theorem cards, Sonnet makes no errors.
- No model fell into the rule-1 trap (`TH_BLIND` on a concatenation) in these runs, so
  that rule is covered by a synthetic test only.
- Haiku's 6 right-value-invalid answers are all unlisted *stability* or bundled
  intermediate steps (GAP). It has no wrong step.
- All of this rests on one sample per model and 12 items, so it is a difficulty probe,
  not a measurement.

## 6. Open problems

1. **Policy.** Must a derivation list the hypotheses it uses, and may it skip stating an
   intermediate result? The answer moves luna-low's right-value-invalid count from 15 to
   26 of 38, and Haiku's probe count from 0 to 6 of 10. The supervisor and the NC expert
   should decide this before any number is reported. My suggestion: report strict and
   lenient side by side.
2. **The H1 claim needs harder items or other evidence.** As section 3 shows, no
   right-value answer so far contains a wrong step. To show "right value, wrong
   reasoning", the benchmark needs items where a wrong step can still reach the right
   value: compensating errors, a loose-but-equal case, or traps like the rule-1 one,
   where an invalid step gives a true value.
3. **Rule 2 (FIFO tandem) should be confirmed by the NC expert.** The grader encodes it
   as the coordinator specified.
4. **Claims are read only for server names.** Flows are found by search. On T3-15 the
   two flows have identical parameters, so a relabelled step is caught as a restated
   fact (E3), not as E1. Prose content is not parsed, so 3 luna-low answers stay
   UNDECIDED.
5. **Refusal reasons are matched by keyword lists.** These are the hypotheses whose
   failure blocks every bound, computed per instance. If no keyword matches, the
   verdict is UNDECIDED, never INVALID.
6. **Error codes are diagnoses, not ground truth.** Detection and location are exact on
   every known-truth set. The codes agree with the seeded labels in 40/40 prototype
   mutants and 109/122 theorem swaps.
7. **Scope.** Seven theorems, token buckets, rate-latency curves, feed-forward paths.
   The closure grows quickly with flows that share several servers; P05 has about 4,000
   facts. Larger networks would need pruning, and PMOO or TFA would need new
   enumerators.
8. **No human comparison yet.** The 25 blind labels in `proto/human_labels/labels.csv`
   are still empty. Grader-vs-human agreement is the next validation step.
9. **The reference is "tightest with the listed theorems".** For the SFA items it is not
   the true worst case, which is why below-reference values are not called unsound
   there.

## 7. Reproduce

```sh
python3 study/grader/instances.py     # 48 instances, every text re-rendered identically
python3 -m unittest discover -s study/grader/tests
python3 study/grader/gold.py          # section 2.3 table   -> private/gold_results.json
python3 study/grader/regrade.py       # sections 3-4        -> private/regrade.jsonl, private/disagreements.md
python3 study/grader/probe.py         # section 5           -> private/probe_grades.json
```

Everything ran on the Mac (the second machine, art, was not reachable). It needs only
the Python standard library, and nothing is written outside `study/grader/`.
