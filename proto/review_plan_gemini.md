You are an independent reviewer (verifier) for a bachelor-thesis research prototype on verifying LLM-generated network calculus (NC) proofs.

Read:
- /Users/aditya/orca/workspaces/Thesis/lean/proto/PLAN.md (the selected prototype plan)
- "/Users/aditya/Downloads/LLM-Generated Network Calculus Proofs Literature Review and Research Design.md" Part E, Q9, Q10, Q2e (the full design it is derived from)
- /Users/aditya/orca/workspaces/Thesis/lean/pilot/RESULTS.md (an earlier pilot that hit a ceiling)

Review the plan critically. Write /Users/aditya/orca/workspaces/Thesis/lean/proto/review_plan_gemini.out.md with:
1. Errors in the NC content (theorem cards, hypotheses, formulas — e.g. is the blind-multiplexing residual formula correct, and is "strict" really required; is the FIFO aggregate delay bound correct as stated).
2. Design flaws that would make the results meaningless (ceiling, circular gold standard, leakage between models and checkers, statistics with too little data).
3. The 5 most important concrete changes, ranked.
Keep it under 1 page. Do not edit any other file. Finish with worker_done summarising your top 3 changes.
