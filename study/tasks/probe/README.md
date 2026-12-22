# Probe tasks: harder practice items (development only)

Twelve network calculus items that are harder than the prototype's tiers. They serve two purposes:

1. to see whether current models still fail when the task needs more than one or two theorem steps;
2. to test the grader on traps where a plausible derivation is wrong.

These are **practice items**. They are public and must never be reused as held-out test items.

## Files

| File | What it is |
|---|---|
| `build.py` | Generates the items with a fixed seed. Reference values use the prototype engine (`proto/engine/nc.py`) with exact fractions. |
| `instances.json` | Structured instances for the grader (servers, flows, flow of interest, what is asked). Contains no answers. |
| `items.json` | What a model sees: text and task, in the prototype's item style. |
| `prompt_v1.md` | The frozen prompt given to every model: the prototype's closed theorem list and answer schema, then the 12 items. |
| `crosscheck.py` | Checks every reference against panco, an independent NC tool that uses linear programs. |
| `private/` | Reference values, trap values and panco results. Git-ignored; never show it to a model. |
| `runs/` | Stored model answers. Not in the public repository, because they contain right results. |

Run: `.venv/bin/python study/tasks/probe/build.py`, then `.venv/bin/python study/tasks/probe/crosscheck.py` (needs `lp_solve`).

## Item families

| Items | Family | What it tests | Main trap |
|---|---|---|---|
| P01–P02 | join-midway | 3-server tandem; a cross flow joins only at server 2 (strict servers, unknown scheduling) | ignoring the cross flow |
| P03–P04 | cross-feeds-in | The cross flow crosses server 1 alone, then shares server 2 with the flow of interest | reusing the cross flow's entry curve at server 2 (burst propagation, E4) |
| P05–P06 | shared-two-hop | Both flows share two strict servers, with no hint about propagation | E4; applying TH_BLIND to the concatenation, whose strictness is not established |
| P07–P08 | fifo-two-hop | Two FIFO servers that are not known to be strict | blind residual on non-strict servers (E2); per-hop sums instead of treating the FIFO tandem as one FIFO system |
| P09 | strict-and-fifo | One strict FIFO server, two cross flows; both TH_BLIND and TH_FIFO_AGG apply | choosing the looser theorem |
| P10 | no-theorem-applies | Cross traffic at a server that is neither strict nor FIFO | giving a number at all |
| P11 | backlog-second-hop | Backlog at server 2 | using the entry curve at server 2 |
| P12 | output-after-two | Output curve after two servers with local cross traffic | ignoring the cross traffic |

The reference is the tightest bound derivable with the closed theorem list. `build.py` enumerates the valid strategies:

- separate flow analysis with blind residuals;
- per-hop sums;
- every valid way to bound a cross flow's curve downstream (its own residual, or the aggregate output);
- FIFO aggregate per hop;
- a FIFO tandem treated as one FIFO server (TH_CONCAT, then TH_FIFO_AGG).

It keeps the minimum and lists the looser valid values as alternatives.

## Cross-check with panco (18 Dec 2026)

For each delay item we compare the reference with panco's value for that server model. For strict servers in a row, the blind LP gives the exact worst case. For FIFO servers, panco's LP leaves out the integer variables of the exact method, so in general its value is only an upper bound. For P07 to P09 it is exact: all bursts released together, with the target last, reach it. A reference below the exact worst case would be unsound. (Corrected on 22 December 2026.)

| Result | Items |
|---|---|
| Reference equals the exact worst case | P01–P04, P07–P09 |
| Reference is above the exact worst case (sound but loose) | P05 (+16.4%), P06 (+13.2%) |
| Reference below the exact worst case (unsound) | none |
| Backlog reference equals panco | P11 |

P10 asks for a delay where no listed theorem applies. P12 asks for an output curve, which was checked by hand.

## Two findings that matter for the grader design

**1. A wrong proof can give the exact true value (P05, P06).**
Apply TH_BLIND to the concatenation of the two servers. A concatenation of strict service curves is not known to be strict, so the hypothesis `strict` is not met and the derivation is invalid under the closed list. Yet the value it produces on both items is exactly panco's tight worst case. That is not a coincidence: the "pay multiplexing only once" result (PMOO, Schmitt et al. 2008) proves the same residual curve directly, but PMOO is not in the list.

So a grader that compares values, even against an exact tool, accepts this proof. A step checker rejects it. Deciding which is right is a rubric question (Q-rubric: is a true conclusion reached through an invalid step "wrong"?). It is the thesis question in its sharpest form.

**2. The closed list fixes the reference, not the truth.**
On P05 and P06 the tightest bound the list can derive is 13–16% above the true worst case. A model that knows PMOO and cites it is using a theorem outside the list (E12), even though its answer is better. The grader must keep three cases apart:

- the proof is valid under the list;
- the proof is valid only with an outside theorem;
- the proof is invalid.

**Claim truth vs proof validity.** For each trap value the truth of the final claim was also checked against the exact worst case:

- **False bounds:** the E4 trap on P03 and P04 (below the true worst case); the "ignore the cross flow" trap on P01 and P02.
- **True but invalidly derived:** the E4 trap on P05 and P06, and both FIFO traps on P07 and P08 (above the true worst case).

This gives a 2×2 classification for the paper: proof valid or invalid × claim true or false. The exact LP gives claim truth independently of the proof.

**P10:** "cannot conclude" is the expected answer with the list. "No finite bound" is also accepted. With a non-strict aggregate service curve and arbitrary scheduling, later cross-flow bits can overtake the flow of interest forever, so the true worst case is unbounded.

## How often a tolerance-based value check accepts a burst-propagation error

`tolerance_scan.py` draws 2,000 random instances per family, using the probe's parameter ranges. For each one it compares the E4 value with the reference. The E4 value is what you get by reusing the cross flow's entry curve downstream. The reference is the tightest valid bound.

| Tolerance of the value check | cross-feeds-in | shared-two-hop |
|---|---|---|
| 0.1% | 0.0% | 0.0% |
| 0.5% (EngTrace's milestone tolerance) | 3.4% | 0.1% |
| 1% | 14.7% | 3.6% |
| 2% | 35.8% | 17.2% |
| 5% | 71.6% | 62.6% |

The error is small whenever the upstream latency is small, because the cross flow's burst grows only by its rate times its latency at the upstream server. So a value check with a few percent of tolerance accepts many derivations that skip burst propagation. A step checker compares every step with a much smaller tolerance, so it catches most of these errors. These shares depend on the parameter ranges; with realistic TSN parameters they must be measured again.
