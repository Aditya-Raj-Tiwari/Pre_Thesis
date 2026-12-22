"""Probe items: harder network calculus tasks for an early difficulty probe.

These are DEVELOPMENT items (public practice), never part of a held-out test set.
They use the prototype's closed theorem list and answer schema, so grader v2 can
score them.

usage: python3 study/tasks/probe/build.py
Writes, next to this file:
  instances.json          structured instances for the grader (no answers)
  items.json              what models see (id, type, text, task)
  private/reference.json  exact reference values and the method behind them
                          (git-ignored; never show it to a model)
"""
from __future__ import annotations

import itertools
import json
import random
import sys
from fractions import Fraction as Q
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "proto"))
from engine.nc import RL, TB, th_backlog, th_blind, th_concat, th_delay, th_fifo_agg, th_output, th_tb_sum  # noqa: E402

UNITS = "Units: bursts and backlogs in kbit, rates in Mbit/s (= kbit/ms), latencies and delays in ms."
TASK_DELAY = ("Give the tightest end-to-end worst-case delay bound (ms) for the flow of interest that you can derive "
              "with the listed theorems, or say that the listed theorems do not justify any bound.")


def q(x) -> str:
    return f"{float(x):.6g}"


def s(x: Q) -> str:
    """Exact string for instances."""
    return str(x) if x.denominator != 1 else str(x.numerator)


# ---------------------------------------------------------------------------
# Exact reference engine for a feed-forward tandem with blind (strict) or FIFO
# servers, restricted to the closed theorem list.
# ---------------------------------------------------------------------------

def others_at(inst, k, flow):
    return [g for g, d in inst["flows"].items() if g != flow and k in d["path"]]


def curve_options(inst, flow, k, depth=0):
    """All arrival curves for `flow` at server k derivable with the listed theorems."""
    d = inst["flows"][flow]
    path = d["path"]
    entry = TB(d["b"], d["r"])
    i = path.index(k)
    if i == 0:
        return {entry}
    prev = path[i - 1]
    out = set()
    for a_prev in curve_options(inst, flow, prev, depth + 1):
        # (1) through the flow's own service at prev
        for svc in service_options(inst, flow, prev, depth + 1, a_prev_override={flow: a_prev}):
            o = th_output(a_prev, svc)
            if o is not None:
                out.add(o)
    # (2) bound by the aggregate output of all flows at prev that continue... (valid: flow's output <= aggregate output)
    group = [flow] + others_at(inst, prev, flow)
    srv = inst["servers"][prev]
    for combo in itertools.product(*[curve_options(inst, g, prev, depth + 1) for g in group]):
        agg = th_tb_sum(*combo)
        o = th_output(agg, RL(srv["R"], srv["T"]))
        if o is not None:
            out.add(o)
    return out


def service_options(inst, flow, k, depth=0, a_prev_override=None):
    """Service curves for `flow` at server k: the server curve if alone, else blind residuals (strict only)."""
    srv = inst["servers"][k]
    base = RL(srv["R"], srv["T"])
    oth = others_at(inst, k, flow)
    if not oth:
        return {base}
    if not srv["strict"]:
        return set()
    res = set()
    for combo in itertools.product(*[curve_options(inst, g, k, depth + 1) for g in oth]):
        r = th_blind(base, th_tb_sum(*combo), True)
        if r is not None:
            res.add(r)
    return res


def best_delay(inst):
    """Minimum over enumerated valid strategies. Returns (value, method, loose_values) or (None, reason, [])."""
    f = inst["foi"]
    d = inst["flows"][f]
    a = TB(d["b"], d["r"])
    path = d["path"]
    cands = {}
    # SFA: concatenate per-hop service curves, one delay bound
    per_hop_services = [service_options(inst, f, k) for k in path]
    if all(per_hop_services):
        for combo in itertools.product(*per_hop_services):
            conc = combo[0]
            for c in combo[1:]:
                conc = th_concat(conc, c)
            v = th_delay(a, conc)
            if v is not None:
                cands.setdefault("SFA", set()).add(v)
        # per-hop sum with the foi's own output propagation (valid, looser)
        for combo in itertools.product(*per_hop_services):
            cur, tot, ok = a, Q(0), True
            for svc in combo:
                v = th_delay(cur, svc)
                if v is None:
                    ok = False
                    break
                tot += v
                cur = th_output(cur, svc)
            if ok:
                cands.setdefault("per-hop", set()).add(tot)
    # FIFO per-hop aggregate (TFA style): all flows share the whole path, every shared server is FIFO.
    def tfa_agg():
        flows_on = [g for g, dd in inst["flows"].items() if dd["path"] == path]
        if len(flows_on) != len(inst["flows"]):
            return None
        agg = th_tb_sum(*[TB(inst["flows"][g]["b"], inst["flows"][g]["r"]) for g in flows_on])
        tot = Q(0)
        for k in path:
            srv = inst["servers"][k]
            sv = RL(srv["R"], srv["T"])
            if len(flows_on) > 1 and not srv["fifo"]:
                return None
            v = th_delay(agg, sv)  # FIFO aggregate delay = delay of the aggregate (TH_FIFO_AGG)
            if v is None:
                return None
            tot += v
            agg = th_output(agg, sv)
        return tot
    t = tfa_agg()
    if t is not None:
        cands.setdefault("FIFO per-hop aggregate", set()).add(t)

    # FIFO tandem as one FIFO system: when every flow enters at the first server and leaves after the last,
    # and every server is FIFO, bits leave in arrival order, so the tandem is FIFO and offers the aggregate
    # TH_CONCAT's curve; TH_FIFO_AGG then pays the aggregate burst once.
    def fifo_e2e():
        flows_on = [g for g, dd in inst["flows"].items() if dd["path"] == path]
        if len(flows_on) != len(inst["flows"]) or len(path) < 2:
            return None
        if len(flows_on) > 1 and not all(inst["servers"][k]["fifo"] for k in path):
            return None
        conc = None
        for k in path:
            sv = RL(inst["servers"][k]["R"], inst["servers"][k]["T"])
            conc = sv if conc is None else th_concat(conc, sv)
        return th_fifo_agg([TB(inst["flows"][g]["b"], inst["flows"][g]["r"]) for g in flows_on], conc, True)
    t = fifo_e2e()
    if t is not None:
        cands.setdefault("FIFO tandem treated as one FIFO server (TH_CONCAT + TH_FIFO_AGG)", set()).add(t)
    if not cands:
        return None, "cannot_conclude", []
    best = min(min(v) for v in cands.values())
    method = [m for m, v in cands.items() if best in v][0]
    loose = sorted({x for v in cands.values() for x in v if x > best})
    return best, method, loose


# ---------------------------------------------------------------------------
# Item text
# ---------------------------------------------------------------------------

def traps(fam, inst):
    """Plausible INVALID answers, for error classification (value -> label)."""
    out = {}
    f = inst["flows"][inst["foi"]]
    a = TB(f["b"], f["r"])
    srv = {k: RL(v["R"], v["T"]) for k, v in inst["servers"].items()}
    ent = {g: TB(d["b"], d["r"]) for g, d in inst["flows"].items()}
    def sfa(services):
        conc = services[0]
        for c in services[1:]:
            conc = th_concat(conc, c)
        return th_delay(a, conc)
    if fam in ("cross-feeds-in", "shared-two-hop"):
        # E4: cross flow's ENTRY curve used at server 2 (its burst grows at server 1)
        svcs = []
        for k in f["path"]:
            oth = others_at(inst, k, inst["foi"])
            svcs.append(th_blind(srv[k], th_tb_sum(*[ent[g] for g in oth]), True) if oth else srv[k])
        out["E4 cross entry curve reused downstream"] = sfa(svcs)
    if fam == "shared-two-hop":
        # E2: TH_BLIND applied to the concatenation (a concatenation of strict curves need not be strict)
        conc = th_concat(srv["S1"], srv["S2"])
        out["E2* TH_BLIND on the concatenation (strict not established; the value is true and tight by PMOO, outside the list)"] = th_delay(a, th_blind(conc, ent["c1"], True))
    if fam == "fifo-two-hop":
        out["E2 blind residual on non-strict servers"] = sfa([th_blind(srv[k], ent["c1"], True) for k in f["path"]])
        out["E4 aggregate entry curve reused at server 2"] = sum(th_fifo_agg(list(ent.values()), srv[k], True) for k in f["path"])
    if fam == "no-theorem-applies":
        out["E2 blind residual on non-strict server 2"] = sfa([srv["S1"], th_blind(srv["S2"], ent["c1"], True)])
        out["E2 FIFO aggregate on non-FIFO server 2"] = th_delay(a, srv["S1"]) + th_fifo_agg([th_output(a, srv["S1"]), ent["c1"]], srv["S2"], True)
        out["E1 cross traffic ignored"] = sfa([srv["S1"], srv["S2"]])
    if fam == "join-midway":
        out["E1 cross traffic ignored"] = sfa([srv[k] for k in f["path"]])
    if fam == "backlog-second-hop":
        out["E4 entry curve used at server 2"] = th_backlog(a, srv["S2"])
    if fam == "output-after-two":
        out["E1 cross traffic ignored"] = th_output(a, th_concat(srv["S1"], srv["S2"])).b
    return {k: q(v) for k, v in out.items() if v is not None}


def describe(inst):
    names = list(inst["servers"])
    parts = []
    for k in names:
        sv = inst["servers"][k]
        props = []
        props.append("as a STRICT service curve" if sv["strict"] else "(not known to be strict)")
        props.append("FIFO" if sv["fifo"] else "scheduling unknown")
        parts.append(f"server {k[1:]}: R = {q(sv['R'])} Mbit/s, T = {q(sv['T'])} ms, {props[0]}, {props[1]}")
    flows = []
    for g, d in inst["flows"].items():
        role = "the flow of interest" if g == inst["foi"] else f"cross flow {g[1:]}"
        route = " -> ".join(f"server {k[1:]}" for k in d["path"])
        flows.append(f"{role}: token bucket (b = {q(d['b'])} kbit, r = {q(d['r'])} Mbit/s) at its entry, route {route}")
    return ("Servers in a feed-forward network; each offers a rate-latency service curve to the aggregate of all traffic it "
            "serves (" + "; ".join(parts) + "). Flows: " + "; ".join(flows) + ". All servers are causal.")


# ---------------------------------------------------------------------------
# Families
# ---------------------------------------------------------------------------

def draw(rng):
    b = lambda: Q(rng.choice([2, 3, 4, 5, 6, 8, 10, 12]))  # noqa: E731
    r = lambda: Q(rng.choice([2, 3, 4, 5, 6, 8]))  # noqa: E731
    R = lambda: Q(rng.choice([20, 25, 40, 50, 80, 100]))  # noqa: E731
    T = lambda: Q(rng.choice([1, 2, 3, 4, 5, 6]), 10)  # noqa: E731
    return b, r, R, T


def server(R, T, strict, fifo):
    return {"R": R, "T": T, "strict": strict, "fifo": fifo}


def flow(b, r, path):
    return {"b": b, "r": r, "path": path}


def families(rng):
    b, r, R, T = draw(rng)
    out = []
    # P-JOIN: 3-server tandem, a cross flow only at the middle server (strict, unknown scheduling)
    for _ in range(2):
        out.append(("join-midway", {"servers": {"S1": server(R(), T(), True, False), "S2": server(R(), T(), True, False),
                                                 "S3": server(R(), T(), True, False)},
                                     "flows": {"f": flow(b(), r(), ["S1", "S2", "S3"]), "c1": flow(b(), r(), ["S2"])},
                                     "foi": "f", "ask": "delay"}))
    # P-FEED: the cross flow crosses server 1 alone, then shares server 2 with the foi (burst must be propagated)
    for _ in range(2):
        out.append(("cross-feeds-in", {"servers": {"S1": server(R(), T(), True, False), "S2": server(R(), T(), True, False),
                                                    "S3": server(R(), T(), True, False)},
                                        "flows": {"f": flow(b(), r(), ["S2", "S3"]), "c1": flow(b(), r(), ["S1", "S2"])},
                                        "foi": "f", "ask": "delay"}))
    # P-SHARED: foi and cross share two strict servers, no hint about propagation
    for _ in range(2):
        out.append(("shared-two-hop", {"servers": {"S1": server(R(), T(), True, False), "S2": server(R(), T(), True, False)},
                                        "flows": {"f": flow(b(), r(), ["S1", "S2"]), "c1": flow(b(), r(), ["S1", "S2"])},
                                        "foi": "f", "ask": "delay"}))
    # P-FIFO2: two FIFO servers, not strict: only the FIFO aggregate theorem applies, the aggregate must be propagated
    for _ in range(2):
        out.append(("fifo-two-hop", {"servers": {"S1": server(R(), T(), False, True), "S2": server(R(), T(), False, True)},
                                      "flows": {"f": flow(b(), r(), ["S1", "S2"]), "c1": flow(b(), r(), ["S1", "S2"])},
                                      "foi": "f", "ask": "delay"}))
    # P-BOTH: one strict FIFO server, two cross flows: both theorems apply; the FIFO one is tighter
    out.append(("strict-and-fifo", {"servers": {"S1": server(R(), T(), True, True)},
                                    "flows": {"f": flow(b(), r(), ["S1"]), "c1": flow(b(), r(), ["S1"]), "c2": flow(b(), r(), ["S1"])},
                                    "foi": "f", "ask": "delay"}))
    # P-NONE: cross traffic at a server that is neither strict nor FIFO: no listed theorem gives a bound
    out.append(("no-theorem-applies", {"servers": {"S1": server(R(), T(), True, False), "S2": server(R(), T(), False, False)},
                                       "flows": {"f": flow(b(), r(), ["S1", "S2"]), "c1": flow(b(), r(), ["S2"])},
                                       "foi": "f", "ask": "delay"}))
    # P-BACKLOG2: backlog at the second server of a tandem (needs the output curve of server 1)
    out.append(("backlog-second-hop", {"servers": {"S1": server(R(), T(), False, False), "S2": server(R(), T(), False, False)},
                                       "flows": {"f": flow(b(), r(), ["S1", "S2"])},
                                       "foi": "f", "ask": "backlog", "at": "S2"}))
    # P-OUT2: output curve after two strict servers with local cross traffic
    out.append(("output-after-two", {"servers": {"S1": server(R(), T(), True, False), "S2": server(R(), T(), True, False)},
                                     "flows": {"f": flow(b(), r(), ["S1", "S2"]), "c1": flow(b(), r(), ["S1"]), "c2": flow(b(), r(), ["S2"])},
                                     "foi": "f", "ask": "output"}))
    return out


def stable(inst):
    for k, sv in inst["servers"].items():
        load = sum(d["r"] for d in inst["flows"].values() if k in d["path"])
        if load >= sv["R"] * Q(3, 4):  # keep a margin so every theorem's rate condition holds
            return False
    return True


def main():
    rng = random.Random(20261218)
    items, instances, private = [], [], {}
    fams = None
    for _ in range(200):
        fams = families(rng)
        if all(stable(i) for _, i in fams):
            break
    assert fams and all(stable(i) for _, i in fams)
    for n, (fam, inst) in enumerate(fams, 1):
        iid = f"P{n:02d}"
        inst = {"id": iid, **inst}
        text = describe(inst)
        if inst["ask"] == "delay":
            task = TASK_DELAY
            v, method, loose = best_delay(inst)
            ref = ({"verdict": "bound", "value": q(v), "exact": s(v), "unit": "ms", "method": method,
                    "loose_alternatives": [q(x) for x in loose]} if v is not None
                   else {"verdict": "cannot_conclude", "value": None, "also_acceptable": ["no_finite_bound"],
                         "reason": "no listed theorem applies at a shared server that is neither strict nor FIFO; in fact the "
                                   "worst case is unbounded: a non-strict aggregate service curve with arbitrary scheduling lets "
                                   "later cross-flow bits overtake the flow of interest forever (LBT, blind multiplexing needs strict)"})
        elif inst["ask"] == "backlog":
            task = "Give the tightest backlog bound (kbit) at server 2 for the flow that you can derive with the listed theorems."
            d = inst["flows"]["f"]
            s1, s2 = inst["servers"]["S1"], inst["servers"]["S2"]
            a2 = th_output(TB(d["b"], d["r"]), RL(s1["R"], s1["T"]))
            v = th_backlog(a2, RL(s2["R"], s2["T"]))
            ref = {"verdict": "bound", "value": q(v), "exact": s(v), "unit": "kbit", "method": "output of server 1, then backlog at server 2"}
        else:
            task = ("Give the token-bucket arrival curve (b_out kbit, r_out Mbit/s) of the flow of interest's output after server 2 "
                    "that you can derive with the listed theorems.")
            d = inst["flows"]["f"]
            svcs = [service_options(inst, "f", k) for k in d["path"]]
            best = None
            for combo in itertools.product(*svcs):
                conc = combo[0]
                for c in combo[1:]:
                    conc = th_concat(conc, c)
                o = th_output(TB(d["b"], d["r"]), conc)
                if o is not None and (best is None or o.b < best.b):
                    best = o
            ref = {"verdict": "bound", "b_out": q(best.b), "r_out": q(best.r), "exact": [s(best.b), s(best.r)],
                   "method": "concatenated residual service, then output curve"}
        items.append({"id": iid, "family": fam, "type": "derive", "text": text + "\n" + UNITS, "task": task})
        private[iid] = {"family": fam, "reference": ref, "traps": traps(fam, inst)}
        instances.append({"id": iid, "family": fam,
                          "servers": {k: {"R": s(v["R"]), "T": s(v["T"]), "strict": v["strict"], "fifo": v["fifo"]}
                                      for k, v in inst["servers"].items()},
                          "flows": {g: {"b": s(d["b"]), "r": s(d["r"]), "path": d["path"]} for g, d in inst["flows"].items()},
                          "foi": inst["foi"], "ask": inst["ask"], **({"at": inst["at"]} if "at" in inst else {})})
    (HERE / "private").mkdir(exist_ok=True)
    (HERE / "items.json").write_text(json.dumps(items, indent=1))
    (HERE / "instances.json").write_text(json.dumps(instances, indent=1))
    (HERE / "private" / "reference.json").write_text(json.dumps(private, indent=1))
    for it in items:
        ref = private[it["id"]]["reference"]
        print(it["id"], it["family"], ref.get("verdict"), ref.get("value") or (ref.get("b_out"), ref.get("r_out")), ref.get("method", ""))


if __name__ == "__main__":
    main()
