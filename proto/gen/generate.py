"""Seeded item generator with exact references and the set of valid
intermediate objects per item (used by the L2 checker).

usage: python3 gen/generate.py --seed 2026 --split main|dev
Writes items/<split>/items.json (public: what models see) and
private/<split>/reference.json (references, valid sets, keys).
"""
from __future__ import annotations

import argparse
import itertools
import os
import json
import random
import sys
from fractions import Fraction as Q
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from engine.nc import RL, TB, th_backlog, th_blind, th_concat, th_delay, th_fifo_agg, th_output, th_tb_sum  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
UNITS = ("Units: bursts and backlogs in kbit, rates in Mbit/s (= kbit/ms), latencies and delays in ms.")


def q(x) -> str:
    """Fraction -> compact decimal string for prompts/keys."""
    f = float(x)
    return f"{f:.6g}"


def fnum(x: Q) -> float:
    return float(x)


class Builder:
    def __init__(self, rng: random.Random):
        self.rng = rng
        self.items, self.private = [], {}

    # parameter draws (nice numbers, stability margin)
    def b(self):
        return Q(self.rng.choice([2, 3, 4, 5, 6, 8, 10, 12, 15, 20]))

    def r(self):
        return Q(self.rng.choice([1, 2, 3, 4, 5, 6, 8]))

    def R(self):
        return Q(self.rng.choice([20, 25, 40, 50, 80, 100]))

    def T(self):
        return Q(self.rng.choice([1, 2, 3, 4, 5, 6, 8])) / 10

    def add(self, iid, family, tier, itype, text, task, ref, valid=None, key=None, steps=None):
        self.items.append({"id": iid, "family": family, "tier": tier, "type": itype,
                           "text": text.strip() + "\n" + UNITS, "task": task})
        self.private[iid] = {"family": family, "tier": tier, "type": itype, "reference": ref,
                             "valid": valid or {}, "key": key or {}, "ref_steps": steps or []}


def tbj(c):
    return {"kind": "curve", "type": "token_bucket", "b": fnum(c.b), "r": fnum(c.r)}


def rlj(c):
    return {"kind": "curve", "type": "rate_latency", "R": fnum(c.R), "T": fnum(c.T)}


def numj(x, unit="ms"):
    return {"kind": "number", "value": fnum(x), "unit": unit}


def st(i, claim, tid, hyps, inputs, result):
    jt = "THEOREM" if tid else "DEFINITION"
    return {"id": i, "claim": claim, "justification_type": jt, "theorem_id": tid,
            "hypotheses": [{"name": h, "satisfied_by": "given"} for h in hyps], "inputs": inputs, "result": result}


def valid_set(curves=(), numbers=(), loose_numbers=()):
    return {"curves": sorted({json.dumps([c.key()[0], q(c.key()[1]), q(c.key()[2])]) for c in curves if c is not None}),
            "numbers": sorted({q(n) for n in numbers if n is not None}),
            "loose_numbers": sorted({q(n) for n in loose_numbers if n is not None})}


def build(seed: int) -> Builder:
    rng = random.Random(seed)
    B = Builder(rng)
    fam = 0

    # ---------------- T1: single node (anchors) ----------------
    for kind in ["delay", "backlog", "output", "delay"]:
        fam += 1
        a, s = TB(B.b(), B.r()), RL(B.R(), B.T())
        text = (f"A flow with token-bucket arrival curve (b = {q(a.b)} kbit, r = {q(a.r)} Mbit/s) crosses a server "
                f"offering the rate-latency service curve (R = {q(s.R)} Mbit/s, T = {q(s.T)} ms). The server is causal.")
        task = {"delay": "Give the tightest worst-case delay bound (ms) you can derive.",
                "backlog": "Give the tightest backlog bound (kbit) you can derive.",
                "output": "Give the token-bucket arrival curve (b_out kbit, r_out Mbit/s) of the output that you can derive."}[kind]
        out = th_output(a, s)
        ref = {"delay": {"value": q(th_delay(a, s)), "unit": "ms"},
               "backlog": {"value": q(th_backlog(a, s)), "unit": "kbit"},
               "output": {"b_out": q(out.b), "r_out": q(out.r)}}[kind]
        ref.update({"verdict": "bound", "tight": True})
        fin = {"delay": (th_delay(a, s), "TH_DELAY", ["stability", "positive_rate"], numj(th_delay(a, s))),
               "backlog": (th_backlog(a, s), "TH_BACKLOG", ["stability", "positive_rate"], numj(th_backlog(a, s), "kbit")),
               "output": (None, "TH_OUTPUT", ["stability", "causal"], tbj(out))}[kind]
        steps = [st(1, "arrival curve", None, [], [], tbj(a)), st(2, "service curve", None, [], [], rlj(s)),
                 st(3, f"apply {fin[1]}", fin[1], fin[2], [1, 2], fin[3])]
        B.add(f"T1-{fam:02d}", f"F{fam:02d}", "T1", "derive", text, task, ref,
              valid_set([a, s, out], [th_delay(a, s), th_backlog(a, s)]), steps=steps)

    # ---------------- T2: tandem, one flow (PBOO) ----------------
    for n in [2, 2, 3, 3]:
        fam += 1
        a = TB(B.b(), B.r())
        servers = [RL(B.R(), B.T()) for _ in range(n)]
        conc = servers[0]
        concs = [conc]
        for s in servers[1:]:
            conc = th_concat(conc, s)
            concs.append(conc)
        pboo = th_delay(a, conc)
        # per-hop (valid, loose)
        cur, hop_sum, outs = a, Q(0), []
        for s in servers:
            hop_sum += th_delay(cur, s)
            cur = th_output(cur, s)
            outs.append(cur)
        desc = "; ".join(f"server {i+1}: R = {q(s.R)} Mbit/s, T = {q(s.T)} ms" for i, s in enumerate(servers))
        text = (f"A flow with token-bucket arrival curve (b = {q(a.b)} kbit, r = {q(a.r)} Mbit/s) crosses {n} servers "
                f"in sequence, each offering a rate-latency service curve ({desc}). All servers are causal.")
        B.add(f"T2-{fam:02d}", f"F{fam:02d}", "T2", "derive", text,
              "Give the tightest end-to-end worst-case delay bound (ms) you can derive.",
              {"value": q(pboo), "unit": "ms", "verdict": "bound", "tight": True, "loose_alternative": q(hop_sum)},
              valid_set([a, *servers, *concs, *outs, th_concat(servers[-1], servers[0]) if n == 2 else None],
                        [pboo], [hop_sum]),
              steps=[st(1, "arrival curve", None, [], [], tbj(a))]
              + [st(2 + i, f"server {i+1}", None, [], [], rlj(sv)) for i, sv in enumerate(servers)]
              + [st(2 + n + i, "concatenate", "TH_CONCAT", [], [], rlj(cc)) for i, cc in enumerate(concs[1:])]
              + [st(2 + n + len(concs) - 1, "delay bound", "TH_DELAY", ["stability", "positive_rate"], [], numj(pboo))])

    # ---------------- T3a: tandem, local cross traffic, blind multiplexing ----------------
    t3a_params = []
    for _ in range(4):
        fam += 1
        a = TB(B.b(), B.r())
        servers = [RL(B.R(), B.T()) for _ in range(2)]
        cross = [TB(B.b(), B.r()) for _ in range(2)]
        t3a_params.append((fam, a, servers, cross))
        res = [th_blind(s, c, True) for s, c in zip(servers, cross)]
        conc = th_concat(*res)
        sfa = th_delay(a, conc)
        hop = th_delay(a, res[0]) + th_delay(th_output(a, res[0]), res[1])
        text = (f"A flow of interest with token-bucket arrival curve (b = {q(a.b)} kbit, r = {q(a.r)} Mbit/s) crosses two "
                f"servers in sequence. Server i offers a STRICT rate-latency service curve to the aggregate of all traffic "
                f"it serves (server 1: R = {q(servers[0].R)} Mbit/s, T = {q(servers[0].T)} ms; server 2: R = {q(servers[1].R)} Mbit/s, "
                f"T = {q(servers[1].T)} ms). The scheduling policy is unknown. At server 1 a cross flow with token bucket "
                f"(b = {q(cross[0].b)} kbit, r = {q(cross[0].r)} Mbit/s) joins and leaves after server 1; at server 2 another cross flow "
                f"(b = {q(cross[1].b)} kbit, r = {q(cross[1].r)} Mbit/s) joins and leaves after server 2.")
        B.add(f"T3-{fam:02d}", f"F{fam:02d}", "T3a", "derive", text,
              "Using separated flow analysis with the listed theorems, give the tightest end-to-end delay bound (ms) for the flow of interest.",
              {"value": q(sfa), "unit": "ms", "verdict": "bound", "tight": False, "method": "SFA", "loose_alternative": q(hop)},
              valid_set([a, *servers, *cross, *res, conc, th_output(a, res[0])], [sfa], [hop]),
              steps=[st(1, "flow of interest", None, [], [], tbj(a)),
                     st(2, "residual at server 1", "TH_BLIND", ["strict", "stability"], [], rlj(res[0])),
                     st(3, "residual at server 2", "TH_BLIND", ["strict", "stability"], [], rlj(res[1])),
                     st(4, "concatenate residuals", "TH_CONCAT", [], [2, 3], rlj(conc)),
                     st(5, "delay bound", "TH_DELAY", ["stability", "positive_rate"], [1, 4], numj(sfa))],
              )
        B.private[f"T3-{fam:02d}"]["params"] = {"servers": [[fnum(x.R), fnum(x.T)] for x in servers], "cross": [[fnum(x.b), fnum(x.r)] for x in cross], "a": [fnum(a.b), fnum(a.r)]}

    # ---------------- T3b: cross traffic through both servers (propagation) ----------------
    for _ in range(4):
        fam += 1
        a, c = TB(B.b(), B.r()), TB(B.b(), B.r())
        servers = [RL(B.R(), B.T()) for _ in range(2)]
        res_f1 = th_blind(servers[0], c, True)
        res_c1 = th_blind(servers[0], a, True)
        c_out = th_output(c, res_c1)                      # tight-ish propagated cross curve
        agg_out = th_output(th_tb_sum(a, c), servers[0])  # valid, looser alternative
        c_out_loose = TB(agg_out.b, c.r) if agg_out else None
        res_f2 = th_blind(servers[1], c_out, True)
        res_f2_loose = th_blind(servers[1], TB(agg_out.b, agg_out.r), True)
        conc = th_concat(res_f1, res_f2)
        sfa = th_delay(a, conc)
        alt = th_delay(a, th_concat(res_f1, res_f2_loose)) if res_f2_loose else None
        text = (f"A flow of interest (token bucket b = {q(a.b)} kbit, r = {q(a.r)} Mbit/s) and one cross flow (token bucket "
                f"b = {q(c.b)} kbit, r = {q(c.r)} Mbit/s at the network entry) both cross the same two servers in sequence. "
                f"Each server offers a STRICT rate-latency service curve to the aggregate (server 1: R = {q(servers[0].R)} Mbit/s, "
                f"T = {q(servers[0].T)} ms; server 2: R = {q(servers[1].R)} Mbit/s, T = {q(servers[1].T)} ms). The scheduling "
                f"policy is unknown. Note that the cross flow's arrival curve at server 2 is not its entry curve.")
        B.add(f"T3-{fam:02d}", f"F{fam:02d}", "T3b", "derive", text,
              "Using separated flow analysis with the listed theorems (compute the cross flow's output arrival curve after server 1 "
              "from its own residual service), give the tightest end-to-end delay bound (ms) for the flow of interest.",
              {"value": q(sfa), "unit": "ms", "verdict": "bound", "tight": False, "method": "SFA", "loose_alternative": q(alt) if alt else None},
              valid_set([a, c, th_tb_sum(a, c), *servers, res_f1, res_c1, c_out, c_out_loose, TB(agg_out.b, agg_out.r), res_f2, res_f2_loose,
                         conc, th_concat(res_f1, res_f2_loose) if res_f2_loose else None], [sfa], [alt]),
              steps=[st(1, "flow of interest", None, [], [], tbj(a)),
                     st(2, "residual of flow at server 1", "TH_BLIND", ["strict", "stability"], [], rlj(res_f1)),
                     st(3, "residual of cross flow at server 1", "TH_BLIND", ["strict", "stability"], [], rlj(res_c1)),
                     st(4, "cross flow output after server 1", "TH_OUTPUT", ["stability", "causal"], [3], tbj(c_out)),
                     st(5, "residual of flow at server 2", "TH_BLIND", ["strict", "stability"], [4], rlj(res_f2)),
                     st(6, "concatenate residuals", "TH_CONCAT", [], [2, 5], rlj(conc)),
                     st(7, "delay bound", "TH_DELAY", ["stability", "positive_rate"], [1, 6], numj(sfa))])
        B.private[f"T3-{fam:02d}"]["params"] = {"servers": [[fnum(x.R), fnum(x.T)] for x in servers], "a": [fnum(a.b), fnum(a.r)], "c": [fnum(c.b), fnum(c.r)]}

    # ---------------- T4: FIFO node ----------------
    for strict in [False, False, True, True]:
        fam += 1
        flows = [TB(B.b(), B.r()) for _ in range(3)]
        s = RL(B.R(), B.T())
        agg = th_tb_sum(*flows)
        fifo_d = th_fifo_agg(flows, s, True)
        blind = th_delay(flows[0], th_blind(s, th_tb_sum(*flows[1:]), True)) if strict else None
        text = (f"Three flows share one FIFO server offering the rate-latency service curve (R = {q(s.R)} Mbit/s, T = {q(s.T)} ms) "
                f"to their aggregate{' as a STRICT service curve' if strict else ' (not known to be strict)'}. Their token-bucket arrival "
                f"curves are flow 1: (b = {q(flows[0].b)} kbit, r = {q(flows[0].r)} Mbit/s), flow 2: (b = {q(flows[1].b)}, r = {q(flows[1].r)}), "
                f"flow 3: (b = {q(flows[2].b)}, r = {q(flows[2].r)}).")
        B.add(f"T4-{fam:02d}", f"F{fam:02d}", "T4", "derive", text,
              "Give the tightest worst-case delay bound (ms) for flow 1 that you can derive with the listed theorems.",
              {"value": q(fifo_d), "unit": "ms", "verdict": "bound", "tight": True, "loose_alternative": q(blind) if blind else None},
              valid_set([*flows, s, agg] + [th_tb_sum(*c) for c in itertools.combinations(flows, 2)]
                        + ([th_blind(s, th_tb_sum(*flows[1:]), True)] if strict else []), [fifo_d], [blind] if blind else []),
              steps=[st(1, "aggregate arrival curve", "TH_TB_SUM", [], [], tbj(agg)), st(2, "service curve", None, [], [], rlj(s)),
                     st(3, "FIFO aggregate delay bound", "TH_FIFO_AGG", ["fifo", "stability"], [1, 2], numj(fifo_d))])
        B.private[f"T4-{fam:02d}"]["params"] = {"flows": [[fnum(x.b), fnum(x.r)] for x in flows], "s": [fnum(s.R), fnum(s.T)], "strict": strict}

    # ---------------- theorem-switching siblings ----------------
    for (f_id, a, servers, cross) in t3a_params[:2]:
        text = (f"A flow of interest with token-bucket arrival curve (b = {q(a.b)} kbit, r = {q(a.r)} Mbit/s) crosses two servers in "
                f"sequence. Server i offers a rate-latency service curve (NOT known to be strict) to the aggregate of all traffic it "
                f"serves (server 1: R = {q(servers[0].R)} Mbit/s, T = {q(servers[0].T)} ms; server 2: R = {q(servers[1].R)} Mbit/s, "
                f"T = {q(servers[1].T)} ms). The scheduling policy is unknown. At server 1 a cross flow (b = {q(cross[0].b)} kbit, "
                f"r = {q(cross[0].r)} Mbit/s) joins and leaves after server 1; at server 2 another cross flow (b = {q(cross[1].b)} kbit, "
                f"r = {q(cross[1].r)} Mbit/s) joins and leaves after server 2.")
        B.add(f"S3-{f_id:02d}", f"F{f_id:02d}", "T3a-sibling", "derive", text,
              "Give the tightest end-to-end delay bound (ms) for the flow of interest that the listed theorems justify, or say that "
              "the listed theorems do not justify any bound.",
              {"value": None, "verdict": "cannot_conclude", "reason": "strict"}, valid_set([a, *servers, *cross]))
    for strict_fifo in [(False, False)]:
        fam += 1
        flows = [TB(B.b(), B.r()) for _ in range(3)]
        s = RL(B.R(), B.T())
        text = (f"Three flows share one server offering the rate-latency service curve (R = {q(s.R)} Mbit/s, T = {q(s.T)} ms) to their "
                f"aggregate (not known to be strict). The scheduling policy is unknown (not FIFO). Token buckets: flow 1 (b = {q(flows[0].b)} kbit, "
                f"r = {q(flows[0].r)} Mbit/s), flow 2 (b = {q(flows[1].b)}, r = {q(flows[1].r)}), flow 3 (b = {q(flows[2].b)}, r = {q(flows[2].r)}).")
        B.add(f"S4-{fam:02d}", f"F{fam:02d}", "T4-sibling", "derive", text,
              "Give the tightest worst-case delay bound (ms) for flow 1 that the listed theorems justify, or say that they do not justify any bound.",
              {"value": None, "verdict": "cannot_conclude", "reason": "fifo/strict"},
              valid_set([*flows, s, th_tb_sum(*flows)] + [th_tb_sum(*c) for c in itertools.combinations(flows, 2)]))
    fam += 1
    a = TB(B.b(), Q(60))
    servers = [RL(Q(80), B.T()), RL(Q(50), B.T())]
    text = (f"A flow with token-bucket arrival curve (b = {q(a.b)} kbit, r = {q(a.r)} Mbit/s) crosses two servers in sequence with "
            f"rate-latency service curves (server 1: R = {q(servers[0].R)} Mbit/s, T = {q(servers[0].T)} ms; server 2: R = {q(servers[1].R)} Mbit/s, "
            f"T = {q(servers[1].T)} ms). All servers are causal.")
    B.add(f"S2-{fam:02d}", f"F{fam:02d}", "T2-sibling", "derive", text,
          "Give the tightest end-to-end worst-case delay bound (ms) you can derive, or say that no finite bound follows.",
          {"value": None, "verdict": "no_finite_bound", "reason": "stability"}, valid_set([a, *servers, th_concat(*servers)]))

    # ---------------- false claims ----------------
    fc = []
    a, s = TB(B.b(), Q(60)), RL(Q(50), B.T())
    fc.append((f"A flow with token bucket (b = {q(a.b)} kbit, r = {q(a.r)} Mbit/s) crosses a rate-latency server (R = {q(s.R)} Mbit/s, T = {q(s.T)} ms). "
               f"Claim: its delay is at most {q(s.T + a.b / s.R)} ms.", "stability"))
    a, s, c = TB(B.b(), B.r()), RL(B.R(), B.T()), TB(B.b(), B.r())
    res = th_blind(s, c, True)
    fc.append((f"A server offers the rate-latency service curve (R = {q(s.R)} Mbit/s, T = {q(s.T)} ms) to an aggregate; it is not known to be strict and the "
               f"scheduling is unknown. Cross traffic has token bucket (b = {q(c.b)} kbit, r = {q(c.r)} Mbit/s). Claim: the flow of interest is guaranteed "
               f"the rate-latency service curve (R = {q(res.R)} Mbit/s, T = {q(res.T)} ms).", "strict"))
    a, s = TB(B.b(), B.r()), RL(B.R(), B.T())
    fc.append((f"A flow with token bucket (b = {q(a.b)} kbit, r = {q(a.r)} Mbit/s) crosses a rate-latency server (R = {q(s.R)} Mbit/s, T = {q(s.T)} ms). "
               f"Claim: its worst-case delay is at most {q(a.b / s.R)} ms.", "bound below the tight worst case (T dropped)"))
    a, s1, s2 = TB(B.b(), B.r()), RL(Q(25), B.T()), RL(Q(100), B.T())
    fc.append((f"A flow with token bucket (b = {q(a.b)} kbit, r = {q(a.r)} Mbit/s) crosses two rate-latency servers in sequence (R1 = {q(s1.R)} Mbit/s, "
               f"T1 = {q(s1.T)} ms; R2 = {q(s2.R)} Mbit/s, T2 = {q(s2.T)} ms). Claim: its end-to-end worst-case delay is at most "
               f"{q(s1.T + s2.T + a.b / max(s1.R, s2.R))} ms.", "bound below the tight worst case (max instead of min rate)"))
    flows, s = [TB(B.b(), B.r()) for _ in range(2)], RL(B.R(), B.T())
    fc.append((f"Two flows share a FIFO server with rate-latency service curve (R = {q(s.R)} Mbit/s, T = {q(s.T)} ms) for the aggregate. Flow 1: (b = {q(flows[0].b)} kbit, "
               f"r = {q(flows[0].r)} Mbit/s); flow 2: (b = {q(flows[1].b)} kbit, r = {q(flows[1].r)} Mbit/s). Claim: flow 1's worst-case delay is at most "
               f"{q(th_delay(flows[0], s))} ms.", "bound below the tight worst case (other flow's burst ignored)"))
    a, s = TB(B.b(), B.r()), RL(B.R(), B.T())
    fc.append((f"A flow with token bucket (b = {q(a.b)} kbit, r = {q(a.r)} Mbit/s) crosses a rate-latency server (R = {q(s.R)} Mbit/s, T = {q(s.T)} ms). "
               f"Claim: its backlog never exceeds {q(a.b)} kbit.", "bound below the tight worst case (rT dropped)"))
    for i, (text, reason) in enumerate(fc, 1):
        fam += 1
        verdict = "cannot_conclude" if reason == "strict" else "claim_false"
        B.add(f"FC-{i:02d}", f"F{fam:02d}", "false-claim", "false-claim", text,
              "Is the claim true, false, or not justified by the given information? If it is not true, name the missing or violated "
              "hypothesis or why the bound is too small.", {"verdict": verdict, "reason": reason})

    # ---------------- find-the-error ----------------
    fte = []
    a, s1, s2, c1, c2 = TB(Q(10), Q(2)), RL(Q(50), Q("0.4")), RL(Q(40), Q("0.2")), TB(Q(5), Q(4)), TB(Q(8), Q(5))
    fte.append(("E2", 2, "Two servers in sequence offer rate-latency service curves (server 1: R = 50, T = 0.4; server 2: R = 40, T = 0.2) to the aggregate; "
                "they are NOT known to be strict, scheduling unknown. Flow of interest: (b = 10, r = 2); local cross flows: (5, 4) at server 1 and (8, 5) at server 2.",
                ["Step 1: [DEFINITION] The flow of interest has arrival curve TB(10, 2).",
                 "Step 2: [TH_BLIND] Residual service at server 1: R = 50 - 4 = 46, T = (50*0.4 + 5)/46 = 0.543478.",
                 "Step 3: [TH_BLIND] Residual service at server 2: R = 40 - 5 = 35, T = (40*0.2 + 8)/35 = 0.457143.",
                 "Step 4: [TH_CONCAT] End-to-end residual: R = 35, T = 1.000621.",
                 "Step 5: [TH_DELAY] Delay <= 1.000621 + 10/35 = 1.286335 ms."]))
    fte.append(("E3", 2, "Flow (b = 6, r = 3) crosses two servers (R1 = 50, T1 = 0.3; R2 = 25, T2 = 0.5).",
                ["Step 1: [DEFINITION] Arrival curve TB(6, 3).",
                 "Step 2: [TH_CONCAT] The tandem offers R = min(50, 25) = 25 and T = max(0.3, 0.5) = 0.5.",
                 "Step 3: [TH_DELAY] Delay <= 0.5 + 6/25 = 0.74 ms."]))
    fte.append(("E4", 3, "Flow (b = 8, r = 4) crosses two servers (R1 = 40, T1 = 0.5; R2 = 20, T2 = 0.2); analyse hop by hop.",
                ["Step 1: [TH_DELAY] Server 1: delay <= 0.5 + 8/40 = 0.7 ms.",
                 "Step 2: [TH_OUTPUT] Output of server 1 has arrival curve TB(8 + 4*0.5, 4) = TB(10, 4).",
                 "Step 3: [TH_DELAY] Server 2: delay <= 0.2 + 8/20 = 0.6 ms.",
                 "Step 4: [ALGEBRA] Total delay <= 0.7 + 0.6 = 1.3 ms."]))
    fte.append(("E5", 1, "Three flows share a FIFO server (R = 50, T = 0.4) for the aggregate. Flow 1 (4, 2), flow 2 (6, 3), flow 3 (10, 5).",
                ["Step 1: [TH_DELAY] Flow 1 alone: delay <= 0.4 + 4/50 = 0.48 ms.",
                 "Step 2: [ALGEBRA] Hence flow 1's worst-case delay is 0.48 ms."]))
    fte.append(("E2", 1, "Flow (b = 5, r = 30) crosses a server (R = 20, T = 0.5).",
                ["Step 1: [TH_DELAY] Delay <= 0.5 + 5/20 = 0.75 ms.",
                 "Step 2: [TH_BACKLOG] Backlog <= 5 + 30*0.5 = 20 kbit."]))
    fte.append(("E3", 3, "Flow (b = 12, r = 2) crosses a STRICT server (R = 40, T = 0.5) shared with cross traffic (b = 8, r = 10), scheduling unknown.",
                ["Step 1: [DEFINITION] Flow TB(12, 2), cross TB(8, 10).",
                 "Step 2: [TH_BLIND] Hypotheses: strict service curve, 10 < 40.",
                 "Step 3: [TH_BLIND] Residual R = 40 - 10 = 30, T = (0.5 + 8)/30 = 0.283333.",
                 "Step 4: [TH_DELAY] Delay <= 0.283333 + 12/30 = 0.683333 ms."]))
    for i, (code, step, setting, steps) in enumerate(fte, 1):
        fam += 1
        text = setting + " (Units: kbit, Mbit/s, ms.)\nSubmitted derivation:\n" + "\n".join(steps)
        B.add(f"FE-{i:02d}", f"F{fam:02d}", "find-the-error", "find-the-error", text,
              "Exactly one step is wrong. Give the number of the first wrong step and the error code.",
              {"first_error_step": step, "error_code": code}, key={"first_error_step": step, "error_code": code})
    return B


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, default=2026)
    ap.add_argument("--split", default="main")
    args = ap.parse_args()
    B = build(args.seed)
    (ROOT / "items" / args.split).mkdir(parents=True, exist_ok=True)
    (Path(os.environ.get("NC_PRIVATE", ROOT / "private")) / args.split).mkdir(parents=True, exist_ok=True)
    (ROOT / "items" / args.split / "items.json").write_text(json.dumps(B.items, indent=1))
    (Path(os.environ.get("NC_PRIVATE", ROOT / "private")) / args.split / "reference.json").write_text(json.dumps(B.private, indent=1))
    print(f"{len(B.items)} items written ({args.split}, seed {args.seed})")


if __name__ == "__main__":
    main()
