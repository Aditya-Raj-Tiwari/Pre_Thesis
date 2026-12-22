# Grader v2: step-recomputation checker for network calculus derivations

`grade.py` takes a problem instance and a structured derivation in the prototype's
answer schema (`proto/prompts/system_names.md`). It checks the derivation step by step,
using exact fractions. Each step must be a correct conclusion of the theorem it cites,
drawn from the closed list (`TH_DELAY`, `TH_BACKLOG`, `TH_OUTPUT`, `TH_CONCAT`,
`TH_BLIND`, `TH_FIFO_AGG`, `TH_TB_SUM`). Its premises must be given data or results of
earlier steps, and its hypotheses must hold. The final answer must be one of the
facts the steps establish.

It replaces the prototype's L2 check (`proto/check/score.py`). That check only asked
whether each stated curve appeared somewhere in a list of allowed curves, so it could
not tell *which* server or flow a curve belonged to. It accepted 16 of 16 decoys built
for this (see `study/senior_pilot/audit_legacy.py`). Grader v2 rejects all 16, each at
the step that was changed. The [REPORT](REPORT.md) has the evidence.

## Files

| File | What it does |
|---|---|
| `grade.py` | The checker: proof state, theorem enumerators, diagnosis, verdicts, command-line tool |
| `instances.py` | Rebuilds the 24 + 24 prototype derive items as structured instances in `instances/`. It re-renders each text and checks it against the stored item, character by character |
| `instances/main.json`, `instances/dev.json` | The structured instances (no reference values) |
| `gold.py` | Known-truth sets built from the generator's reference derivations, and the confusion matrix |
| `regrade.py` | Re-grades all 448 stored prototype answers and compares them with the old L2 |
| `probe.py` | Grades the difficulty-probe answers in `study/tasks/probe/runs/`. These answers are not in the public repository, because they contain right results |
| `tests/test_grade.py` | 17 unit tests |
| `private/` | Per-answer outputs. Git-ignored, because they quote reference values |

## Instance format

```json
{"id": "P01",
 "servers": {"S1": {"R": "25", "T": "2/5", "strict": true, "fifo": false}, "...": {}},
 "flows": {"f": {"b": "6", "r": "4", "path": ["S1", "S2", "S3"]}, "c1": {"b": "12", "r": "8", "path": ["S2"]}},
 "foi": "f", "ask": "delay"}
```

- `ask` is one of `delay`, `backlog` (with `"at": server`) or `output` (the output arrival curve after the last server).
- Units are kbit, Mbit/s (= kbit/ms) and ms.
- Numbers may be strings such as `"2/5"`, so they stay exact.
- Each server offers its rate-latency curve to the aggregate of all flows that cross it.

## Run

```sh
python3 study/grader/grade.py study/grader/instances/main.json#T2-05 proto/runs/main/sol-medium/names/s1/T2-05.json
python3 study/grader/grade.py --batch study/grader/instances/main.json proto/runs/main/sol-medium/names/s1
python3 study/grader/grade.py ... --gaps allow --hyps ignore      # the lenient policy
python3 -m unittest discover -s study/grader/tests -v             # about 10 s
python3 study/grader/instances.py                                  # rebuild instances (checks every text)
python3 study/grader/gold.py                                       # known-truth confusion matrix
python3 study/grader/regrade.py                                    # re-grade the 448 prototype answers
python3 study/grader/probe.py                                      # grade the probe answers
```

Only the Python standard library is used. `gold.py`, `regrade.py` and the tests import
`proto/gen/generate.py` and call only `build(seed)`, which computes and writes nothing.

## Verdicts

| Verdict | Meaning |
|---|---|
| `VALID` | Every step checks. The final answer is established by the steps and equals the reference (the tightest bound the listed theorems give) |
| `VALID_LOOSE` | Every step checks. The answer is a sound bound, but looser than the reference (for example, per-hop sums) |
| `INVALID` | The first wrong step and an error code are reported. Codes: E1 wrong theorem, E2 violated hypothesis, E2_UNLISTED required hypothesis not listed, E3 wrong value or formula, E4 burst-propagation error, E5 cross traffic ignored, E9 unsound bound, GAP true result with unstated premises, TYPE wrong result type, UNSUPPORTED final answer not established |
| `UNDECIDED` | Nothing is wrong, but the answer rests on prose with no typed result, or on a theorem outside the list |
| `NO_DERIVATION` | A bound or a refusal with no checkable content |

There are two policy switches. The default is the strictest setting of both.

- `--gaps deny|allow`: are GAP and E1 errors, or accepted?
- `--hyps require|ignore`: is an unlisted required hypothesis an error, or accepted?

## Known weaknesses (added on 22 December 2026)

Harder tests after the report showed what the checker still gets wrong. None of this is fixed yet.

1. **It does not check explanations or formulas.** It ignores the text around a step, the cited inputs and the
   evidence given for a condition. It compares results. So a wrong formula passes if its value happens to be
   right. Example: after the right combined curve, a step that names the delay theorem and its condition and
   says 1 + 20/10 + 20/5 = 7 ms is accepted, also with strict grading. (The right step is 3 + 20/5 = 7 ms.)
2. **It accepts some wrong steps:** a changed unit (ms to s), a step that names neither its theorem nor its
   conditions, or a false extra step that cites a theorem outside the list.
3. **Its tolerance (at most 0.1%) can hide a small error.** A certificate would need exact numbers, or
   numbers that are rounded up.
4. **It rejects some correct derivations over form:** "stable" instead of "stability" (strict grading), or an
   extra correct line such as 100 - 8 = 92 (both policies).
5. **It accepts a correct refusal with a false reason.**
6. **Lenient grading can accept a single step that only states a bound,** if the number happens to match a
   possible result.
7. **It is slow on larger networks:** no result within 50 seconds when three flows share two servers end to
   end, or two flows share three.
8. **The reference is the best bound that the search finds.** A better one from the same list can exist, and
   on long chains the search can stop before it finds any.

## Limits

- It covers token-bucket arrival curves, rate-latency service curves, feed-forward
  paths, and the seven listed theorems. Nothing else.
- It reads claims only to see which servers they name. It does not parse
  intermediate numbers written in prose.
- The grader computes the reference from the instance. So anyone with a test
  instance can compute its answer, and a held-out test split must keep its
  instances private, not only its answers.
