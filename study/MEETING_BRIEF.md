# Proposal: a Senior SWE-Bench-style benchmark for network calculus proofs

*Aditya Raj Tiwari · for Dr. Debnath · December 2026 · Prepared with AI assistance (Claude, Codex, Gemini); no results here are final.*

## Idea

TSNBench measures whether an LLM gets the worst-case delay right. I would like to measure whether its **derivation** is right too, using Senior SWE-Bench's evaluation method:

- **Two task types:** *derive* a delay bound for a given network, and *diagnose and repair* a flawed derivation (find the first wrong step, explain why, correct it).
- **Grading by recomputation:** each claimed step is recomputed from its inputs with an exact NC engine, so any valid proof route is accepted.
- **Grader tested first:** reference proofs and valid alternatives must pass; empty answers, unrepaired drafts and right-number-wrong-reason answers must fail.
- **Three attempts per model:** reported as average success, solved at least once, and solved every time.
- **Human labels decide grader accuracy**, measured on fresh answers the grader was not tuned on.

## Why it matters, in one example

Two servers in a row, burst 20 kbit. Two different formulas both give **7 ms**. Raise the second server's latency by 1 ms: the correct bound becomes **8 ms**, the faulty formula still says 7 ms. A checker that only compares the final number cannot tell them apart. In my earlier prototype the step checker accepted 16 of 16 deliberately corrupted derivations whose final number was unchanged.

## Decisions I would like your advice on

1. Is this framing a good basis for the thesis?
2. **Task format:** concrete numerical networks (like TSNBench), checked step by step?
3. **Scope:** two-server tandem plus blind multiplexing with cross-traffic first; FIFO and TSN later?
4. **TSN:** start with CQF using the closed form in TSNBench v2 (Eq. 2 / Appendix E, Eqs. 21–22)? (Appendix E counts switches on the route; F.5 writes n = hop count − 1. These agree if a hop is a link, which the paper never states, so tasks should say "number of switches" explicitly.) For CBS, could I get the exact equations and solver configuration, so I only use cases I can reproduce exactly?
5. **Expert:** who could check the rubric and label proofs, and for roughly how many hours? (Labelling 25 answers myself took ___ minutes each.)
6. Eight open questions on what counts as a valid derivation (for example, whether a correct derivation written in prose counts). I can bring the list.

**Open issue to flag:** the 86-of-100 CBS reconstruction I mentioned on 6 December has not been reproduced yet, so I am not relying on it.
