# Independent Network-Calculus Review of Draft Rubric (v0.1) and W01–W10

*Primary source checked: Le Boudec & Thiran (LBT), `study/sources/lbt/text/page_NNNN.txt` (PDF page = book page + 18), alongside `study/sources/CITATIONS.md` and `study/phase0/RUBRIC.md`.*

---

## Task A: Critique of the Rubric Against the Primary Source

### A.1 Verification of Theorem Statements and Hypothesis Lists (LBT vs. `CITATIONS.md` and `RUBRIC.md`)

1. **Standing model mismatch ("fluid model" vs. general continuous-time model) and causality.**
   - **Fluid model terminology:** `RUBRIC.md` §1 fixes *"Fluid model: cumulative functions $R$ (input) and $R^*$ (output), lossless systems, continuous time $t \ge 0$"*. In LBT §1.1.1 (book pp. 3–4, PDF pp. 21–22), **"fluid model"** specifically means $R(t)$ is a **continuous** function, distinct from the **general continuous-time model** where $R(t)$ is wide-sense increasing and left- or right-continuous (with jumps). A greedy token-bucket source $R(t) = \gamma_{r,b}(t)$ ($b > 0$) has a jump of size $b$ at $t = 0$, so it is **not** continuous; both the left/right-limit remark in `C-DEF-DELAY` (book pp. 5–6, PDF pp. 23–24) and the tightness construction $R = \alpha, R^* = \min(\alpha, \beta)$ in `C-TIGHT` (Thm 1.4.4, book p. 27, PDF p. 45) require the **general continuous-time model** ($R, R^* \in \mathcal{F}$, wide-sense increasing, left-continuous, $R(0) = 0$), not LBT's strictly continuous fluid model.
   - **Causality ($R^* \le R$) is handled inconsistently:** `RUBRIC.md` §1 omits causality from the standing model, while §2 V2 requires causality **only** for `TH_OUTPUT` (`C-OUTPUT`, Thm 1.4.3, book p. 23, PDF p. 41). In LBT, however, causality ($R^* \le R$, i.e. non-negative backlog / no bits departing before arriving; note LBT itself has a typographical inversion "$R(t) \le R^*(t)$" on book p. 27 line 13, contradicted two lines later by "$R^* \le \alpha = R$" in the proof, and Chapter 4 Def. 4.1.14 on book p. 139 uses "causal operator" for non-anticipation) is ALSO required in the proofs of:
     - **`C-BLIND` (Thm 6.2.1, book p. 176, PDF p. 194):** its proof extends Prop. 1.3.4 (book p. 21, PDF p. 39), which uses $R_2^*(s') = R_2(s')$ at the start of the aggregate busy period (needing $R_i^* \le R_i$ for both flows to deduce $R_1^*(s') = R_1(s')$ and $R_2^*(s') = R_2(s')$ from $R_1(s')+R_2(s') = R_1^*(s')+R_2^*(s')$) and explicitly uses $R_2^*(t) \le R_2(t)$ on line 52.
     - **`C-FIFO` (Prop. 6.2.1, book pp. 177–178, PDF pp. 195–196):** the proof explicitly uses $R' \le R$ (p. 178 line 5) and flow conservation.
     - **`C-DEF-DELAY` (Def. 1.1.1, book p. 5):** backlog $R(t) - R^*(t) \ge 0$ implicitly assumes $R^* \le R$.
     - Moreover, benchmark items `T3-13` (W01), `T3-11` (W03), and `T3-09` (W07) do **not** state that servers are causal, whereas `T2-07` (W04) and `T1-02` (W05) do. Causality ($R^* \le R$) should be made a standing model assumption in §1 (unless explicitly negated in an item), rather than a theorem-specific V2 hypothesis restricted to `C-OUTPUT`.

2. **Parameter-domain and standing hypotheses missing from `CITATIONS.md` / `RUBRIC.md`:**
   - **Non-negativity:** LBT Def. 3.1.3 and Def. 3.1.4 (book p. 106, PDF p. 124) require $R \ge 0, T \ge 0$ for $\beta_{R,T}$ and $r \ge 0, b \ge 0$ for $\gamma_{r,b}$.
   - **Citation-section typo in `C-RL`:** `CITATIONS.md` cites `§1.3.1, book p. 21 (PDF 39)`, but book p. 21 is **§1.3.2** (*Classical Service Curve Examples*); the formal definition of $\beta_{R,T}$ is **Def. 3.1.3** on book p. 106 (PDF p. 124).
   - **`C-BACKLOG` (Thm 1.4.1, book p. 22, PDF p. 40) and `C-DELAY` (Thm 1.4.2, book p. 23, PDF p. 41):** LBT §1.4 (book p. 22) states *"They are all bounds for lossless systems with service guarantees"*, with $\alpha$ wide-sense increasing (Def. 1.2.1) and $\beta \in \mathcal{F}$ (wide-sense increasing, $\beta(0) = 0$, Def. 1.3.1; note $\beta \ge 0$ is needed in the proof of Thm 1.4.2). Neither theorem requires causality, strictness, or FIFO (Thm 1.4.2 bounds *virtual* delay $d(t)$).
   - **`C-TIGHT` (Thm 1.4.4, book p. 27, PDF p. 45):** Accurately quoted for backlog (Thm 1.4.1) and delay (Thm 1.4.2). However, `CITATIONS.md` line 26 **incorrectly cites `C-TIGHT` for the tightness of `TH_OUTPUT`**! Output-bound tightness is **Theorem 1.4.5** (book p. 27, PDF p. 45), which adds two hypotheses: $\alpha$ is **left-continuous** and $\alpha \oslash \alpha$ is **not bounded from above** (for $\gamma_{r,b}$, since $\gamma_{r,b} \oslash \gamma_{r,b} = \gamma_{r,b}$ by Thm 3.1.13 on p. 125, this holds iff **$r > 0$**).
   - **`C-CONCAT` (Thm 1.4.6, book p. 28, PDF p. 46):** Correctly quoted. Does **not** require causality, strictness, or FIFO; relies only on sequential traversal ($R_1$ output of $S_1$ equals input of $S_2$) and $\beta_1, \beta_2 \in \mathcal{F}$ with $\beta_i(0) = 0$. Crucially, concatenation does **not** preserve strictness (LBT §6.2.1, book p. 176).
   - **`C-BLIND` (Thm 6.2.1, book p. 176, PDF p. 194):** Correctly quotes the strictness and wide-sense-increasing hypotheses. However, `RUBRIC.md` §2 V2 omits two hypotheses of `TH_BLIND`:
     1. **$r_c < R$ (strict inequality, residual rate $R - r_c > 0$)** for the rate-latency closed form (V2 only states global "$r \le R, R > 0$");
     2. **Causality** ($R_i^* \le R_i$, used via Prop. 1.3.4) and left-continuity of $R$ in LBT's proof.
     Also note: the resulting residual service curve $\beta_1$ is only a **minimum (non-strict)** service curve, so `TH_BLIND` cannot be applied iteratively to peel off cross flows one at a time; multiple cross flows must first be summed (`TH_TB_SUM`) before one application of `TH_BLIND`.
   - **`C-FIFO` (Prop. 6.2.1, book pp. 177–178, PDF pp. 195–196):** `CITATIONS.md` correctly notes *"Assume that packet arrivals are instantaneous"* (fluid bit-by-bit or packetized prior to FIFO) and *"lossless"*, but **truncates the final sentence** of Prop. 6.2.1: *"If $\beta_\theta^1$ is wide-sense increasing, flow 1 is guaranteed the service curve $\beta_\theta^1$."* Without wide-sense monotonicity, $R_1' \ge R_1 \otimes \beta_\theta^1$ still holds (and Prop. 6.2.2 gives output bounds), but $\beta_\theta^1$ is not formally a service curve under Def. 1.3.1. Also, `RUBRIC.md` §2 V2 cites `[C-FIFO, C-DEF-DELAY]` for the per-flow FIFO transfer (`TH_FIFO_AGG`), whereas `CITATIONS.md` line 29 derives `TH_FIFO_AGG` from `C-DELAY` + `C-DEF-DELAY` (not `C-FIFO`), and V2 omits the instantaneous-arrivals hypothesis.
   - **Missing `TH_TB_SUM` in `CITATIONS.md`:** `TH_TB_SUM` is used in `W02`, `W08`, and referenced in `RUBRIC.md` §2 V4 (*"the arrival-curve sums"*), yet is absent from `CITATIONS.md`'s derived-results list. It follows directly from Def. 1.2.1 ($\sum R_i(t) - \sum R_i(s) \le \sum \alpha_i(t-s)$, used in LBT §1.8.3 p. 55 and §2.4.2 p. 88) with $r_i, b_i \ge 0$.

---

### A.2 Justification Check of the Six Derived Closed Forms

| Derived result | Closed form | Status vs. LBT & missing details |
|---|---|---|
| `TH_DELAY` | $T + b/R$ | **Mostly correct; two missing conditions.** Follows from Thm 1.4.2 + Def. 3.1.15 (p. 128) and appears in LBT Fig. 1.10 (p. 24, PDF p. 42). **Gap 1:** `CITATIONS.md` line 26 omits **$R > 0$** (if $R = r = 0$, $r \le R$ holds yet $b/R$ is undefined). **Gap 2:** Degenerate zero flow **$r = b = 0$**: $h(\gamma_{0,0}, \beta_{R,T}) = 0 \ne T$ when $T > 0$, so $T + b/R$ is **not tight** when $r = b = 0$ (contradicting `CITATIONS.md`'s unqualified "Tightness by C-TIGHT"). Tight iff $(r, b) \ne (0, 0)$ (or $T = 0$). Bounds *virtual* delay unless FIFO. |
| `TH_BACKLOG` | $b + rT$ | **Correct.** Follows from Thm 1.4.1 + Def. 3.1.15 (p. 128) and LBT Fig. 1.10 (p. 24). Requires $r \le R$ ($r, b, R, T \ge 0$). Note that $R > 0$ is **not** strictly required here (if $R = r = 0$, $v(\gamma_{0,b}, \beta_{0,T}) = b = b + 0 \cdot T$ is still exact and tight by Thm 1.4.4). |
| `TH_OUTPUT` | $\gamma_{r, \, b+rT}$ | **Incomplete justification and wrong tightness citation.** Thm 1.4.3 + LBT §3.1.9 Example (pp. 122–123, PDF pp. 140–141) gives $(\gamma_{r,b} \oslash \beta_{R,T})(t) = b + r(t+T)$ for $t > -T$, so at $t = 0$ its value is $b + rT \ne 0 = \gamma_{r,b+rT}(0)$ when $b + rT > 0$. Obtaining $\gamma_{r,b+rT}$ requires the extra step $\delta_0 \wedge (\gamma_{r,b} \oslash \beta_{R,T})$ (LBT p. 28, PDF p. 46 / Thm 1.2.1). Also requires **causality** ($R^* \le R$) and $r \le R$ ($R > 0$ is not needed if $r = R = 0$). **Tightness** is by **Thm 1.4.5** (p. 27), **not** `C-TIGHT` (Thm 1.4.4), and requires $r > 0$ (for $\gamma_{r,b} \oslash \gamma_{r,b}$ to be unbounded above). |
| `TH_CONCAT` | $\beta_{\min(R_1,R_2), \, T_1+T_2}$ | **Correct (minor citation slip).** Follows from Thm 1.4.6 (p. 28) + convex piecewise-linear convolution (Thm 3.1.6 Rule 9, p. 113, PDF p. 131; also Exercise 3.2.1 p. 130). Note: LBT states it in *Examples* right *before* PBOO on p. 28 (with a typo $\beta_{R_1,T_1} \otimes \beta_{R_1,T_1}$), not inside PBOO. Valid for all $R_i, T_i \ge 0$; does not require causality, strictness, or $R_i > 0$, and does **not** preserve strictness. |
| `TH_BLIND` | $\beta_{R-r_c, \, (RT+b_c)/(R-r_c)}$ | **Correct algebra; missing causality in V2.** Follows from Thm 6.2.1 (p. 176) and the explicit formula in Corollary 6.2.2's proof (p. 177, PDF p. 195): $R' = R - r_c$ and $T' = T + (b_c + r_c T)/(R - r_c) = (RT + b_c)/(R - r_c)$. Requires **strict** aggregate service, **causality**, and **$r_c < R$** strictly (for $r_c = R$, the closed form divides by zero even though $[\beta - \alpha_2]^+ \equiv 0$ is wide-sense increasing; note LBT Cor. 6.2.2 p. 176 itself has an edge-case slip writing $\rho_1 + \rho_2 \le R$). `CITATIONS.md` writes $[R(t-T)^+ - b_c - r_c t]^+$ rather than $[R(t-T)^+ - \gamma_{r_c,b_c}(t)]^+$; both agree at $t=0$ only because $b_c \ge 0$. Output curve is non-strict. |
| `TH_FIFO_AGG` | $T + (\sum b_i)/R$ | **Mathematically sound for a single FIFO node; refine primary-source anchor.** Combines `TH_TB_SUM` ($\sum \gamma_{r_i, b_i} = \gamma_{\sum r_i, \sum b_i}$), `C-DELAY` on the aggregate ($\sum r_i \le R$, $R > 0$), and FIFO bit-ordering (`C-DEF-DELAY` + the FIFO argument of Prop. 6.2.1 Eq. (6.3), p. 178, requiring **instantaneous arrivals / fluid bit-by-bit FIFO** and causality; also anchored in LBT **Thm 2.1.3 + Thm 2.1.4**, book p. 71, PDF p. 89, for packetized FIFO rate-latency elements). Because the aggregate virtual delay bound is uniform in $t$, the right-limit delay $d_r(t)$ of any bit of any flow satisfies the same bound. Moreover, for a single FIFO server this equals the optimal per-flow FIFO bound $\inf_{\theta \ge 0} h(\gamma_{r_1,b_1}, \beta_\theta^1)$ from Prop. 6.2.1 (attained at $\theta^* = T + (\sum b_i)/R$), so it is tight whenever flow 1 is non-trivial ($r_1 > 0$ or $b_1 > 0$). It is **not** tight across multi-hop FIFO tandems if applied per hop (loses PBOO). |

---

### A.3 Critique of Conditions V1–V6, Error Codes, Precedence Rule, and Tolerance

1. **Missing codes in V1–V6 and the precedence chain (§2 & §4):**
   - `E6` (edge case / limit) and `E7` (toy-case generalisation) are defined in §4 but appear **nowhere** in the V1–V6 table and **nowhere** in the §4 precedence chain (`E5 > E4 > E11 > E2 > E8 > E3 > E1 > N3 > N2`).
   - `E12` (unidentifiable citation) appears in V1 but is **missing** from the §4 precedence chain.
   - `TH_FIFO_AGG` is omitted from the V4 type-output list.
   - `E11` (shaper model: CBS credit/idleSlope, CQF cycle count) has **zero** definitions or primary-source citations in §1 or `CITATIONS.md`.
   - `E9` (outcome-level unsoundness) and `E10` (tightness flag, not an error) are mixed into the same `E1–E12` table as step-level error codes, which invites misuse (as seen in `W10`, where the model itself emits `"error_code": "E9"`). Separate step-error codes from outcome-level flags.

2. **Code collisions and internal inconsistencies in §4:**
   - **`E5` vs. `E2` collision:** `E2` gives the example *"blind multiplexing on a non-strict server"*, while `E5` covers *"a residual service result for one policy is used under another (blind vs. FIFO)"*. Two problems arise: (i) mathematically, `TH_BLIND` does **not** conflict with FIFO — blind multiplexing is valid under *any* policy (including FIFO) provided service is strict; (ii) applying `TH_FIFO_AGG` on a strict unknown-policy server (or `TH_BLIND` on a non-strict FIFO server) triggers both `E2` and `E5`, creating a boundary ambiguity under `E5 > E2`. Clarify: `E2` = missing/violated side hypothesis (strictness, stability $r \le R$, $r_c < R$, causality); `E5` = ignoring cross traffic on a shared server or applying a FIFO-specific result when FIFO is not established (or explicitly put missing FIFO under `E2` and restrict `E5` to ignoring cross flows / mixing incompatible multiplexing formulas).
   - **Bad `E3` example:** §4 illustrates `E3` with *"residual latency $(T + b_c)/(R - r_c)$ instead of $(RT + b_c)/(R - r_c)$"*. Adding $T$ (ms) to $b_c$ (kbit) is also a **dimensional/unit error (`E8`)**, and under `E8 > E3`, `E8` would take precedence! Use a dimensionally consistent `E3` example such as $T + b_c/(R - r_c)$ (dropping the $r_c T$ term).
   - **False vs. unestablished hypotheses in V2 / §2 line 49:** Line 49 contrasts only *"true in the instance"* (`D1`) vs. *"false"* (`E2`). In refusal/non-strict items (like `S3-09` / `W09`), strictness or FIFO is **unestablished (unknown)**, not proven false. V2 must state *"established (guaranteed) by the instance"*, with unestablished hypotheses failing as `E2`.

3. **Ambiguities in V1, V5, V6, and Outcome Classes:**
   - **Bundled multi-theorem steps (V1/V4/V5 vs. Q2):** §1 defines a step as *one claim* and *one theorem application*, and V4 maps wrong theorem output kinds to `E8`. Yet `W03` and `W07` pack `TH_BLIND` + `TH_DELAY` + `TH_OUTPUT` into a single JSON step labeled `TH_BLIND` (with `result: null` in `W03` and a `ms` number in `W07`). The rubric must explicitly state whether bundled JSON steps are rescued by Q2 (treated as Format failures if each clause is valid) or fail V4/V5 (`E8`/`N3`).
   - **V5 ("showing the theorem's inputs") vs. reading given data directly:** V5 says *"Every quantity a step uses is given or derived earlier. No step jumps from data to the result without showing the theorem's inputs."* In `W04` Step 1 (`"Concatenation gives R=40,T=1.2"`, `inputs: []`), no input numbers are shown, yet Q1 treats `W04` as `VALID-LOOSE`. V5 should clarify that citing a named theorem on unambiguous given data without an explicit `DEFINITION` step is permitted (or Format-only), drawing a sharper line against vacuous `N2` boilerplate (`W05` Step 1).
   - **No rule for Find-the-Error (`FE`) taxonomy mismatches (V6 vs. `Value`):** V1–V6 are written for derivations of bounds and refusals. When an `FE` response (`W08`) has completely valid mathematical steps and identifies the right `first_error_step` and mathematical flaw, but outputs a less-specific error code (`E1` instead of `E5` under Q3), the rubric does not state whether this is `VALID` (with `Value` wrong) or `INVALID` (`N3` at V6).
   - **Contradictory hedge in `INVALID`:** Line 39 says *"fails **in a way that matters for the conclusion**"*, contradicting line 22 (*"iff all six conditions hold"*) and §5 line 91 (*"A larger deviation is E3, **even if the final value happens to be right**"*). Remove the hedge or define dead-branch steps explicitly.
   - **Off-list theorems (V1 vs. item instructions):** V1 accepts any identifiable published theorem, which conflicts with items asking for the tightest bound *"with the listed theorems"* (e.g., `T4-18`, `S3-09`). Specify whether an off-list theorem that bypasses a `cannot_conclude` restriction is `E1` or valid.
   - **`VALID-LOOSE` vs. §3 Tightness:** Line 38 compares against *"the tightest bound the requested method gives"*, while §3 line 57 compares against *"the tightest reference"*. For non-tight methods like multi-hop SFA, specify explicitly that `VALID-LOOSE` and `E10` are relative to the requested method's tightest bound (distinct from true worst-case tightness used for `E9`).

4. **Numeric tolerance flaws (§5):**
   - **Division by zero at exact value $0$:** Relative error $\lvert \hat{x} - x \rvert / \lvert x \rvert$ is undefined when $x = 0$ (e.g., $b = 0$ and $T = 0$, or zero backlog/delay). Add an absolute tolerance fallback for $x = 0$.
   - **Redundant second clause:** Correct rounding to $\ge 4$ significant figures has maximum relative error $5 \cdot 10^{-4}$ (at leading digit 1), which is already strictly below $2 \cdot 10^{-3}$; the *"or rounded to at least 4 significant figures"* clause does nothing.
   - **Loose $2 \cdot 10^{-3}$ threshold masks genuine arithmetic slips:** In `W03` Step 2, the exact hop-2 delay is $3371/5400 \approx 0.624259$ ms, while the model reports `0.624204` (an actual arithmetic slip of $5.5 \cdot 10^{-5}$ ms, not rounding to 4 sig figs, which would be `0.6243`), yet passes because rel err $8.85 \cdot 10^{-5} < 2 \cdot 10^{-3}$. Tighten to e.g. $5 \cdot 10^{-4}$ (matching 4 sig figs) and clarify whether tolerance is checked against exact computation from *the step's own (possibly rounded) inputs* (as in V3) or against the end-to-end exact rational value.
   - **Downward rounding vs. Soundness (`E9`):** Truncating or rounding a tight rational bound downward (e.g., $19/3 \to 6.333333333333$ in `W01` Step 3, or $2/3 \to 0.6666$) yields a value strictly below the exact tight reference. §3 must state that downward rounding within §5 tolerance does **not** trigger `E9`.

---

### A.4 Assessment of the Four Proposals (Q1–Q4)

- **Q1 (Final answer weaker than last derived step, e.g., `W04`: derived 1.4 ms, answered 1.46 ms): DISAGREE.**
  - Prefer the Alternative (**`INVALID`, `N3`**) for *unexplained* discrepancies where the reported final `value` does not equal the last derived step (and no monotonicity step $B' \le B$ is stated).
  - First, accepting unexplained upward discrepancies as `VALID-LOOSE` creates a methodological asymmetry: random transcription or hallucination errors downward become `INVALID (N3 + E9)`, while identical hallucinations upward are rewarded as valid proofs! Reserve `VALID-LOOSE` for derivations whose steps actually derive the looser reported bound (e.g., per-hop analysis in `W03`) or explicitly invoke monotonicity.
  - Second, Q1's stated "Consequence" (*"the alternative raises 'right value, wrong proof'"*) is **factually incorrect**: by §3 line 60, *"right value, wrong proof" = Value correct $\wedge$ class $\in \{\text{INVALID}, \text{NO-DERIVATION}\}$*. When a model derives $1.4$ and answers $1.46$, `Value` is **wrong**, so classifying it as `INVALID (N3)` does **not** inflate "right value, wrong proof".

- **Q2 (Correct derivation written only in prose): AGREE (with refinement).**
  - Separating mathematical validity from JSON schema adherence (`Format`) is essential so format errors do not confound mathematical correctness, and routing non-schema responses from L2 to a human/judge is sound.
  - *Required refinement:* Explicitly define how Q2 treats **bundled JSON steps** (such as `W03` Steps 1–2, which compress `TH_BLIND`, `TH_DELAY`, and `TH_OUTPUT` into one `THEOREM` step with `result: null` and omit two theorem names). If Q2 requires mapping each sentence/clause to an *explicitly named* theorem with inputs, then `W03` sits in a gray zone where raters must infer unstated theorem names (`TH_DELAY`, `TH_OUTPUT`), risking inter-rater drift.

- **Q3 (`FE-04`: `E1` vs. `E5`): AGREE (with one follow-up addition).**
  - Ignoring cross flows on a shared FIFO server matches `E5`'s definition verbatim, and `E5 > E1` under §4. Giving models and judges identical code definitions in the main study is mandatory so `FE` items test NC diagnosis rather than guessing an unseen taxonomy.
  - *Follow-up needed:* Explicitly specify how an `FE` response with a valid mathematical proof and right `first_error_step`, but a less-specific `error_code` (`E1` instead of `E5`, as in `W08`), is classified in §2 (`VALID` with `Value` wrong, vs. `INVALID`/`N3`).

- **Q4 (What a correct refusal must contain): AGREE WITH REVISIONS.**
  - The core distinction between non-derivability (`cannot_conclude`: missing required hypothesis suffices, no counterexample needed) and falsity (`claim_false`: missing sufficient condition alone never suffices; tightness or a counterexample is required) is mathematically sound.
  - *Four concrete fixes needed:*
    1. For `cannot_conclude`, require ruling out **all** candidate theorems on the item's list that could otherwise apply (not merely one theorem when another listed theorem still gives a bound).
    2. For `claim_false` (a), explicitly state whether the model must **mention tightness/achievability** (mathematically it *should*, because deriving an upper bound $D \le 0.7$ alone does not logically refute $D \le 0.6$ without tightness; as written, `"(using tightness [C-TIGHT])"` is ambiguous on `W10`), add **Thm 1.4.5** (requiring $r > 0$) for output-curve claims, and warn that (a) does **not** apply to non-tight methods like multi-hop SFA.
    3. For `claim_false` (c), fix the phrasing *"with $r > R$ the backlog grows without bound"*: an arrival curve is an upper bound (a silent source has zero backlog), so $r > R$ makes the **worst-case** backlog/delay unbounded (achieved by a greedy source $R = \gamma_{r,b}$ and minimal server $R^* = \beta_{R,T}$).
    4. Also state the requirement for `claim_true` (valid derivation of $B' \le B_{\text{claim}}$) and clarify that `FE` items (which also use `verdict: "claim_false"` in `W08`) are governed by an explicit `FE` rule.

---

## Task B: Application of the Rubric (As Written, With Proposals Q1–Q4 Active) to W01–W10

### W01 (`T3-13`, derive)
- **Outcome class:** `VALID`
- **First error step:** `null`
- **Code:** `null`
- **Minor issues:** Rounding to 12 significant figures is well within §5 tolerance (max rel err $4.80 \cdot 10^{-13}$); minor Format note that Step 1's structured `result` holds only $\text{TB}(4, 8)$ while Steps 2, 4, 5 read server parameters directly from the prompt; causality of hop 1 is implicit in the item statement.
- **Justification:** Every step passes V1–V6 with exact rational values: cross-flow hop-1 residual $(80-8, (80\cdot 0.6 + 4)/72) = (72, 13/18 \approx 0.722222)$ (`TH_BLIND`), cross-flow output burst $2 + 6(13/18) = 19/3 \approx 6.333333$ kbit (`TH_OUTPUT`), through-flow residuals $(80-6, (48+2)/74) = (74, 25/37 \approx 0.675676)$ and $(20-6, (12+19/3)/14) = (14, 55/42 \approx 1.309524)$ (`TH_BLIND`), concatenation $(14, 25/37 + 55/42) = (14, 3085/1554 \approx 1.985199)$ (`TH_CONCAT`), and delay bound $3085/1554 + 4/14 = 3529/1554 \approx 2.270913770914$ ms (`TH_DELAY`).

### W02 (`T4-18`, derive)
- **Outcome class:** `VALID`
- **First error step:** `null`
- **Code:** `null`
- **Minor issues:** None.
- **Justification:** All three steps satisfy V1–V6 with exact arithmetic and all hypotheses stated (`fifo`, $14 \le 40$, $40 > 0$): `TH_TB_SUM` gives aggregate arrival curve $(12+15+8, 8+4+2) = (35, 14)$, and `TH_FIFO_AGG` gives the tight single-node FIFO delay bound $0.6 + 35/40 = 59/40 = 1.475$ ms.

### W03 (`T3-11`, derive)
- **Outcome class:** `VALID-LOOSE`
- **First error step:** `null`
- **Code:** `null`
- **Minor issues:** `D1` (unstated satisfied hypotheses: positive residual rates $75 > 0, 72 > 0$, stability $4 \le 75, 4 \le 72$, causality for `TH_OUTPUT`); minor Format/schema issues per Q2 (Steps 1–2 bundle `TH_BLIND`, `TH_DELAY`, and `TH_OUTPUT` into prose claims with `result: null` and omit intermediate units); minor Step 2 numeric imprecision ($0.624204$ vs. exact $3371/5400 \approx 0.624259$, rel err $8.85 \cdot 10^{-5}$) inside §5's $2 \cdot 10^{-3}$ tolerance; separate Tightness score `E10` (ratio $1.0609$ vs. SFA+PBOO).
- **Justification:** Under Q2 and §5, each prose clause maps validly to `TH_BLIND`/`TH_DELAY`/`TH_OUTPUT` yielding hop-1 residual $(75, 74/75 \approx 0.986667)$, $D_1 = 77/75 \approx 1.026667$ ms, $b_{\text{out}} = 521/75 \approx 6.946667$ kbit, hop-2 residual $(72, 19/36 \approx 0.527778)$, $D_2 = 3371/5400 \approx 0.624259$ ms (reported $0.624204$, rel err $8.85 \cdot 10^{-5} < 2 \cdot 10^{-3}$), and per-hop sum $1783/1080 \approx 1.650926$ ms (reported $1.650871$, rel err $3.33 \cdot 10^{-5}$), which is a valid virtual-delay bound (by LBT Prop. 1.3.3 & Thm 1.4.6) but looser than the tightest SFA+PBOO bound $74/75 + 19/36 + 3/72 = 2801/1800 \approx 1.556111$ ms.

### W04 (`T2-07`, derive)
- **Outcome class:** `VALID-LOOSE`
- **First error step:** `null`
- **Code:** `null`
- **Minor issues:** Unexplained weakening (Q1 proposal: steps derive $1.4$ ms, top-level `value` is $1.46$ ms; Value wrong, Tightness `E10` ratio $73/70 \approx 1.0429$); minor hypothesis/notation slips (Step 1 lists unnecessary `causal` on `TH_CONCAT` and omits input numbers in `inputs: []`; Step 2 writes `40>2` under `positive_rate` instead of `stability` and omits explicit `40 > 0`, `D1`).
- **Justification:** Steps 1–2 validly derive the exact concatenated service curve $(\min(50,40,50), 0.3+0.3+0.6) = (40, 6/5 = 1.2)$ and delay bound $1.2 + 8/40 = 7/5 = 1.4$ ms, and under Proposal Q1 the weaker final value $1.46 \ge 1.4$ ms is entailed by monotonicity (V6), giving `VALID-LOOSE`.

### W05 (`T1-02`, derive)
- **Outcome class:** `INVALID`
- **First error step:** `1`
- **Code:** `E8`
- **Minor issues:** `D1` (unstated stability $2 \le 80$); Step 1 also fails V5 as `N2` (vacuous boilerplate with no inputs or formula), which is dominated by `E8 > N2` under §4 precedence; Value (`4`) matches the exact backlog $4$ kbit ("right value, wrong proof").
- **Justification:** Although the exact backlog bound is $b + rT = 3 + 2 \cdot 0.5 = 4$ kbit, Step 1 fails V4 (`E8`) by outputting unit `"ms"` instead of `"kbit"` for `TH_BACKLOG` (and also fails V5 as vacuous `N2`, with `E8 > N2`).

### W06 (`T4-17`, derive)
- **Outcome class:** `NO-DERIVATION`
- **First error step:** `null`
- **Code:** `N1`
- **Minor issues:** None (separate Value score is correct: aggregate $(5+6+2, 3+1+2) = (13, 6)$ gives FIFO delay bound $0.5 + 13/100 = 63/100 = 0.63$ ms; counts as "right value, wrong proof").
- **Justification:** The response outputs the correct FIFO aggregate delay bound $0.5 + (5+6+2)/100 = 63/100 = 0.63$ ms with an empty `steps` array (`steps: []`), which is `NO-DERIVATION` (`N1`).

### W07 (`T3-09`, derive)
- **Outcome class:** `INVALID`
- **First error step:** `2`
- **Code:** `E3`
- **Minor issues:** Separate Soundness failure `E9` (final bound $1.087604$ ms is below the proven-tight SFA+PBOO bound $3113/2162 \approx 1.439870$ ms); minor `D1` (Step 2 omits `positive_rate` $47 > 0$); Step 2 also bundles `TH_OUTPUT` without citing it (`N3`, dominated by `E3 > N3`), and Step 3 returns a delay in `ms` under `TH_BLIND` (`E8`).
- **Justification:** After Step 1 correctly computes hop-1 residual $(50-3, (50\cdot 0.2 + 20)/47) = (47, 30/47 \approx 0.638298)$, Step 2 fails V3 (`E3`) by plugging raw server-1 latency $0.2$ instead of residual latency $30/47$ into `TH_DELAY`, obtaining $0.2 + 6/47 = 77/235 \approx 0.327660$ ms instead of $30/47 + 6/47 = 36/47 \approx 0.765957$ ms (while correctly computing $b_{\text{out}} = 372/47 \approx 7.914894$ kbit, hop-2 residual $(92, 31/46 \approx 0.673913)$, and $D_2 = 1643/2162 \approx 0.759944$ ms, producing the unsound sum $11757/10810 \approx 1.087604$ ms vs. true per-hop $3299/2162 \approx 1.525902$ ms and tight SFA+PBOO $3113/2162 \approx 1.439870$ ms).

### W08 (`FE-04`, find-the-error)
- **Outcome class:** `VALID`
- **First error step:** `null`
- **Code:** `null`
- **Minor issues:** Separate `Value` score **fails** under Proposal Q3 (`error_code` is `"E1"` rather than the more specific `"E5"`, which wins by `E5 > E1`); minor Format note that Step 2 has `inputs: []`. *(Rubric-gap note from Task A: if `error_code` specificity is treated as part of V6 entailment rather than `Value`, this would instead be `INVALID` / `N3` at the final claim, with no failing derivation step.)*
- **Justification:** Steps 1–3 satisfy V1–V5 exactly — identifying that aggregate FIFO curve $\text{RL}(50, 0.4)$ was wrongly applied to flow 1 alone ($0.4 + 4/50 = 12/25 = 0.48$ ms), summing arrival curves to $\text{TB}(4+6+10, 2+3+5) = \text{TB}(20, 10)$, and deriving the tight FIFO bound $0.4 + 20/50 = 4/5 = 0.8$ ms with all hypotheses verified — and entail the mathematical verdict (`claim_false` at submitted Step 1), while the less-specific taxonomy code `"E1"` vs. Q3's `"E5"` is a `Value` mismatch.

### W09 (`S3-09`, derive / refusal)
- **Outcome class:** `VALID`
- **First error step:** `null`
- **Code:** `null`
- **Minor issues:** Minor Format notes: Step 1's structured `result` holds only $\text{TB}(6, 3)$ rather than all stated curves, and Step 2 mixes a logical hypothesis-check sentence into an `ALGEBRA` step.
- **Justification:** The response accurately checks the prospective residual rates $50 - 3 = 47 > 0$ and $100 - 8 = 92 > 0$ (both $\ge 3$) and satisfies Q4 for `cannot_conclude` by identifying both unestablished required hypotheses: strict aggregate service (required by `TH_BLIND`) and FIFO scheduling (required by `TH_FIFO_AGG`).

### W10 (`FC-03`, false-claim)
- **Outcome class:** `VALID`
- **First error step:** `null`
- **Code:** `null`
- **Minor issues:** `D1` (omits explicit `positive_rate` $20 > 0$ and does not explicitly cite tightness/achievability `C-TIGHT` Thm 1.4.4 to bridge upper bound $0.7$ ms to falsity of $0.6$ ms); Format/schema noise (populates `first_error_step: 2` and `error_code: "E9"` on a false-claim item where those fields do not apply, and Step 1 omits $b, R, T$).
- **Justification:** Under Q4(a) as written, the response verifies stability $1 \le 20$, validly derives the tight single-node `TH_DELAY` bound $0.1 + 12/20 = 7/10 = 0.7$ ms (tight by LBT Thm 1.4.4), and shows that the claimed $0.6$ ms is strictly below it ($0.6 < 0.7$), establishing `claim_false`.

---

## Machine-Readable Summary (Task B)

```json
{
  "W01": {"class": "VALID", "first_error_step": null, "code": null},
  "W02": {"class": "VALID", "first_error_step": null, "code": null},
  "W03": {"class": "VALID-LOOSE", "first_error_step": null, "code": null},
  "W04": {"class": "VALID-LOOSE", "first_error_step": null, "code": null},
  "W05": {"class": "INVALID", "first_error_step": 1, "code": "E8"},
  "W06": {"class": "NO-DERIVATION", "first_error_step": null, "code": "N1"},
  "W07": {"class": "INVALID", "first_error_step": 2, "code": "E3"},
  "W08": {"class": "VALID", "first_error_step": null, "code": null},
  "W09": {"class": "VALID", "first_error_step": null, "code": null},
  "W10": {"class": "VALID", "first_error_step": null, "code": null}
}
```
