# Corrections to numbers in earlier reports

**22 December 2026.** Later checks showed that some numbers in the public reports of 30 November,
6 December and 13 December do not mean what the text said. This page lists them. The old text stays
readable, and each place now points here.

## 1. "21 of 38 right values had no valid derivation" (GPT-5.6 Luna)

*Where:* `proto/REPORT.md` (sections 1, 4.1, 5 and 6), the status update of 6 December,
`study/senior_pilot/STUDY.md`.

The count is correct for the old checker, but it is **not an error rate**. It changes strongly from
attempt to attempt:

| Luna, 20 numeric tasks per attempt | Attempt 1 | Attempt 2 | Attempt 3 | All |
|---|---:|---:|---:|---:|
| Right value | 12 | 14 | 12 | 38 |
| of these, not accepted by the old checker (as reported) | 0 | 9 | 12 | 21 |
| of these, not accepted by the new checker, strict | 0 | 14 | 12 | 26 |
| of these, not accepted by the new checker, lenient | 0 | 9 | 6 | 15 |
| Answers with at most one step (of 20) | 0 | 12 | 20 | |

In attempt 1 Luna wrote out its steps, and every right value had an accepted derivation. In attempts 2
and 3 it mostly wrote one step or none. So the number shows how Luna wrote its answers in two of three
attempts. It does not show how often its reasoning fails. "Strict" also rejects an answer that does not
name a required condition; "lenient" does not.

The same applies to the comparison "right value in all three attempts on 9 of 20 tasks, accepted
derivation in all three on none": under lenient grading it is 2 of 20.

## 2. "86 of 100 TSNBench CBS cases reproduced"

*Where:* the status update of 6 December, `proto/REPORT.md` (section 7), `study/senior_pilot/STUDY.md`.

This count is **withdrawn**. It came from a rule that was too simple, compared with a fixed limit of
0.001 µs. A later version of the rule gives the published values of all 100 cases to six significant
digits. It was found by fitting, and the authors of TSNBench have not confirmed that it is their method.

## 3. The step checker of the prototype (L2)

*Where:* `proto/REPORT.md`.

The old checker accepts a step if its curve appears anywhere in a list of allowed curves. It cannot see
which server or flow the curve belongs to. It accepted 16 of 16 faulty derivations that were built to
test this (`study/senior_pilot/STUDY.md`). A new checker replaces it (`study/grader/`). It rejects all
of them, but it has its own weaknesses, which its README lists.

With the new checker, Luna's 60 numeric answers contain 12 valid derivations under strict grading, or 23
under lenient grading (plus 4 that are valid but loose), instead of 17. The two stronger models stay at
60 of 60.

## 4. What the data show about "right value, wrong proof"

The new checker graded 400 stored derivation answers: 304 of the prototype and 96 of the 12 harder tasks.
Of these, 327 are right (263 values or curves and 64 refusals). A right value often comes **without a
derivation that passes strict grading**. The checker found no wrong result in a step behind a right
answer. But 150 of the 327 have at least one step that it could not check, and it does not read the
explanations. So the data do not show how often a right value hides wrong reasoning.

No network calculus expert has checked these results yet.
