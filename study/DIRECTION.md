# Thesis direction

**13 December 2026 (revised after the Neon and Astra reviews) · Read this first.**

## The thesis in one sentence

> **A Senior SWE-Bench for network calculus:** when an LLM gives the right NC bound, how often is its derivation wrong, and can a grader be trusted to tell?

**Why this fits Dr. Debnath.** Her TSNBench asks whether an LLM gets the *worst-case delay number* right. At the 27 November meeting she raised "not only the WCD value". This thesis is that next step: it checks the reasoning behind the number. Senior SWE-Bench gives the evaluation method; network calculus theorems decide what is correct.

## What Senior SWE-Bench is, in five lines

Snorkel's benchmark (100 tasks, half kept private) tests AI agents as senior engineers rather than junior ones.

1. **Two task types.** *Design-and-Build* turns a short brief into a feature. *Investigate-and-Fix* finds and fixes a reported bug.
2. **Grading is behavioural.** Expert-written tests check what the code does, not how it is written. For Design-and-Build, a *validation agent* also writes tests adapted to each submission from a hidden expert recipe.
3. **The grader is tested before the models.** Each task runs 3 times on the known-good solution (all 3 must pass) and 3 times on an empty submission (all 3 must fail). Otherwise the task is thrown out.
4. **Judges never decide alone.** An LLM rubric and "taste" panel scores quality, but correctness comes from tests.
5. **Repeated trials.** Every model gets 3 attempts per task. Reported: pass@1 (average), pass@3 (solved at least once) and pass^3 (solved every time).

## What transfers to network calculus

Two reviewers looked at this independently (Gemini 4 Neon, GPT-6.3 Astra; both files are in `senior_pilot/`). They agree on this table.

| Senior SWE-Bench | Network calculus version | Status |
|---|---|---|
| Design-and-Build | **Derive**: given a network, derive a delay bound by any sound route | ✅ transfers |
| Investigate-and-Fix | **Diagnose and repair**: find the first wrong step in a flawed derivation, say *why* it fails, give a correct derivation | ✅ transfers; must require the reason, not only the step number |
| Behavioural tests | **Step recomputation**: recompute every claimed curve and bound from its stated inputs | ✅ transfers; this is the core of the grader |
| Oracle / no-op check, 3 runs each | Reference proof and a valid alternative must pass; an answer with no steps and the unrepaired draft must fail | ✅ transfers; repeat 3× only where grading is stochastic |
| Pass-to-pass / fail-to-pass | For repairs: correct steps stay correct; the wrong step fails before and passes after | ✅ repair tasks only |
| 3 trials, pass@1 / pass@3 / pass^3 | Same | ✅ transfers; it already showed Luna passing 12/20 items once but 0/20 every time |
| Judge panel from two companies | LLM judges from a different family than the tested model, calibrated on human labels | ✅ transfers, never gating |
| Guided variant of each task | Same task plus the theorem card, to check the task is solvable | ✅ add it; it is missing today |
| Private split | Held-out test scenarios you don't look at while building the grader | ✅ transfers |
| Validation agent | An LLM translating free prose into checkable steps | ⚠️ riskier in maths: it can silently fill a gap. Optional, not part of version 1 |
| Short briefs with unstated requirements | — | ❌ in maths a hidden assumption (FIFO, strict service) changes what is true. State all assumptions |
| Taste judge, patch size | — | ❌ proof validity is not taste. At most a separate clarity score |

## What we measure

| RQ | Question | Main number |
|---|---|---|
| **RQ1** | Can the grader be trusted? | False accepts among expert-invalid proofs, false rejects among expert-valid proofs, and abstentions, on **fresh** answers it was not tuned on |
| **RQ2** *(main)* | Among correct final values, how many derivations are invalid? | Counts for: no steps, empty stub, real mathematical error, valid, valid but loose, unresolved. With N correct values, I confirmed invalid and U unresolved, report the range I/N to (I+U)/N |
| **RQ3** | Can models find and repair the error? | Step found, reason given, repair valid, scored separately |

Keep "no reasoning" and "wrong reasoning" in separate columns. In the prototype most of the gap was empty or one-line answers, not subtle errors.

---

## The plan, in order

Each step has a finish line. Don't start the next step until you reach it.

### 1. Protect your work · today
All of `NCProofs/NC/`, `proto/` and `study/` exist only on this laptop.
**Decide first:** the answer keys (`proto/private_refs_DO_NOT_SHOW_MODELS/`) and the textbook copies (`study/sources/lbt/`) should not go into a repository others might see. Either add them to `.gitignore` and back them up separately, or keep the repository strictly private.
**Done when:** the branch is pushed and the keys are stored where you decided.

### 2. Prepare for her answer · this week, about 5 hours
You have already asked whether Senior SWE-Bench is a good reference.
1. Label the 25 blind answers in [`proto/human_labels/sheet.md`](../proto/human_labels/sheet.md) into `labels.csv` and time each one. Don't open `results/` or `judges/` first. The timing tells you what expert labelling will cost; the labels calibrate the rubric. They will **not** be used to measure the new grader.
2. Learn to explain the 7 ms example from [the lesson](senior_pilot/lesson.html) without notes.
3. Read [the meeting brief](MEETING_BRIEF.md). It is the one page to send or show her.

**Done when:** labels are filled, and you can explain the table above and the 7 ms example in your own words.

### 3. Get seven decisions in the meeting
| # | Decision | Suggested answer |
|---|---|---|
| D1 | Senior SWE-Bench framing (derive and repair tasks, grader tested first) | Yes |
| D2 | Rubric questions Q1–Q8 in [`phase0/GATE.md`](phase0/GATE.md) | Q1 (a), Q2 (a), Q3 (a), Q4 as revised, Q5 (i) with an "unnamed theorem" flag, Q6 (a), Q7 and Q8 accept. Note: the pilot currently treats Q1 as (b); align it after her decision |
| D3 | Task format | **Concrete numbers, checked step by step**, as in TSNBench. Reusable-formula tasks like the pilot only as a small side tier |
| D4 | Scope | Two-server tandem as the anchor, plus **one** harder family first: blind multiplexing with cross-traffic, which is exactly where the old checker failed. FIFO and TSN only if time allows |
| D5 | TSN connection | Start with **CQF**: WCD = φ + (SW_num + 1)·T + SW_num·d_sw + d_prop + sync_error (TSNBench v2, Eq. 2 and Appendix E, Eqs. 21–22; checked 13 Dec). Appendix F.5 writes n = hop count − 1; this equals the switch count when a hop is a link (checked 16 Dec), but the paper never defines "hop", so tasks should state the number of switches directly. CBS only for cases where your checker reproduces her reference values exactly. Ask her for the exact CBS equations and solver configuration |
| D6 | Expert labelling | Who, and how many hours. Your 25-item timing gives the cost |
| D7 | Fallback if expert time is short | Expert and you calibrate on 20–30 proofs together; you label the rest blind; the expert audits a sample including every disagreement and unresolved case |

Also tell her plainly: the "86 of 100 CBS cases" figure from 6 December has not been reproduced. Don't build on it yet.
**Done when:** D1–D7 have written answers.

### 4. Design the scenarios and lock away a test set · about 1 week
Before writing any grader code: define the scenario groups (tandem, blind multiplexing, …). For each, write a derive task, a repair task, valid alternatives, loose-but-valid answers and right-number-wrong-reason answers. Move whole groups, with all their variants, into a **held-out set** now, so nothing you tune later has seen them.
Repair tasks: include drafts with no error, and spread the error positions. Today "always answer step 1" solves 2 of 3 pilot repairs.
**Done when:** scenario list and held-out set are frozen.

### 5. Check difficulty early · a few days
Run one attempt per task on a few models from different companies, including an open-weight model, with and without the guided variant. The prototype's strong models scored 100%, so they told us nothing.
**Done when:** the tasks separate strong from weak models and the guided variant shows every task is solvable.

### 6. Build grader version 1 · about 2–3 weeks
Recompute every step from its cited inputs using the exact engine (`proto/engine/nc.py` or similar), not by matching against a list of allowed answers. The pilot's linear-formula checker cannot represent blind-multiplexing latency (RT + b꜀)/(R − r꜀). Require structured JSON answers; send prose to review instead of making an LLM translator mandatory.
**Done when:** on the development scenarios it accepts every reference and alternative, rejects every planted error (including coincidences), and abstains on unreadable input. That is a regression check, not yet RQ1.

### 7. Run the study, then measure the grader on it · remaining time
Freeze prompts, model settings and grader version. Run 3 fresh attempts per held-out task, then:
1. Humans (you plus expert, per D6/D7) label a blind sample of these **new** answers.
2. Compare with the grader: that table is **RQ1**.
3. Only then report RQ2 and RQ3, with pass@1, pass@3 and pass^3.

Sample size matters: even 0 false accepts on 25 invalid proofs only shows the false-accept rate is below about 11% (95%). Plan for enough *invalid* cases, not just enough answers.
**Done when:** every thesis number comes from one frozen run you can reproduce with one command.

---

## Don't

- Don't present prototype or pilot numbers as results; they are development evidence.
- Don't tune the grader on the held-out set, and don't measure RQ1 on answers the grader was tuned on.
- Don't treat agreement between LLM judges as accuracy.
- Don't cite the 86/100 CBS figure or the Opus 6/6 run as findings.
- Don't hide assumptions to make tasks "realistic".

## What the two reviews found in the pilot (fixed on 13 December)

Six checker defects, all reproduced and now covered by tests: coincidental rate rules (`R1−R2` equals 5 on task A), a negative divisor, slack hidden by a zero latency (Neon); a comment hiding a false claim, a rounded JSON number, and free text in an unused field (Astra). The step-guess weakness in repairs is a design issue for step 4. Details: [Neon review](senior_pilot/review_neon_2026-12-13.md), [Astra review](senior_pilot/review_astra_2026-12-13.md).

## Where things are

| Need | File |
|---|---|
| One page for Dr. Debnath | [MEETING_BRIEF.md](MEETING_BRIEF.md) |
| Understand the math and the pilot | [senior_pilot/README.md](senior_pilot/README.md) |
| Evidence and limits | [senior_pilot/STUDY.md](senior_pilot/STUDY.md) |
| Old prototype and its lessons | [../proto/REPORT.md](../proto/REPORT.md) |
| Open rubric decisions | [phase0/GATE.md](phase0/GATE.md) |
