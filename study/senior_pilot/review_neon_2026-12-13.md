# Independent Review: Senior SWE-Bench Adaptation, Pilot Checker, Lean Companion, and Thesis Direction

*Reviewer: Gemini 4 Neon · 13 December 2026*  
*Scope: Read-only audit of [proto/REPORT.md](/Users/aditya/orca/workspaces/Thesis/lean/proto/REPORT.md), [study/phase0/GATE.md](/Users/aditya/orca/workspaces/Thesis/lean/study/phase0/GATE.md), [study/phase0/RUBRIC.md](/Users/aditya/orca/workspaces/Thesis/lean/study/phase0/RUBRIC.md), [study/DIRECTION.md](/Users/aditya/orca/workspaces/Thesis/lean/study/DIRECTION.md), [NCProofs/NC/Core.lean](/Users/aditya/orca/workspaces/Thesis/lean/NCProofs/NC/Core.lean), and [study/senior_pilot/](/Users/aditya/orca/workspaces/Thesis/lean/study/senior_pilot/README.md), cross-checked against Snorkel AI's two Senior SWE-Bench articles (`2026-06-16-how-it-works` and `2026-07-30-refresh`).*

---

## Executive Verdict

The overall thesis question—separating *final NC bound accuracy* from *derivation soundness* and validating the grader before measuring solvers—is strong, well-motivated, and sharply supported by the earlier prototype's failure modes. However, the Senior SWE-Bench analogy is currently being stretched past where it actually helps:

1. **Keep** Senior SWE-Bench's *evaluation hygiene* (oracle/no-op grader controls, multi-trial `pass@1`/`pass@3`/`pass^3`, cross-family judge panels, guided solvability probes, Derive + Diagnose-and-Repair tasks). **Drop** its *software-engineering specifics* (under-specified specs, "taste" as a proxy for soundness, and treating a few parameter perturbations as behavioral verification).
2. **`check.py` has two real acceptance/classification defects** (a loose general `shift` bound gets `VALID` and `solved=True` on Task C where `T1=0`; fixed-rate scalar evaluation lets wrong coincidental rate formulas like `R1-R2`, `r+r`, and negative divisors `L-b/(R2-R1)` earn `VALID` and `solved=True`), plus several inconsistent `UNDECIDED` abstentions on valid rewrites (`(r/R2)*T1`) and multiplicative unit errors (`b*R1`, `T1/R1`).
3. **`Tandem.lean`'s `seven_fails` IS a genuine counterexample** under `Core.lean` (independently verified `PASS` with standard axioms only), and in fact satisfies even left-continuity and strict service curves—but `Core.lean` omits a formal virtual-delay definition, left-continuity, and strict service curves, creating real modelling gaps for future L3 tasks.
4. **`DIRECTION.md` has a scheduling inversion and a scope trap:** it plans to compute the RQ1 grader-accuracy table in Step 5 *before* Step 6–7 generate new model outputs to label, underestimates the architectural jump from fixed-rate linear forms to blind-multiplexing/FIFO/CBS step recomputation, and hinges the entire timeline on ~150 unnamed NC-expert labels with no fallback protocol.

---

## 1. Senior SWE-Bench Mechanisms: What Transfers to an NC Proof Benchmark, and What Does Not

| Senior SWE-Bench mechanism | Transfers? | Concrete NC equivalent | Why / boundary condition |
|---|---|---|---|
| **Design-and-Build vs. Investigate-and-Fix** | **Yes** | **Derive** (free choice of sound route) vs. **Diagnose-and-Repair** (locate first wrong step in a flawed derivation + produce complete corrected proof) | Prevents lucky step-number guesses on find-the-error items. Note the difference: SWE investigation is *runtime* debugging; NC auditing is *logical/static* (checking hypotheses, curve algebra, or building counterexamples). |
| **Oracle & no-op controls** (`pass^3 = 1` on oracle, `pass^3 = 0` on no-op) + **multi-agent dev trajectory audits** | **Yes (highest-value import)** | Run grader (and any stochastic adapter) 3× on reference + valid-alternative proofs and 3× on bad controls (answer-only, unchanged drafts, right-value-wrong-proof coincidences, hypothesis violations) before admitting tasks; audit real model outputs before freezing grader | Directly addresses `proto/REPORT.md`'s main lesson (11 checker fixes found only by reading real output). Note: repeating a *deterministic* checker 3× adds zero evidence; the 3× gate applies only to stochastic adapters/judges. |
| **Repeated trials (`pass@1`, `pass@3`, `pass^3`) + effort/cost Pareto curves** *(July 30 refresh)* | **Yes** | 3 independent API trials per model/item reporting `pass@1` (mean), `pass@3` (coverage), `pass^3` (consistency) for both value and valid proof | Already proved its worth in `STUDY.md`: Luna had 12/20 items pass old L2 at least once (`pass@3`) but **0/20** across all 3 trials (`pass^3`). Must use independent API calls, not batched agent sessions. |
| **Judge panel** *(July 30 refresh: Sonnet + GPT averaged)* + **human-expert calibration** | **Yes** | Cross-family LLM judge panel (excluding the evaluated model's own family where possible) calibrated against human NC-expert labels on `RUBRIC.md` for prose, refusals, and `UNDECIDED` escalations | Directly strengthens L4. Agreement between judges still cannot replace human gold accuracy. |
| **Guided variants** (solvability sanity check) | **Yes (currently missing!)** | A guided variant of hard tasks (naming the theorem family or flagging cross-traffic burst propagation without giving algebra) run during dev QC | Distinguishes genuine NC reasoning failure from ambiguous prompts or hidden modelling conventions. Not yet in `senior_pilot` or `DIRECTION.md`—should be added. |
| **Public / private split (50/50)** + canary | **Yes** | Public dev/practice split + frozen, unseen held-out test split; private references/keys excluded from git | Standard contamination/overfitting hygiene. |
| **Adaptive validation agent** (LLM writes tests adapted to patch + judge review + 1 revision + discard) | **Partially — much riskier in NC** | LLM prose-to-IR transcription adapter with verbatim source spans (`TRANSLATION.md`) + fidelity judge + abstention (`UNDECIDED`) | **Crucial asymmetry:** In SWE, the validation agent writes *black-box tests against the solver's runnable code*. In NC, prose is not executable—the adapter *synthesizes the formal object being checked*. A subtle silent repair by the adapter invalidates the measurement. Needs empirical false-accept/false-reject validation on real flawed prose, not 5 synthetic sentences. |
| **Testing behavior (not implementation details) + parameterized test cases** | **Partially — breaks if used as proof verification** | Semantic step verification (checking derived curve/bound equivalence regardless of route or variable order) + symbolic/exact step recomputation | Parameter perturbations (`T2+1`, `double_b`) are great *counterexample/teaching* tools, **not** proof verification (`test_pilot.py:27-36` proves a wrong formula passes all 4 points). Moreover, on *instance-level numeric tasks* (like TSNBench WCD), you cannot vary parameters at all—you must recompute each step's curve/bound from its cited inputs on that instance. |
| **Pass-to-pass vs. Fail-to-pass tests** | **Weakly (Repair only)** | On Repair tasks: *fail-to-pass* = step checker fails on unchanged draft and passes on repair; *pass-to-pass* = preserving already-valid prefix steps (or value *only* when the draft had a right value, as in Task D—not E or F) | No equivalent on Derive tasks (there is no pre-patch codebase). |
| **Under-specified instructions & unstated load-bearing requirements** | **No** | **No equivalent for mathematical hypotheses** (only proof *route* and *format* should stay open) | In SWE, codebase conventions are discoverable in the repo. In NC, omitting strictness, FIFO, causality, or left-continuity changes whether a theorem is true or false. `README.md:73` correctly rejects this part. |
| **Taste judge** (relative quality, codebase practice alignment, patch bloat) | **No** | **No equivalent for proof soundness**; only a weak, secondary analogue for exposition/documentation hygiene (D1 undocumented hypotheses, clarity) | **Do not equate "basic vs. tasteful" with "value vs. proof".** Proof validity is binary mathematical soundness, not comparative aesthetic taste. Patch bloat (SLOC ratio) has no valid NC equivalent (a longer per-hop or explicit-algebra derivation is not "bloat"). |
| **Real-world PR sourcing, Docker repo sandboxes, `allow_internet=true` + reward-hacking filtering** | **No** | Closest topology analogue is drawing scenarios from TSNBench / published industrial networks rather than toy chains; solvers should run **offline** (or separately score tool-assisted vs. closed-book) | Allowing internet/code execution in a closed-book proof benchmark creates trivial solver bypasses (calling `panco`/Nancy). |

---

## 2. Mathematical Soundness Audit of `check.py`

**Fragment stated in [INSTRUCTIONS.md](/Users/aditya/orca/workspaces/Thesis/lean/study/senior_pilot/INSTRUCTIONS.md) and [check.py](/Users/aditya/orca/workspaces/Thesis/lean/study/senior_pilot/check.py):** Single token-bucket flow $\gamma_{r,b}$ through two causal rate-latency servers $\beta_{R_1,T_1}, \beta_{R_2,T_2}$ with fixed rates $0 < r < \min(R_1, R_2)$ and independently varying $b > 0$, $T_1 \ge 0$, $T_2 \ge 0$; routes `(concat, delay)`, `(concat, shift)`, `(output, sum_hops)`.

**Core mathematical check:** For homogeneous linear forms $\Delta(b, T_1, T_2) = \delta_b b + \delta_1 T_1 + \delta_2 T_2$, requiring $\delta_b, \delta_1, \delta_2 \ge 0$ (`check.py:122-127`) IS necessary and sufficient for $\Delta \ge 0$ on all $(b, T_1, T_2) \in \mathbb{R}_{>0} \times \mathbb{R}_{\ge 0}^2$. Likewise, for $r < C$ and $b > 0$, $C(d - L) \ge b$ IS necessary and sufficient for $d$ to be a valid horizontal shift ($\forall t \ge 0, \gamma_{r,b}(t) \le \beta_{C,L}(t + d)$), and virtual delay IS subadditive across two causal tandem servers ($d_{\text{e2e}} \le d_1 + d_2$) without requiring FIFO or strictness.

**However, `check.py` has concrete soundness/classification defects and abstention inconsistencies** (all verified directly by running `grade()` on `TASKS` via `python3 -B`):

### A. Inputs WRONGLY ACCEPTED (or misclassified as `VALID` and `solved=True`)

1. **Loose general `shift` bound graded `VALID` and `solved=True` when a latency is 0 ([check.py:159-160](/Users/aditya/orca/workspaces/Thesis/lean/study/senior_pilot/check.py#L159-L160), [check.py:219-223](/Users/aditya/orca/workspaces/Thesis/lean/study/senior_pilot/check.py#L219-L223)):**
   - **Concrete input on Task C** ([tasks.json:11](/Users/aditya/orca/workspaces/Thesis/lean/study/senior_pilot/tasks.json#L11), where `T1 = "0"`):
     ```json
     {"value_ms": "3/4", "steps": [
       {"rule": "concat", "rate": "min(R1,R2)", "latency": "T1+T2"},
       {"rule": "shift", "bound": "L+b/C+T1+T1+T1"}
     ]}
     ```
   - **Observed verdict:** `status="VALID"`, `solved=True`, `value_matches=True`.
   - **Why it fails:** `compare(..., upper=True)` accepts any positive `+ k*T1` surplus as a valid shift, and `grade()` decides `VALID` vs. `VALID_LOOSE` (and `solved`) purely by `value == ref` at the displayed instance (`check.py:222-223`). Because `T1 = 0` on Task C, `+3*T1` vanishes at the displayed point even though the general rule $4 T_1 + T_2 + b/C$ is strictly loose for every $T_1 > 0$ (e.g., at variant `T1+1` it gives `19/4` vs. optimal `7/4`).
   - **Fix:** Check symbolic optimality (`delta.coeffs == (0, 0, 0)` against `T1 + T2 + b/min(R1, R2)`) for `VALID` and `solved`, reserving `VALID_LOOSE` for any valid `shift` with at least one strictly positive surplus coefficient.

2. **Wrong/coincidental rate formulas and negative-rate divisors graded `VALID` and `solved=True` ([check.py:69-70](/Users/aditya/orca/workspaces/Thesis/lean/study/senior_pilot/check.py#L69-L70), [check.py:78-81](/Users/aditya/orca/workspaces/Thesis/lean/study/senior_pilot/check.py#L78-L81), [check.py:92-96](/Users/aditya/orca/workspaces/Thesis/lean/study/senior_pilot/check.py#L92-L96), [check.py:146-147](/Users/aditya/orca/workspaces/Thesis/lean/study/senior_pilot/check.py#L146-L147)):**
   - Because `rates()` binds `r, R1, R2` to concrete `Fraction` scalars and `expression()` allows arbitrary `Q ± Q`, any wrong rate expression that happens to equal `min(R1, R2)` at the task's numbers passes:
     - **Task A & D** (`R1=10, R2=5`) and **Task C** (`R1=12, R2=6`): `"rate": "R1-R2"` (confusing concatenation with blind-multiplexing subtraction!) → **`VALID`, `solved=True`**.
     - **Task B** (`r=2, R1=4, R2=12`) and **Task C** (`r=3, R1=12, R2=6`): `"rate": "r+r"` → **`VALID`, `solved=True`**.
     - **Task A & D:** `"bound": "L-b/(R2-R1)"` divides by a **negative rate** (`R2 - R1 = -5`; `check.py:79` only checks `y != 0`, not `y > 0`) and cancels the minus sign → **`VALID`, `solved=True`**.
     - **Any task with `R1 == R2`** (e.g., half the grid in [test_pilot.py:79](/Users/aditya/orca/workspaces/Thesis/lean/study/senior_pilot/test_pilot.py#L79)): `"rate": "max(R1,R2)"` → **`VALID`, `solved=True`**.
   - *Nuance:* Under `INSTRUCTIONS.md:3`'s fixed-rates wording (`"The rates stay fixed"`), `10 - 5 = 5` is numerically true at those fixed constants (and [examples/repair.json:5](/Users/aditya/orca/workspaces/Thesis/lean/study/senior_pilot/examples/repair.json#L5) relies on fixed rates by writing `"rate": "R2"`). Still, accepting `R1-R2`, `r+r`, and negative divisors defeats the pilot's stated goal of catching coincidental mathematical errors.

### B. Inputs WRONGLY REJECTED or Inconsistently Routed to `UNDECIDED`

No valid submission strictly conforming to `INSTRUCTIONS.md`'s narrow grammar was found to be wrongly marked `INVALID` (apart from decimal approximations on non-terminating fractions like Task B's per-hop `43/12`, which `INSTRUCTIONS.md:9` explicitly forbids via "Use exact arithmetic", and weakened final values, which `check.py:219-220` intentionally marks `INVALID`—note that this **contradicts** `DIRECTION.md:56`'s proposed Q1(a) `VALID-LOOSE`!). However, `check.py` has several avoidable `UNDECIDED` failures:

1. **Standard valid algebraic rewrite of `sum_hops` abstains as `UNDECIDED` ([check.py:78-82](/Users/aditya/orca/workspaces/Thesis/lean/study/senior_pilot/check.py#L78-L82)):**
   - `"second": "T2+b/R2+(r/R2)*T1"` (mathematically identical to `"T2+b/R2+r*T1/R2"`, which passes) fails at `r/R2` because `ast.Div` requires `isinstance(x, Form)` and rejects dimensionless rate ratios `Q / Q` → **`UNDECIDED`**.
   - Similarly, `"bound": "first+second"` in `sum_hops` ([check.py:167-172](/Users/aditya/orca/workspaces/Thesis/lean/study/senior_pilot/check.py#L167-L172)) fails with `unknown symbol first` → **`UNDECIDED`** because `first` and `second` are not bound in `env`.
   - Dimensionless numeric coefficients (`2*T1`, `0`) and unary minus (`-T1+T1+L+b/C`) are unhandled (`ast.Constant`, `ast.UnaryOp` absent in [check.py:52-82](/Users/aditya/orca/workspaces/Thesis/lean/study/senior_pilot/check.py#L52-L82)) → **`UNDECIDED`** (even `test_pilot.py:32` had to write `T1+T1+T1` instead of `3*T1`).
2. **Obvious unit errors (E8) abstain as `UNDECIDED` instead of failing as `INVALID` ([check.py:73-82](/Users/aditya/orca/workspaces/Thesis/lean/study/senior_pilot/check.py#L73-L82)):**
   - `"bound": "L+b*R1"` (`kbit × kbit/ms`) and `"bound": "T1/R1+T2+b/C"` (`ms / (kbit/ms)`) fall through to `raise Review("expression outside the linear fragment")` → **`UNDECIDED`**, whereas additive unit errors (`T1+b`, `b+C`, lines 41 & 71) raise `Incorrect` → **`INVALID`**. Unit-checking should treat multiplicative/divisive dimension mismatches consistently as `INVALID`.
3. **Minor dead code / scope mismatch ([check.py:94](/Users/aditya/orca/workspaces/Thesis/lean/study/senior_pilot/check.py#L94), [check.py:158](/Users/aditya/orca/workspaces/Thesis/lean/study/senior_pilot/check.py#L158)):**
   - Line 158 (`require(r <= c, ...)`) is unreachable because line 94 already enforces `0 < r < min(a, b)` and line 147 enforces `c == min(a, b)`.
   - Line 94 rejects boundary stability $r = \min(R_1, R_2)$ and line 101 rejects $b = 0$ as `UNDECIDED`; this matches `INSTRUCTIONS.md:5`, but differs from `RUBRIC.md:29` ($r \le R$, $b \ge 0$ allowed).

---

## 3. Audit of `Tandem.lean`'s `seven_fails` Against `NCProofs/NC/Core.lean`

**Independent verification:** Running `scripts/check.sh study/senior_pilot/Tandem.lean TandemPilot.delay_bound TandemPilot.seven_fails` exited `0` with `PASS` and axioms `[propext, Classical.choice, Quot.sound]`.

**Is `seven_fails` a genuine counterexample?** **Yes.** The witness curves ([Tandem.lean:41-43](/Users/aditya/orca/workspaces/Thesis/lean/study/senior_pilot/Tandem.lean#L41-L43)):
$$A(t) = 20 \cdot \mathbf{1}_{t > 0}, \qquad M(t) = \min(20,\; 10\max(t - 1, 0)), \qquad D(t) = \min(20,\; 5\max(t - 4, 0))$$
are physically realizable and do **not** exploit any loophole in `Core.lean`:
- All three vanish on $(-\infty, 0]$, are monotone, and are **left-continuous** everywhere ($A$ is left-continuous at $0$ since $A(0)=0$ and $A(t)=20$ for $t>0$; $M$ and $D$ are globally continuous).
- Causality (`D t ≤ M t ≤ A t`, line 35) and eventual delivery (`t ≥ 8 → A t = M t = D t = 20`, line 36) are proved explicitly.
- Because `Core.lean`'s attained-infimum `HasServiceCurve` ([Core.lean:31-32](/Users/aditya/orca/workspaces/Thesis/lean/NCProofs/NC/Core.lean#L31-L32)) is *stronger* than standard LBT min-plus convolution $D \ge A \otimes \beta$, proving `HasServiceCurve` makes the counterexample strictly stronger. Hand verification confirms the witness even satisfies **strict** service curves $\beta_{10,1}$ on server 1 (backlogged on $(0, 3)$) and $\beta_{5,3}$ on server 2 (backlogged on $(1, 8)$).

**Concrete modelling gaps in `Core.lean` / `Tandem.lean` to close before scaling L3:**

1. **Virtual delay $d(t)$ is never defined in `Core.lean` ([Core.lean:15](/Users/aditya/orca/workspaces/Thesis/lean/NCProofs/NC/Core.lean#L15), [Tandem.lean:40](/Users/aditya/orca/workspaces/Thesis/lean/study/senior_pilot/Tandem.lean#L40)):**
   - `seven_fails` proves `D (1/2 + 7) < A (1/2)`. Under left-continuity alone, `D (t + 7) < A t` does **not** imply $d(t) = \inf\{\tau \ge 0 : A(t) \le D(t + \tau)\} > 7$ (a right-discontinuous jump in $D$ immediately after $t + 7$ would still yield $d(t) = 7$). Because $D$ here is continuous, $d(1/2) = 7.5 > 7$ truly holds, but Lean never proves `7 < vDelay A D (1/2)` (or even `∃ ε > 0, D (1/2 + 7 + ε) < A (1/2)`).
2. **`IsCumulative` ([Core.lean:23-24](/Users/aditya/orca/workspaces/Thesis/lean/NCProofs/NC/Core.lean#L23-L24)) omits left-continuity and `∀ t ≤ 0, A t = 0`:**
   - `A 0 = 0 ∧ Monotone A` allows $A(t) < 0$ for $t < 0$ and arbitrary non-left-continuous step functions. `seven_fails` does not exploit this, but LLM-generated L3 refutations *could*.
3. **`HasServiceCurve` ([Core.lean:31-32](/Users/aditya/orca/workspaces/Thesis/lean/NCProofs/NC/Core.lean#L31-L32)) bakes in attained-infimum and omits causality & strictness:**
   - For `delay_bound` ([Tandem.lean:13-29](/Users/aditya/orca/workspaces/Thesis/lean/study/senior_pilot/Tandem.lean#L13-L29)), attained-infimum is a *stronger premise* than LBT's `sInf` definition (bridgeable via lower semicontinuity once `IsCumulative` includes left-continuity, but currently unproved). `Core.lean` also lacks `HasStrictServiceCurve`, blocking blind multiplexing and CBS in L3.
4. **Hardcoded parameters and non-tightness:** `delay_bound` quantifies only over `L ≥ 0` (fixing `b=20, r=2, R1=10, T1=1, R2=5`), and `seven_fails` refutes 7 ms at `L = 3` (achieving $d(0.5) = 7.5$) rather than proving tightness of 8 ms (which requires $t \to 0^+$). Both `README.md:41` and `STUDY.md:79` scope this reasonably, though it is worth keeping explicit.

---

## 4. Connecting to Dr. Debnath's TSNBench (CBS/CQF) Without Unvalidated Ground Truth

*(Note: TSNBench `arXiv 2605.09481` itself was NOT CHECKED per review constraints; recommendations rely on the prompt context and [study/status/status.html](/Users/aditya/orca/workspaces/Thesis/lean/study/status/status.html).)*

The core hazard is that **CBS has multiple distinct, non-equivalent NC service-curve formulations in the literature** (e.g., De Azua & Boyer RTNS 2014 vs. Zhao et al. IEEE TIE 2021 vs. basic IEEE 802.1Qav rate-latency approximations, with differing treatments of higher-priority shaping curves $\sigma$, credit bounds, and non-preemptive lower-priority max frame size $L_{\max}^{\text{BE}}$). Treating an opaque TSNBench solver output as ground truth when the underlying theorem variant is unconfirmed risks repeating the unreproduced "86/100" mismatch.

**Recommended 3-layer bridge to TSN without unvalidated ground truth:**

1. **Freeze explicit theorem cards for a self-verifying TSN tier (Tier 5):**
   - **CQF (IEEE 802.1Qch):** Start here! For $H$ hops with cycle time $T_{\text{cyc}}$ and per-cycle queue capacity constraint $\sum L_i \le C \cdot T_{\text{cyc}}$, CQF worst-case delay has a clean, self-verifiable analytic envelope (between $(H-1)T_{\text{cyc}}$ and $(H+1)T_{\text{cyc}}$ depending on ingress gate phase, plus propagation/processing delay). It requires **no proprietary solver**, yet naturally produces rich "right value, wrong proof" and E2/E11 errors (off-by-one cycle count, ignoring ingress phase alignment, omitting the queue-capacity/schedulability check).
   - **Single-port / 2-hop CBS:** Pin **one** published CBS theorem verbatim in the prompt's theorem card (ideally the exact one Dr. Debnath's group uses; otherwise Zhao et al. TIE 2021 as implemented in `panco`). Cross-verify your exact-rational Python step-recomputation against `panco`'s CBS module on 100% of generated items (and reject any item where the two disagree).
2. **Use TSNBench topologies only under a strict reconciliation gate:**
   - Ask Dr. Debnath in the meeting for the exact CBS/CQF equations behind TSNBench's solver.
   - **If** your independent exact-rational step checker reproduces 100% of a calibration slice (say 15–20 TSNBench scenarios) from those explicit equations, include a TSNBench-aligned subset and measure how often LLMs that pass TSNBench's WCD value check actually fail proof validity. That makes the thesis a direct, high-impact follow-up to her paper!
   - **If not** (or if TSNBench's solver uses complex multi-hop LP/optimization steps without closed-form proofs), keep CBS/CQF strictly to the self-verified textbook-card tier above, and frame full multi-switch TSNBench solver alignment as future work.
3. **Grade soundness against the stated theorem card, not an opaque solver:**
   - Even on TSN topologies, a valid-loose bound derived from the stated theorem card must be scored `VALID_LOOSE` rather than wrong simply because an external LP solver gets a tighter number.

---

## 5. Three Biggest Risks in `study/DIRECTION.md` and Concrete Changes

### Risk 1: Architectural Leap in Step 5 + Logical Ordering Inversion of RQ1 ([DIRECTION.md:65-72](/Users/aditya/orca/workspaces/Thesis/lean/study/DIRECTION.md#L65-L72))
- **The problem:** Step 5 budgets "about 2 weeks" to extend `check.py` (fixed-rate linear forms in `(b, T1, T2)`) to tandem, blind multiplexing, FIFO, and possibly CBS, *and* expects to produce the **final RQ1 false-accept/false-reject table** against human labels at the end of Step 5—*before* Step 6 builds the new tasks and Step 7 generates natural model outputs!
- **Why it breaks:**
  1. `check.py`'s linear-form algebra **cannot** represent blind multiplexing's nonlinear residual latency $(RT + b_c)/(R - r_c)$, cross-traffic burst propagation across hops, or piecewise-linear CBS curves. You need a different architecture: **exact rational curve/step recomputation from cited inputs** (like an upgraded `proto/engine/nc.py` or SymPy/Nancy), not a patched `check.py`.
  2. Measuring RQ1 only on the 25 legacy prototype answers (which used the old schema and old items) does not validate Grader v1 on the actual thesis benchmark.
  3. Committing casually to a Senior SWE-Bench LLM translator ([DIRECTION.md:24](/Users/aditya/orca/workspaces/Thesis/lean/study/DIRECTION.md#L24)) adds an entire second validation problem that can easily consume the thesis.

### Risk 2: Unnamed-Expert Bottleneck (~150 Proofs) and Misaligned Supervisor Outreach ([DIRECTION.md:37-63](/Users/aditya/orca/workspaces/Thesis/lean/study/DIRECTION.md#L37-L63))
- **The problem:** Steps 4, 5, and 6 all block on an unnamed NC expert approving `RUBRIC.md`, labelling ~150 derivations (~25–38 hours at 10–15 min/proof!), and signing off on all new items—with **zero fallback plan** if only 3–5 expert hours are available. Meanwhile, Step 2 sends [SUPERVISOR.md](/Users/aditya/orca/workspaces/Thesis/lean/study/senior_pilot/SUPERVISOR.md), which mentions only "a few paired examples" and omits the prototype, the 8 rubric decisions, and the unreproduced CBS 86/100 figure; and Step 1 commits `study/` (which contains full extracted text of Le Boudec & Thiran in `study/sources/lbt/text/`) despite line 89 warning not to publish book text copies.

### Risk 3: Unresolved Split Between "Instance-Level" and "Symbolic-Rule" Tasks + Ceiling Collapse on Strong Models ([DIRECTION.md:19-21](/Users/aditya/orca/workspaces/Thesis/lean/study/DIRECTION.md#L19-L21), [DIRECTION.md:50-63](/Users/aditya/orca/workspaces/Thesis/lean/study/DIRECTION.md#L50-L63))
- **The problem:** `senior_pilot` silently switched from instance-level numeric NC derivations (`proto`, TSNBench) to reusable symbolic formulas—yet D1–D5 never even lists this choice! Symbolic closed forms do not scale cleanly to multi-hop SFA/FIFO/CBS, whereas instance-level T1–T4 already suffered 100%/100% ceiling collapse for `sol-medium` and `astra-high` in `proto/REPORT.md`. Without an early difficulty/ceiling gate across target model families, Step 6 risks freezing a task set that is either uncheckable symbolically or saturated by strong models.

### Recommended Changes to `DIRECTION.md` (Order and Content)
1. **Step 1 (Protect work):** Add `.gitignore` rules for `study/sources/lbt/` and `proto/private_refs_DO_NOT_SHOW_MODELS/` *before* committing, even to a private repo.
2. **Swap/link Steps 2 & 3:** Complete the 25 blind labels (with timing per proof!) *before* finalizing the meeting agenda—or send a short scheduling note today and bring a 1-page pre-read covering D1–D7 (including the 25-item timing data and honest CBS status).
3. **Add two decisions to Step 4:**
   - **D6 (Task contract):** Make **instance-level exact step recomputation** the primary benchmark contract (scales to blind multiplexing, FIFO, CQF, CBS, and TSNBench), keeping symbolic/perturbation tasks as a small dedicated sub-tier where closed forms exist. Also resolve the conflict between `DIRECTION.md:56` (Q1(a) `VALID-LOOSE`) and `check.py:219-220` (Q1(b) `INVALID`).
   - **D7 (Human-labelling fallback):** Pre-agree a realistic fallback if 150 expert hours aren't available: e.g., expert + student calibrate on 20–30 proofs ($\kappa \ge 0.8$), student blindly labels 100–120 items, and expert audits a stratified 30–40 item subset (including all disagreements and `UNDECIDED`s).
4. **Split Step 5 and fix the RQ1 ordering:**
   - **Step 5a (Rubric v1.0 + Difficulty/Ceiling Probe):** Build a small dev set across the agreed harder tiers (multi-hop cross-traffic propagation, strict vs. non-strict traps, FIFO aggregate vs. residual, blind false claims, CQF/CBS) and run a 1-trial ceiling probe on strong + open-weight models + guided variants before scaling.
   - **Step 5b (Grader v1 + Deterministic Controls):** Build exact rational step-recomputation from cited inputs (fixing `proto`'s valid-set bug); pass oracle/alternative/mutation controls. Require structured JSON (routing prose to `UNDECIDED` / L4 panel) instead of making a stochastic LLM prose-translator mandatory for v1.
   - **Step 6 (Freeze task set + run frozen 3-trial multi-model evaluation):** Generate the real study outputs.
   - **Step 7 (Human/expert blind labelling on stratified Step-6 outputs → RQ1 + RQ2/RQ3 + writing):** Compute RQ1 grader false-accept/false-reject/coverage on the *actual* study distribution alongside RQ2/RQ3.

---

## 6. Overclaims and Inaccuracies in `README.md` and `STUDY.md`

Both documents are unusually candid about AI involvement and prototype limits, so the list below targets specific statements that overreach what the code and data actually establish:

1. **[README.md:67](/Users/aditya/orca/workspaces/Thesis/lean/study/senior_pilot/README.md#L67) — Factually false for 2 of 3 repair tasks:** Claims pass-to-pass checks *"Preserve a correct printed value across a flawed draft and its repair."* Only Task D's draft produces the correct value (`7 ms`). Task E's draft (`max(R1,R2)`) gives `5/4 ms` (vs. `7/4 ms`), and Task F's draft (`burst = b`) gives `18/5 ms` (vs. `3 ms`).
2. **[README.md:69](/Users/aditya/orca/workspaces/Thesis/lean/study/senior_pilot/README.md#L69) — States an aspiration as a mechanism:** Claims quoted evidence lets different wording be accepted *"without letting the translator silently improve the proof."* As [STUDY.md:87](/Users/aditya/orca/workspaces/Thesis/lean/study/senior_pilot/STUDY.md#L87) admits, the code (`run.py:52`) only checks substring presence, which cannot prevent silent mathematical repair.
3. **[README.md:39](/Users/aditya/orca/workspaces/Thesis/lean/study/senior_pilot/README.md#L39) — Subtle Lean-scope overclaim:** States *"The virtual delay at t exceeds 7 ms"* right before citing `Tandem.lean`. True mathematically for the continuous witness $D$, but `Tandem.lean:40` only proves `D (1/2 + 7) < A (1/2)` and never defines or bounds `vDelay`.
4. **[README.md:71](/Users/aditya/orca/workspaces/Thesis/lean/study/senior_pilot/README.md#L71) & [README.md:108-110](/Users/aditya/orca/workspaces/Thesis/lean/study/senior_pilot/README.md#L108-L110) — Glosses over key limits:** Line 71 maps deterministic Python unit controls onto Senior SWE-Bench's 3× stochastic oracle/no-op gate (whereas the stochastic adapter was run 1× on 5 synthetic examples). Lines 108–110 omit that fixed-rate scalar evaluation allows wrong rate formulas (`R1-R2`, `r+r`, negative divisors) to produce the identical coefficient triple and pass.
5. **[STUDY.md:61](/Users/aditya/orca/workspaces/Thesis/lean/study/senior_pilot/STUDY.md#L61) — Inaccurate on `VALID` / `solved` for loose `shift` bounds:** Claims *"A full solve requires the requested best value, a valid certificate..."* and *"A valid loose proof remains valid."* On Task C (`T1 = 0`), a loose general shift `L+b/C+3*T1` earns `VALID` and `solved=True` instead of `VALID_LOOSE` and `solved=False` (Section 2A above).
6. **[STUDY.md:67](/Users/aditya/orca/workspaces/Thesis/lean/study/senior_pilot/STUDY.md#L67) & [README.md:25](/Users/aditya/orca/workspaces/Thesis/lean/study/senior_pilot/README.md#L25) — Overstates what the `shift` route checks:** Describes `(C*L+b)/C` (`run.py:22`) as an *"alternate shift proof"* / *"second proof"*. In `check.py:156-160`, the `shift` step takes only a single `"bound"` expression and never checks whether the solver actually derived or verified the inequality $b + rt \le C(t + d - L)$ or $r \le C$—it is an algebraic rewrite of `L+b/C` checked by the same inequality test.
7. **[STUDY.md:18](/Users/aditya/orca/workspaces/Thesis/lean/study/senior_pilot/STUDY.md#L18) — Ambiguous phrasing on judge replay:** *"Scoring the stored 324 main and 88 extra answers exactly reproduced the saved 412 rows, statistics and judge tables."* Re-running deterministic scripts over saved outputs cannot reproduce stochastic LLM judge calls—only the summary tables from frozen judge logs. Clarify this phrasing.

---

## Items Marked NOT CHECKED

- **TSNBench (`arXiv 2605.09481`)** — not fetched (outside the two permitted Senior SWE-Bench URLs).
- **Primary textbooks** — Le Boudec & Thiran full PDF and Bouillard–Boyer–Le Corronc were not read directly (only [study/sources/CITATIONS.md](/Users/aditya/orca/workspaces/Thesis/lean/study/sources/CITATIONS.md)).
- **Legacy prototype re-execution (`proto/`)** — did not re-run `gen/generate.py`, `check/score.py`, `gold/gold.py`, `l3/check_l3.py`, `panco`, SymPy, or Z3; did not inspect raw `l1l2.jsonl` rows beyond `audit_legacy.py`'s output or the remote GitHub commit `1dc5b8c01a7844c1ed75bfcf55ffa14758e194ce`.
- **Worked examples & blind sheet** — `study/phase0/examples/W01–W10.md` and `proto/human_labels/sheet.md` were not inspected.
