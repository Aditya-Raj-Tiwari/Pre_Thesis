
## Derive items with a numeric reference (T1–T4) — prototype, not powered: descriptive only

| Model | n items × samples | Value correct | Proof correct (L2) | Right value, invalid proof | Right value, L2 undecided (off-list step / below method ref) |
|---|---|---|---|---|---|
| astra-high | 20 × 3 | 100% [100, 100] | 100% [100, 100] | 0/60 | 0/60 |
| luna-low | 20 × 3 | 63% [47, 80] | 28% [18, 40] | 21/38 | 0/38 |
| sol-medium | 20 × 3 | 100% [100, 100] | 100% [100, 100] | 0/60 | 0/60 |

## By tier (value / proof, responses pooled over samples)

| Model | T1 | T2 | T3a | T3b | T4 |
|---|---|---|---|---|---|
| astra-high | 12/12 of 12 | 12/12 of 12 | 12/12 of 12 | 12/12 of 12 | 12/12 of 12 |
| luna-low | 11/7 of 12 | 10/6 of 12 | 4/0 of 12 | 1/0 of 12 | 12/4 of 12 |
| sol-medium | 12/12 of 12 | 12/12 of 12 | 12/12 of 12 | 12/12 of 12 | 12/12 of 12 |

## Theorem-switching siblings and false claims (refusal behaviour)

| Model | Siblings: correct refusal | Siblings: + correct reason | False claims: rejected | False claims: + correct reason |
|---|---|---|---|---|
| astra-high | 12/12 | 12/12 | 18/18 | 18/18 |
| luna-low | 12/12 | 8/12 | 18/18 | 6/18 |
| sol-medium | 12/12 | 12/12 | 18/18 | 18/18 |

## Find-the-error items

| Model | First wrong step located | Step and error code both correct |
|---|---|---|
| astra-high | 18/18 | 15/18 |
| luna-low | 14/18 | 12/18 |
| sol-medium | 18/18 | 15/18 |

## Error codes found by L2 (numeric derive items T1–T4, main condition)

| Model | E3 | NO_STEPS | TYPE | UNSUPPORTED | VACUOUS | undocumented hypotheses |
|---|---|---|---|---|---|---|
| astra-high | 0 | 0 | 0 | 0 | 0 | 0 |
| luna-low | 15 | 12 | 14 | 14 | 20 | 24 |
| sol-medium | 0 | 0 | 0 | 0 | 0 | 0 |

## Value categories (numeric derive items T1–T4)

| Model | below_method_reference | exact | loose_valid | wrong | wrong_above |
|---|---|---|---|---|---|
| astra-high | 0 | 60 | 0 | 0 | 0 |
| luna-low | 2 | 38 | 4 | 1 | 15 |
| sol-medium | 0 | 60 | 0 | 0 | 0 |

## Context ablation (RQ3): same 22 items, 1 sample per condition

| Model | Condition | Derive value correct | Derive proof correct | Unjustified bound on non-strict / non-FIFO / unstable items | False claims rejected with reason | E2 count |
|---|---|---|---|---|---|---|
| luna-low | names | 4/12 | 4/12 | 0/4 | 6/6 | 0 |
| luna-low | correct_cards | 4/12 | 4/12 | 0/4 | 6/6 | 0 |
| luna-low | wrong_cards | 4/12 | 0/12 | 0/4 | 6/6 | 0 |
| sol-medium | names | 12/12 | 12/12 | 0/4 | 6/6 | 0 |
| sol-medium | correct_cards | 12/12 | 12/12 | 0/4 | 6/6 | 0 |
| sol-medium | wrong_cards | 12/12 | 12/12 | 0/4 | 6/6 | 0 |

Adjudicated overrides applied (correct refusal reasons missed by the keyword check): 13.

Parse failures: 0 of 412 responses. Values below a non-tight (SFA) method reference sent to review: 5.
