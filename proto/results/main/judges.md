## L4: checkers against known truth (40 gold derivations: 20 valid, 20 seeded faults)

| Checker | Accuracy | Faults caught (recall) | False alarms on valid | Precision | First wrong step correct | Error code correct |
|---|---|---|---|---|---|---|
| L2 (deterministic) | 100% | 20/20 | 0/20 | 1.00 | – | – |
| codex judge | 100% | 20/20 | 0/20 | 1.00 | 20/20 | 17/20 |
| neon judge | 100% | 20/20 | 0/20 | 1.00 | 20/20 | 17/20 |

Per seeded error code (faults caught):

| Code | n | L2 (deterministic) | codex judge | neon judge |
|---|---|---|---|---|
| E2 | 2 | 2/2 | 2/2 | 2/2 |
| E3 | 8 | 8/8 | 8/8 | 8/8 |
| E4 | 5 | 5/5 | 5/5 | 5/5 |
| E5 | 2 | 2/2 | 2/2 | 2/2 |
| E9 | 3 | 3/3 | 3/3 | 3/3 |

## L4: agreement on natural model answers (no ground truth)

30 natural answers: 15 drawn from the 27 answers the build-time L2 flagged, plus 15 drawn from the 153 it passed (flaws over-represented; not a random sample).

| Pair | n (both decided) | Raw agreement | Cohen's κ | Gwet's AC1 | PABAK |
|---|---|---|---|---|---|
| L2 vs codex | 30 | 93% | 0.87 | 0.87 | 0.87 |
| L2 vs neon | 30 | 100% | 1.00 | 1.00 | 1.00 |
| codex vs neon | 30 | 93% | 0.87 | 0.87 | 0.87 |

Gold-set agreement statistics (vs truth):

| Checker | Cohen's κ | Gwet's AC1 | PABAK |
|---|---|---|---|
| L2 (deterministic) | 1.00 | 1.00 | 1.00 |
| codex judge | 1.00 | 1.00 | 1.00 |
| neon judge | 1.00 | 1.00 | 1.00 |

Natural answers where the three checkers disagree: 2 → listed for adjudication in judges/disagreements.md
