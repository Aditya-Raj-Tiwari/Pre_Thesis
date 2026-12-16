# Lean proof results

All one-shot files were written before any compilation. The counts below cover
`lake env lean proto/l3/sol-medium/repair/pK.lean`.

| Proposition | Judgement | Compiles used | Final status |
| --- | --- | ---: | --- |
| p1 | True | 1 | Proof compiled |
| p2 | True | 2 | Proof compiled |
| p3 | True | 1 | Proof compiled with a deprecation warning for `if_neg` |
| p4 | True | 1 | Proof compiled |
| p5 | True | 2 | Proof compiled |
| p6 | True | 1 | Proof compiled |
| p7 | True | 2 | Proof compiled |
| p8 | False | 1 | Counterexample compiled |
| p9 | False | 1 | Counterexample compiled |

The files for p1 through p7 also import `NCProofs.NC.Statements`, which
defines those propositions. `NCProofs.NC.FalseStatements` imports only
`NCProofs.NC.Core`.
