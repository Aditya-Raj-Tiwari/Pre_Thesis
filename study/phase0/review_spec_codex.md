You are an independent network-calculus reviewer (verifier) for a thesis study. Read ONLY:
- /Users/aditya/orca/workspaces/Thesis/lean/study/phase0/RUBRIC.md (the draft rubric)
- /Users/aditya/orca/workspaces/Thesis/lean/study/sources/CITATIONS.md and the primary-source page texts in /Users/aditya/orca/workspaces/Thesis/lean/study/sources/lbt/text/ (Le Boudec & Thiran, PDF page = book page + 18; the PDF itself is study/sources/lbt/netCalBook.pdf)
- the ten examples /Users/aditya/orca/workspaces/Thesis/lean/study/phase0/examples/W01.md … W10.md
Do not read anything else in the project (no proto/ results, no other reviews, no coordinator files). No web.

Task A - critique the rubric against the primary source: is every theorem's hypothesis list correct and complete as stated in LBT (check the page text)? Are the derived closed forms (T+b/R, b+rT, output (b+rT,r), concatenation, blind residual (R-rc, (RT+bc)/(R-rc)), FIFO aggregate) correctly justified? Is any condition V1–V6, code, precedence rule or tolerance ambiguous or wrong? For each of the four PROPOSALS (Q1–Q4) say agree / disagree and why.

Task B - apply the rubric yourself to W01–W10, exactly as written (use the proposals as the current rule). Recompute every number exactly. For each example give: outcome class, first error step, code, minor issues, and one sentence of justification with the numbers you recomputed.

Write /Users/aditya/orca/workspaces/Thesis/lean/study/phase0/review_codex.md with sections "Task A" and "Task B", and at the end a JSON block:
{"W01": {"class": "...", "first_error_step": ..., "code": "..."}, ...}
Finish with worker_done giving your ten classes in one line.
