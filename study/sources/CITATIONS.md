# Primary-source citations used by the rubric

Source: J.-Y. Le Boudec and P. Thiran, *Network Calculus: A Theory of Deterministic Queuing Systems for the Internet*, online version, downloaded 30 Nov 2026 from https://leboudec.github.io/netcal/latex/netCalBook.pdf. Abbreviated **LBT** below.
- SHA-256: `4b822851782ca5039a8b774f65f3a8809b48ed5e533d086cb82a6023405cd1ee`, 265 PDF pages.
- Per-page text extraction: `study/sources/lbt/text/page_NNNN.txt`, made with pypdf 5.1.0 by `study/tools/pdf2txt.py`.
- **Page numbering:** book page = PDF page − 18 in the chapters used here. Each citation gives both.
- Quotes are verbatim from the extracted text, with extraction artefacts (ligatures, split words) normalised.

| Id | LBT reference | Book p. (PDF p.) | Exact statement used |
|---|---|---|---|
| C-DEF-DELAY | Def. 1.1.1 (Backlog and Delay) | 5 (23) | "The backlog at time t is R(t) − R*(t). The virtual delay at time t is d(t) = inf{τ ≥ 0 : R(t) ≤ R*(t + τ)}." For a FIFO system with left-continuous functions, d(t) is the delay of a bit arriving just before t; the delay of a bit arriving at t is the right limit (pp. 5–6). |
| C-TB | §1.2.1, affine arrival curve | 7 (25) | "γr,b(t) = rt + b for t > 0 and 0 otherwise." |
| C-RL | §1.3.1, rate-latency function | 21 (39) | "The function u → [Cu − l]+ … is called the rate-latency function"; notation βR,T(t) = R[t − T]+. |
| C-STRICT | Def. 1.3.2 (Strict Service Curve) | 21 (39) | "System S offers a strict service curve β to a flow if, during any backlogged period of duration u, the output of the flow is at least equal to β(u)." |
| C-STRICT-IMPL | Prop. 1.3.5 | 22 (40) | "If a node offers β as a strict service curve to a flow, then it also offers β as a service curve." (The converse does not hold.) |
| C-BACKLOG | Thm 1.4.1 (Backlog Bound) | 22 (40) | "Assume a flow, constrained by arrival curve α, traverses a system that offers a service curve β. The backlog R(t) − R*(t) for all t satisfies: R(t) − R*(t) ≤ sup_{s≥0}{α(s) − β(s)}." |
| C-DELAY | Thm 1.4.2 (Delay Bound) | 23 (41) | "… offers a service curve of β. The virtual delay d(t) for all t satisfies: d(t) ≤ h(α, β)." |
| C-OUTPUT | Thm 1.4.3 (Output Flow) | 23 (41) | "… The output flow is constrained by the arrival curve α* = α ⊘ β." The proof uses R*(t) ≤ R(t), i.e. causality. |
| C-TIGHT-OUT | Thm 1.4.5 | 27–28 (45–46) | Output-curve tightness: requires α left-continuous with an unbounded max-plus self-deconvolution (for γr,b this holds when r > 0). *(Added in v0.2.)* |
| C-TIGHT | Thm 1.4.4 | 27 (45) | If α is "good" (wide-sense increasing, sub-additive, α(0) = 0) and β is wide-sense increasing with β(0) = 0, "then the bounds are tight … there is one causal system … which achieves both bounds." |
| C-CONCAT | Thm 1.4.6 (Concatenation of Nodes) | 28 (46) | "Assume a flow traverses systems S1 and S2 in sequence. Assume that Si offers a service curve of βi, i = 1, 2 to the flow. Then the concatenation of the two systems offers a service curve of β1 ⊗ β2 to the flow." |
| C-PBOO | §1.4.3 "Pay Bursts Only Once" | 28–29 (46–47) | Two rate-latency nodes, fresh input γr,b, "Assume that r < R1 and r < R2"; end-to-end "D0 = b/R + T0 with R = min_i(Ri) and T0 = Σ_i Ti", compared with the per-node sum. |
| C-BLIND | Thm 6.2.1 (Blind multiplexing) | 176 (194) | "… with some unknown arbitration between the two flows. Assume that the node guarantees a **strict** service curve β to the aggregate of the two flows. Assume that flow 2 is α2-smooth. Define β1(t) := [β(t) − α2(t)]+. If β1 is wide-sense increasing, then it is a service curve for flow 1." |
| C-FIFO | Prop. 6.2.1 (FIFO Minimum Service Curves) | 177 (195) | "Consider a lossless node serving two flows, 1 and 2, in FIFO order. Assume that packet arrivals are instantaneous. Assume that the node guarantees a minimum service curve β to the aggregate of the two flows. Assume that flow 2 is α2-smooth. Define the family of functions β1θ by β1θ(t) = [β(t) − α2(t − θ)]+ 1{t>θ}. Call R1(t), R′1(t) the input and output for flow 1. Then for any θ ≥ 0, R′1 ≥ R1 ⊗ β1θ." A per-flow residual family; it is **not** the aggregate-delay transfer used by TH_FIFO_AGG. *(Quote completed in v0.2 after review.)* |

**Derived results used by the benchmark,** with the expert to confirm each derivation:
- **TH_DELAY / TH_BACKLOG / TH_OUTPUT for γr,b and βR,T with r ≤ R.** Apply C-DELAY, C-BACKLOG and C-OUTPUT, then compute h, v and ⊘ for these curves. This gives T + b/R, b + rT, and γr,b+rT. Tightness by C-TIGHT, since γr,b is good and βR,T(0) = 0.
- **TH_CONCAT for rate-latency curves.** C-CONCAT plus βR1,T1 ⊗ βR2,T2 = βmin(R1,R2),T1+T2 (stated within C-PBOO).
- **TH_BLIND for βR,T and γrc,bc with rc < R.** [R(t − T)+ − bc − rc t]+ = βR−rc,(RT+bc)/(R−rc). This is wide-sense increasing because R > rc, which the theorem requires. **Strictness is a hypothesis.**
- **TH_FIFO_AGG.** Apply C-DELAY to the aggregate (arrival curve Σγ = γΣr,Σb, service curve β), then use C-DEF-DELAY: in a FIFO system the aggregate virtual delay is the delay of every bit, up to the left/right-limit remark. This is a standard step, not a numbered theorem in LBT; **the expert should confirm it is acceptable as stated.**

**Not accessed.** Bouillard, Boyer and Le Corronc, *Deterministic Network Calculus* (Wiley/ISTE 2018), is not freely available and was not used. Citations to it must come from the student's library copy.
