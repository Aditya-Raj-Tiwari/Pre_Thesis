"""Grader v2: an exact checker that recomputes every step of a structured
network calculus derivation.

The derivation format is the prototype's answer schema (proto/prompts/system_names.md):
steps with a claim, a justification (DEFINITION, ALGEBRA or THEOREM + theorem_id from
the closed list), hypotheses, inputs and a typed result (token bucket, rate-latency
curve or number).

How a step is checked
---------------------
The checker keeps a proof state: the facts given by the problem (each flow's entry
token bucket, each server's rate-latency curve offered to all the traffic it serves)
plus every fact established by an earlier step. A fact always says WHAT it is about,
not only its value:

  ARR(flows, position)   token bucket that bounds these flows at the input ('in', k)
                         or output ('out', k) of server k
  SVC(flows, segment)    rate-latency service curve these flows receive over a run
                         of consecutive servers (strict or not)
  BOUND(q, flows, seg)   delay (ms) or backlog (kbit) bound

For each step the checker enumerates every conclusion the cited theorem can give
from the current proof state (an exact computation with fractions), and accepts the
step if its stated result equals one of them (see "Numbers" below for the tolerance). Which server and which flow a step is about is found by
search over all interpretations; if the claim names servers ("server 2", "S1"), only
interpretations involving a named server count. The matched fact, with its exact
value, joins the proof state.

A step that does not match is diagnosed, true results first:
  OK   (restatement) the result repeats a fact already established, under a
       justification that can give it
  E2   it matches the cited theorem only with a hypothesis violated
       (strictness for TH_BLIND, including TH_BLIND on a concatenation, which is
       never strict; FIFO for TH_FIFO_AGG; stability r <= R)
  E1   the result is a correct conclusion of a different listed theorem
  GAP  the result is true (derivable with the listed theorems) but needs
       intermediate results the derivation never stated; GAP_PROSE if an
       earlier step states its content only in prose (result null)
  E3   a wrong value: a known wrong TH_BLIND latency form (T + bc/R,
       T + bc/(R - rc), (T + bc)/(R - rc)), a restated fact presented as a new
       conclusion, or anything not covered below
  E4   it matches only if a flow's entry curve is reused downstream, an output
       curve is taken equal to the input, or an output is computed with the full
       server curve instead of the flow's own (residual) service
  E5   it matches only if cross traffic is ignored (a flow treated as if alone at
       a shared server, a flow left out of an aggregate)
  E9   a bound smaller than every correct conclusion of the cited theorem
  TYPE the result has the wrong type or unit for the cited theorem
A step whose value is right but whose hypothesis list omits a required name
(stability for TH_DELAY/TH_BACKLOG/TH_OUTPUT, strict for TH_BLIND, fifo for
TH_FIFO_AGG) is E2_UNLISTED. Extra names are harmless.

A FIFO run of servers crossed end to end by the whole aggregate counts as FIFO for
the aggregate, so TH_CONCAT then TH_FIFO_AGG is valid there.

Numbers: a number from an answer matches an exact value if its relative error is
at most 1e-3 AND at most 5 units in the last digit the answer writes (never
tighter than 1e-6 relative). So 0.4583 matches 11/24, but 2.123456 does not match
2.1234 + 1/10000 = 2.1235 (seven digits written, wrong in the fifth).

Verdicts for a derivation of a bound
------------------------------------
  VALID          every checked step is correct, the final answer is a fact the
                 steps established, and it equals the tightest bound derivable
                 with the listed theorems (the reference)
  VALID_LOOSE    as VALID, but the established bound is sound and looser than the
                 reference
  INVALID        a step is wrong (first wrong step and code reported), or the final
                 answer is not what the steps establish
  UNDECIDED      no step is wrong, but the answer rests on content the checker
                 cannot read (prose with result null, a theorem not in the list)
  NO_DERIVATION  a bound is claimed with no steps, or with steps that state nothing

Refusals (cannot_conclude / no_finite_bound): VALID if no bound is derivable and the
reason or the steps name a hypothesis whose failure blocks every bound (found by
re-running the closure with that one hypothesis tolerated); UNDECIDED if the text
names none in recognisable words; NO_DERIVATION if there is no text at all; INVALID
(REFUSAL) if a bound is derivable.

Policies: gaps='deny' (default) makes GAP and E1 errors, gaps='allow' accepts them;
hyps='require' (default) makes E2_UNLISTED an error, hyps='ignore' accepts it.

usage:
  python3 grade.py INSTANCE.json[#ID] ANSWER.json      grade one answer (prints JSON)
  python3 grade.py --batch INSTANCES.json DIR           grade DIR/<ID>.json for each instance
  options: --gaps deny|allow   --hyps require|ignore
"""
from __future__ import annotations

import itertools
import json
import re
import sys
from dataclasses import dataclass, field
from decimal import Decimal, InvalidOperation
from fractions import Fraction as Q
from pathlib import Path

REL_TOL = Q(1, 1000)
LISTED = ("TH_DELAY", "TH_BACKLOG", "TH_OUTPUT", "TH_CONCAT", "TH_BLIND", "TH_FIFO_AGG", "TH_TB_SUM")
# kind of fact each theorem concludes
PRODUCES = {"TH_DELAY": "BOUND", "TH_BACKLOG": "BOUND", "TH_FIFO_AGG": "BOUND",
            "TH_OUTPUT": "ARR", "TH_TB_SUM": "ARR", "TH_CONCAT": "SVC", "TH_BLIND": "SVC"}
REQUIRED_HYPS = {"TH_DELAY": {"stability"}, "TH_BACKLOG": {"stability"}, "TH_OUTPUT": {"stability"},
                 "TH_BLIND": {"strict"}, "TH_FIFO_AGG": {"fifo"}}
VALUE_CAP = 400          # distinct values kept per enumeration (the instances are tiny)
CLOSURE_ROUNDS = 10


# ---------------------------------------------------------------------------
# numbers and values
# ---------------------------------------------------------------------------

class Num(Q):
    """A number read from an answer: exact value of the decimal as written, plus the size of one unit in
    its last written digit (ulp), so a match can be required at the precision the answer states."""
    ulp = None


def _with_ulp(text: str, value: Q) -> Q:
    n = Num(value)
    try:
        exp = Decimal(text).as_tuple().exponent
        if isinstance(exp, int):
            n.ulp = Q(10) ** exp
    except InvalidOperation:
        pass
    return n


def to_q(x) -> Q:
    """Exact fraction from an int, a float (its shortest decimal form) or a string like '2/5'."""
    if isinstance(x, bool):
        raise ValueError("bool is not a number")
    if isinstance(x, Q):
        return x
    if isinstance(x, int):
        return _with_ulp(str(x), Q(x))
    if isinstance(x, float):
        if x != x or x in (float("inf"), float("-inf")):
            raise ValueError("not finite")
        return _with_ulp(repr(x), Q(repr(x)))
    if isinstance(x, str):
        t = x.strip()
        return _with_ulp(t, Q(t)) if "/" not in t else Q(t)
    raise ValueError(f"not a number: {x!r}")


PRECISION_AWARE = True   # also require agreement at the precision the answer writes (see close())
ULP_SLACK = 5            # rounding of intermediate results may move the last digit by a few units


def close(x: Q, ref: Q) -> bool:
    """x (from an answer) matches the exact value ref: relative error <= 1e-3 and, if x carries its written
    precision, error <= ULP_SLACK units in its last digit (never tighter than 1e-6 relative: digits beyond
    the sixth significant one are not checked)."""
    if ref == 0:
        return abs(x) <= Q(1, 10**9)
    tol = REL_TOL * abs(ref)
    ulp = getattr(x, "ulp", None)
    if PRECISION_AWARE and ulp is not None:
        tol = min(tol, max(ULP_SLACK * ulp, abs(ref) / 10**6))
    return abs(x - ref) <= tol


def val_close(a, b) -> bool:
    """a: value parsed from an answer, b: exact value. Values are tuples ('TB', b, r), ('RL', R, T), ('N', x)."""
    if a[0] != b[0] or len(a) != len(b):
        return False
    return all(close(x, y) for x, y in zip(a[1:], b[1:]))


def fmt(v) -> str:
    def f(x):
        return str(x) if x.denominator != 1 else str(x.numerator)
    if v[0] == "TB":
        return f"TB(b={f(v[1])}, r={f(v[2])})"
    if v[0] == "RL":
        return f"RL(R={f(v[1])}, T={f(v[2])})"
    return f(v[1])


# ---------------------------------------------------------------------------
# facts and the network
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class Fact:
    kind: str            # 'ARR' | 'SVC' | 'BOUND'
    flows: frozenset
    where: tuple         # ARR: ('in'|'out', server); SVC: segment; BOUND: (quantity, segment)
    value: tuple
    strict: bool = False

    def describe(self) -> str:
        fl = "+".join(sorted(self.flows))
        if self.kind == "ARR":
            return f"arrival curve of {fl} at {self.where[0]}put of {self.where[1]} = {fmt(self.value)}"
        if self.kind == "SVC":
            return f"{'strict ' if self.strict else ''}service curve for {fl} over {'-'.join(self.where)} = {fmt(self.value)}"
        return f"{self.where[0]} bound for {fl} over {'-'.join(self.where[1])} = {fmt(self.value)}"


class Net:
    def __init__(self, inst: dict):
        self.inst = inst
        self.id = inst.get("id")
        self.servers = {k: {"R": to_q(v["R"]), "T": to_q(v["T"]), "strict": bool(v.get("strict", False)),
                            "fifo": bool(v.get("fifo", False))} for k, v in inst["servers"].items()}
        self.flows = {g: {"b": to_q(v["b"]), "r": to_q(v["r"]), "path": tuple(v["path"])}
                      for g, v in inst["flows"].items()}
        self.foi = inst["foi"]
        self.ask = inst.get("ask", "delay")
        self.at = inst.get("at")
        self.order = list(self.servers)
        self.at_srv = {k: frozenset(g for g, f in self.flows.items() if k in f["path"]) for k in self.servers}
        for g, f in self.flows.items():
            assert len(set(f["path"])) == len(f["path"]) and all(k in self.servers for k in f["path"]), g

    def prev(self, g, k):
        p = self.flows[g]["path"]
        i = p.index(k)
        return p[i - 1] if i > 0 else None

    def nxt(self, g, k):
        p = self.flows[g]["path"]
        i = p.index(k)
        return p[i + 1] if i + 1 < len(p) else None

    def follows(self, H, k1, k2) -> bool:
        """k2 comes right after k1 on the path of every flow in H."""
        return all(k1 in self.flows[h]["path"] and self.nxt(h, k1) == k2 for h in H)

    def involved(self, fact: Fact) -> set:
        if fact.kind == "ARR":
            pos, k = fact.where
            s = {k}
            if pos == "out":
                s |= {self.nxt(h, k) for h in fact.flows if k in self.flows[h]["path"]} - {None}
            return s
        if fact.kind == "SVC":
            return set(fact.where)
        return set(fact.where[1])

    def entry(self, g) -> tuple:
        f = self.flows[g]
        return ("TB", f["b"], f["r"])

    def server_rl(self, k) -> tuple:
        s = self.servers[k]
        return ("RL", s["R"], s["T"])


def givens(net: Net) -> set:
    out = set()
    for g, f in net.flows.items():
        out.add(Fact("ARR", frozenset([g]), ("in", f["path"][0]), net.entry(g)))
    for k, s in net.servers.items():
        if net.at_srv[k]:
            out.add(Fact("SVC", net.at_srv[k], (k,), net.server_rl(k), s["strict"]))
    return out


# ---------------------------------------------------------------------------
# one-step conclusions of each theorem
# ---------------------------------------------------------------------------

@dataclass
class Mode:
    """Error models used only to diagnose a wrong step (never to accept one)."""
    unpropagated: bool = False   # E4: entry curves reused downstream, output = input, output via full server curve
    ignore_cross: bool = False   # E5: server curve used for a flow that shares the server, partial aggregates


NORMAL = Mode()


def _at(net: Net, f: Fact, H, k) -> bool:
    """Does fact f (an arrival curve) sit at the input of server k for every flow of H?"""
    pos, j = f.where
    return (pos == "in" and j == k) or (pos == "out" and all(k in net.flows[h]["path"] and net.prev(h, k) == j for h in H))


def arr_exact(net: Net, pool, G: frozenset, k, mode: Mode = NORMAL) -> set:
    """Stated or given arrival curves of exactly the flow set G at the input of server k."""
    out = {f.value for f in pool if f.kind == "ARR" and f.flows == G and _at(net, f, G, k)}
    if mode.unpropagated and len(G) == 1:
        (h,) = G
        if k in net.flows[h]["path"]:
            out.add(net.entry(h))   # error model: the entry curve reused downstream
    return out


def arr_sums(net: Net, pool, G: frozenset, k, mode: Mode = NORMAL, memo=None) -> set:
    """Exact curves of G, plus sums over splits of G into parts with exact curves (a token-bucket sum is
    arithmetic). Only exact-set curves enter a sum, so the set of values stays finite."""
    memo = {} if memo is None else memo
    if G in memo:
        return memo[G]
    res = set(arr_exact(net, pool, G, k, mode))
    if len(G) > 1:
        first = min(G)
        rest = sorted(G - {first})
        for r in range(len(rest)):
            for comb in itertools.combinations(rest, r):
                G1 = frozenset((first,) + comb)
                for a in arr_sums(net, pool, G1, k, mode, memo):
                    for c in arr_sums(net, pool, G - G1, k, mode, memo):
                        if len(res) < VALUE_CAP:
                            res.add(("TB", a[1] + c[1], a[2] + c[2]))
    memo[G] = res
    return res


def arr_opts(net: Net, pool, H, k, mode: Mode = NORMAL) -> set:
    """Arrival curves available for the flow set H at the input of server k: its own stated or given
    curves, sums of curves of a split of H, and stated curves of a larger flow set (an aggregate's curve
    bounds every part of it)."""
    H = frozenset(H)
    res = set(arr_sums(net, pool, H, k, mode))
    res |= {f.value for f in pool if f.kind == "ARR" and H < f.flows and _at(net, f, H, k)}
    return res


def sum_opts(net: Net, pool, H, k, mode: Mode = NORMAL) -> set:
    """Values of H's arrival curve obtained as a sum over a split of H into >= 2 parts."""
    H = frozenset(H)
    first = min(H)
    rest = sorted(H - {first})
    res = set()
    memo = {}
    for r in range(len(rest)):
        for comb in itertools.combinations(rest, r):
            H1 = frozenset((first,) + comb)
            for a in arr_sums(net, pool, H1, k, mode, memo):
                for c in arr_sums(net, pool, H - H1, k, mode, memo):
                    res.add(("TB", a[1] + c[1], a[2] + c[2]))
    return res


def svc_facts(pool):
    return [f for f in pool if f.kind == "SVC"]


def subsets(s, min_size=1, proper=False):
    s = sorted(s)
    top = len(s) - 1 if proper else len(s)
    for n in range(min_size, top + 1):
        for c in itertools.combinations(s, n):
            yield frozenset(c)


def conclusions(net: Net, pool, th: str, mode: Mode = NORMAL):
    """Yield (Fact, violated_hypotheses) for every one-step conclusion of theorem th from pool."""
    if th in ("TH_DELAY", "TH_BACKLOG", "TH_OUTPUT"):
        svcs = svc_facts(pool)
        if mode.ignore_cross or (mode.unpropagated and th == "TH_OUTPUT"):
            # a shared server's curve used as if the subset were alone (for an output curve this is
            # counted as a propagation error, E4; for a bound, as ignored cross traffic, E5)
            extra = []
            for s in svcs:
                if len(s.where) == 1 and len(s.flows) > 1:
                    for H in subsets(s.flows, 1, proper=True):
                        extra.append(Fact("SVC", H, s.where, s.value, s.strict))
            svcs = svcs + extra
        for s in svcs:
            R, T = s.value[1], s.value[2]
            if R <= 0:
                continue
            for a in arr_opts(net, pool, s.flows, s.where[0], mode):
                b, r = a[1], a[2]
                viol = frozenset({"stability"}) if r > R else frozenset()
                if th == "TH_DELAY":
                    yield Fact("BOUND", s.flows, ("delay", s.where), ("N", T + b / R)), viol
                elif th == "TH_BACKLOG":
                    yield Fact("BOUND", s.flows, ("backlog", s.where), ("N", b + r * T)), viol
                else:
                    yield Fact("ARR", s.flows, ("out", s.where[-1]), ("TB", b + r * T, r)), viol
                    if mode.unpropagated:
                        yield Fact("ARR", s.flows, ("out", s.where[-1]), a), frozenset()  # output = input
    elif th == "TH_CONCAT":
        by_flows = {}
        for s in svc_facts(pool):
            by_flows.setdefault(s.flows, []).append(s)
        for H, lst in by_flows.items():
            # chains of >= 2 service curves on consecutive segments (n-ary concatenation)
            frontier = [(s.where, s.value[1], s.value[2]) for s in lst]
            seen = set()
            for _depth in range(len(net.servers)):
                new = []
                for seg, R, T in frontier:
                    for s in lst:
                        if net.follows(H, seg[-1], s.where[0]):
                            item = (seg + s.where, min(R, s.value[1]), T + s.value[2])
                            if item not in seen:
                                seen.add(item)
                                new.append(item)
                for seg, R, T in new:
                    yield Fact("SVC", H, seg, ("RL", R, T), False), frozenset()
                frontier = new
                if not frontier:
                    break
    elif th == "TH_BLIND":
        for s in svc_facts(pool):
            k = s.where[0]          # a multi-server segment comes from TH_CONCAT and is never strict
            R, T = s.value[1], s.value[2]
            G = s.flows
            for H in subsets(G, 1, proper=True):
                crosses = [G - H]
                if mode.ignore_cross:
                    crosses += [C for C in subsets(G - H, 1, proper=True)]
                for C in crosses:
                    for c in arr_opts(net, pool, C, k, mode):
                        bc, rc = c[1], c[2]
                        if rc >= R:
                            continue
                        viol = frozenset() if s.strict else frozenset({"strict"})
                        Rr = R - rc
                        yield Fact("SVC", H, s.where, ("RL", Rr, (R * T + bc) / Rr), False), viol
    elif th == "TH_TB_SUM":
        for k in net.servers:
            for H in subsets(net.at_srv[k], 2):
                for v in sum_opts(net, pool, H, k, mode):
                    yield Fact("ARR", H, ("in", k), v), frozenset()
            if mode.ignore_cross:   # error model: a "sum" that leaves all but one flow out
                for g in net.at_srv[k]:
                    for v in arr_exact(net, pool, frozenset([g]), k):
                        yield Fact("ARR", net.at_srv[k], ("in", k), v), frozenset()
    elif th == "TH_FIFO_AGG":
        # A service curve for the WHOLE aggregate of a server, or of a run of servers that every flow of that
        # aggregate crosses end to end (then the run is FIFO for the aggregate if each server is FIFO).
        for s in svc_facts(pool):
            G, seg = s.flows, s.where
            if any(net.at_srv[k] != G for k in seg):
                continue
            R, T = s.value[1], s.value[2]
            if R <= 0:
                continue
            groups = [G]
            if mode.ignore_cross:
                groups += list(subsets(G, 1, proper=True))
            for Gs in groups:
                for a in arr_opts(net, pool, Gs, seg[0], mode):
                    viol = set()
                    if not all(net.servers[k]["fifo"] for k in seg):
                        viol.add("fifo")
                    if a[2] > R:
                        viol.add("stability")
                    for g in Gs:
                        yield Fact("BOUND", frozenset([g]), ("delay", seg), ("N", T + a[1] / R)), frozenset(viol)


def delay_sums(net: Net, pool, extra=()):
    """ALGEBRA: per-flow delay bounds over consecutive segments of the flow's path add up."""
    by_flow = {}
    for f in list(pool) + list(extra):
        if f.kind == "BOUND" and f.where[0] == "delay" and len(f.flows) == 1:
            by_flow.setdefault(f.flows, set()).add((f.where[1], f.value[1]))
    for H, lst in by_flow.items():
        (h,) = H
        by_start = {}
        for seg, d in lst:
            by_start.setdefault(seg[0], []).append((seg, d))
        frontier = set(lst)
        seen = set()
        for _depth in range(len(net.servers)):
            new = set()
            for seg, d in frontier:
                nx = net.nxt(h, seg[-1])
                for seg2, d2 in by_start.get(nx, ()):
                    item = (seg + seg2, d + d2)
                    if item not in seen:
                        seen.add(item)
                        new.add(item)
            for seg, d in new:
                yield Fact("BOUND", H, ("delay", seg), ("N", d))
            frontier = new
            if not frontier:
                break


def closure(net: Net, relax: frozenset = frozenset()) -> dict:
    """Every fact derivable from the givens with the listed theorems (fact -> set of theorems giving it).
    relax: hypotheses whose violation is tolerated (used only to find WHY no bound exists)."""
    pool = {f: {"given"} for f in givens(net)}
    for _ in range(CLOSURE_ROUNDS):
        new = {}
        cur = set(pool)
        for th in LISTED:
            for fact, viol in conclusions(net, cur, th):
                if viol <= relax:
                    new.setdefault(fact, set()).add(th)
        for fact in delay_sums(net, cur):
            new.setdefault(fact, set()).add("ALGEBRA")
        grew = False
        for f, ths in new.items():
            if f not in pool:
                pool[f] = set(ths)
                grew = True
            else:
                pool[f] |= ths
        if not grew:
            break
    return pool


# ---------------------------------------------------------------------------
# the question: which facts answer it, and the reference
# ---------------------------------------------------------------------------

REASON_WORDS = {
    "stability": r"stab|exceed|unbounded|infinite|indefinite|overload|bottleneck|grow|not less than|greater than|"
                 r"larger than|higher than|more than|above|\d\s*(?:>|≥)\s*\d|\br\s*(?:>|≥)\s*R\b",
    "strict": r"strict",
    "fifo": r"fifo|first[- ]in",
}


def blocking(net: Net) -> set:
    """Hypotheses whose failure is what prevents a bound: tolerating that one failure yields a bound."""
    out = set()
    for h in ("stability", "strict", "fifo"):
        if any(is_target(net, f) for f in closure(net, frozenset({h}))):
            out.add(h)
    return out


def is_target(net: Net, f: Fact) -> bool:
    path = net.flows[net.foi]["path"]
    if net.ask == "delay":
        return f.kind == "BOUND" and f.where == ("delay", path) and f.flows == frozenset([net.foi])
    if net.ask == "backlog":
        k = net.at or path[0]
        return f.kind == "BOUND" and f.where[0] == "backlog" and f.where[1] == (k,) and net.foi in f.flows
    if net.ask == "output":
        return f.kind == "ARR" and f.where == ("out", path[-1]) and net.foi in f.flows
    raise ValueError(net.ask)


def reference(net: Net, clos: dict | None = None) -> dict:
    clos = clos if clos is not None else closure(net)
    targets = [f for f in clos if is_target(net, f)]
    if not targets:
        return {"verdict": "no_bound", "value": None, "n_targets": 0}
    if net.ask == "output":
        best = min(targets, key=lambda f: (f.value[2], f.value[1]))
        return {"verdict": "bound", "value": best.value, "n_targets": len(targets),
                "targets": sorted({f.value for f in targets})}
    best = min(targets, key=lambda f: f.value[1])
    return {"verdict": "bound", "value": best.value, "n_targets": len(targets),
            "targets": sorted({f.value for f in targets})}


# ---------------------------------------------------------------------------
# reading an answer
# ---------------------------------------------------------------------------

def parse_result(res):
    """-> (value tuple, unit) or (None, reason)."""
    if not isinstance(res, dict):
        return None, "no result"
    try:
        kind = (res.get("kind") or "").lower()
        typ = (res.get("type") or "").lower()
        if kind == "curve" or typ in ("token_bucket", "rate_latency"):
            if typ == "token_bucket":
                return ("TB", to_q(res["b"]), to_q(res["r"])), None
            if typ == "rate_latency":
                return ("RL", to_q(res["R"]), to_q(res["T"])), None
            return None, "unknown curve type"
        if kind == "number" or "value" in res:
            if res.get("value") is None:
                return None, "number without value"
            return ("N", to_q(res["value"])), (res.get("unit") or "").strip().lower()
    except (KeyError, ValueError, TypeError, ZeroDivisionError):
        return None, "unreadable result"
    return None, "unknown result"


WORD_NUM = {"first": 1, "second": 2, "third": 3, "fourth": 4}


def named_servers(net: Net, claim: str) -> set:
    """Servers a claim names explicitly ('server 2', 'servers 1 and 2', 'S1', 'hop 2', 'second server')."""
    if not claim:
        return set()
    out = set()
    nums = []
    for m in re.finditer(r"\b(?:servers?|hops?|nodes?)\s*#?\s*(\d+(?:\s*(?:,|and|&)\s*\d+)*)", claim, re.I):
        nums += [int(x) for x in re.findall(r"\d+", m.group(1))]
    for m in re.finditer(r"\b(first|second|third|fourth)\s+(?:server|hop|node)", claim, re.I):
        nums.append(WORD_NUM[m.group(1).lower()])
    for m in re.finditer(r"\bS(\d+)\b", claim):
        nums.append(int(m.group(1)))
    for n in nums:
        if f"S{n}" in net.servers:
            out.add(f"S{n}")
        elif 1 <= n <= len(net.order):
            out.add(net.order[n - 1])
    return out


def norm_tid(step):
    tid = step.get("theorem_id")
    jt = (step.get("justification_type") or "").strip().upper()
    if isinstance(tid, str):
        t = tid.strip()
        if t.lower() in ("", "null", "none", "n/a"):
            tid = None
        else:
            tid = t.upper()
    if tid in ("DEFINITION", "ALGEBRA"):
        jt, tid = tid, None
    return jt, tid


def unit_kind(unit):
    if unit in ("ms", "millisecond", "milliseconds"):
        return "delay"
    if unit in ("kbit", "kb", "kbits", "kilobit", "kilobits"):
        return "backlog"
    return None


def compatible(value, unit, fact: Fact) -> bool:
    if value[0] == "TB":
        return fact.kind == "ARR"
    if value[0] == "RL":
        return fact.kind == "SVC"
    if fact.kind != "BOUND":
        return False
    uk = unit_kind(unit)
    return uk is None or uk == fact.where[0]


# ---------------------------------------------------------------------------
# checking a derivation
# ---------------------------------------------------------------------------

@dataclass
class StepCheck:
    id: object
    status: str                 # OK | GAP | E1 | E2 | E3 | E4 | E5 | E9 | TYPE | UNCHECKED | EMPTY
    detail: str = ""
    facts: list = field(default_factory=list)
    warnings: list = field(default_factory=list)

    def as_dict(self):
        return {"id": self.id, "status": self.status, "detail": self.detail,
                "facts": [f.describe() for f in self.facts], "warnings": self.warnings}


HARD_ERRORS = {"E2", "E3", "E4", "E5", "E9", "TYPE"}      # the stated result is false or ill-typed
TRUE_BUT_UNJUSTIFIED = {"GAP", "E1"}                      # true result, justification incomplete or mislabelled


def _match(net, cands, value, unit, named):
    hits = [f for f in cands if compatible(value, unit, f) and val_close(value, f.value)]
    if named:
        bound = [f for f in hits if net.involved(f) & named]
        return bound, hits
    return hits, hits


def candidates_for(net: Net, pool, jt: str, tid, value, mode: Mode = NORMAL):
    """Candidate facts (with violated hypotheses) for a step justified by jt/tid."""
    out = []
    if jt == "THEOREM" and tid in LISTED:
        out += list(conclusions(net, pool, tid, mode))
        if tid in ("TH_DELAY", "TH_FIFO_AGG") and value is not None and value[0] == "N":
            fresh = [f for f, v in out if not v and f.kind == "BOUND"]
            out += [(f, frozenset()) for f in delay_sums(net, pool, fresh)]   # bundled addition
    elif jt == "THEOREM" and tid is None:
        for th in LISTED:
            out += list(conclusions(net, pool, th, mode))
        out += [(f, frozenset()) for f in delay_sums(net, pool)]
    elif jt in ("DEFINITION", "ALGEBRA"):
        out += [(f, frozenset()) for f in pool]
        out += list(conclusions(net, pool, "TH_TB_SUM", mode))
        if jt == "ALGEBRA":
            out += [(f, frozenset()) for f in delay_sums(net, pool)]
    return out


def check_step(net: Net, step: dict, pool: set, clos: dict) -> StepCheck:
    sid = step.get("id")
    jt, tid = norm_tid(step)
    claim = step.get("claim") or ""
    value, unit = parse_result(step.get("result"))
    warnings = []
    if jt == "THEOREM" and tid is None:
        warnings.append("theorem_id missing: any listed theorem accepted")
    if jt not in ("THEOREM", "DEFINITION", "ALGEBRA"):
        if tid in LISTED:
            jt = "THEOREM"
        else:
            jt = "ALGEBRA" if not tid else "THEOREM"
    if jt == "THEOREM" and tid is not None and tid not in LISTED:
        return StepCheck(sid, "UNCHECKED", f"theorem {tid} is not in the closed list (E12)", warnings=warnings)
    if value is None:
        has_content = bool(re.search(r"\d", claim))
        return StepCheck(sid, "UNCHECKED" if has_content else "EMPTY",
                         "no typed result; content only in prose" if has_content else "no result and no content",
                         warnings=warnings)
    miss = set()
    if tid in REQUIRED_HYPS and jt == "THEOREM":
        listed = set()
        for h in step.get("hypotheses") or []:
            name = h.get("name") if isinstance(h, dict) else h
            if isinstance(name, str):
                listed.add(name.strip().lower())
        miss = REQUIRED_HYPS[tid] - listed   # extra names are harmless
    # type check against the cited theorem
    if jt == "THEOREM" and tid in LISTED:
        want = PRODUCES[tid]
        got = {"TB": "ARR", "RL": "SVC", "N": "BOUND"}[value[0]]
        if want == "ARR" and value[0] != "TB" or want == "SVC" and value[0] != "RL" or want == "BOUND" and value[0] != "N":
            # a number that is one component of a correct curve is a partial statement, not a false one
            if value[0] == "N" and want in ("ARR", "SVC"):
                comps = [f for f, v in conclusions(net, pool, tid) if not v
                         and any(close(value[1], x) and _unit_fits(unit, f.value[0], i)
                                 for i, x in enumerate(f.value[1:]))]
                if comps:
                    return StepCheck(sid, "UNCHECKED", f"{tid} result is a single number equal to a component of "
                                     f"{comps[0].describe()}", warnings=warnings)
            return StepCheck(sid, "TYPE", f"{tid} concludes a {want.lower()} fact but the result is a {got.lower()} value",
                             warnings=warnings)
        if value[0] == "N":
            uk = unit_kind(unit)
            if (tid == "TH_BACKLOG" and uk == "delay") or (tid in ("TH_DELAY", "TH_FIFO_AGG") and uk == "backlog"):
                return StepCheck(sid, "TYPE", f"{tid} result has unit '{unit}'", warnings=warnings)
    named = named_servers(net, claim)
    cands = candidates_for(net, pool, jt, tid, value)
    ok = [f for f, v in cands if not v]
    hits, unbound_hits = _match(net, ok, value, unit, named)
    if hits:
        if jt in ("DEFINITION", "ALGEBRA") and not any(f in pool for f in hits):
            warnings.append(f"{jt} step derives a new fact (token-bucket sum or addition)")
        if miss:
            return StepCheck(sid, "E2_UNLISTED", f"correct value, but the hypothesis list of {tid} omits: "
                             + ", ".join(sorted(miss)), facts=sorted(set(hits), key=repr), warnings=warnings)
        return StepCheck(sid, "OK", "", facts=sorted(set(hits), key=repr), warnings=warnings)
    if unbound_hits:
        return StepCheck(sid, "E3", "the value is correct for a different server than the one the claim names "
                         f"({', '.join(sorted(named))}): {unbound_hits[0].describe()}", warnings=warnings)
    # --- diagnosis: true facts first (restatement, E1, GAP), then error models
    def producible(f):
        ths = clos.get(f, set())
        if jt == "THEOREM" and tid in LISTED:
            return tid in ths or (tid in ("TH_DELAY", "TH_FIFO_AGG") and "ALGEBRA" in ths)
        if jt == "THEOREM":
            return bool(ths & (set(LISTED) | {"ALGEBRA"}))
        return bool(ths & {"given", "ALGEBRA", "TH_TB_SUM"})

    rh, _ = _match(net, [f for f in pool if producible(f)], value, unit, named)
    if rh:
        warnings.append("restates an earlier result")
        return StepCheck(sid, "OK", "", facts=sorted(set(rh), key=repr), warnings=warnings)
    vh, _ = _match(net, [f for f, v in cands if v], value, unit, named)
    if vh:
        viol = sorted(set().union(*(v for f, v in cands if v and f in vh)))
        return StepCheck(sid, "E2", f"matches {tid or jt} only with violated hypothesis: {', '.join(viol)}",
                         warnings=warnings)
    other = []
    for th in LISTED:
        if th == tid:
            continue
        other += [f for f, v in conclusions(net, pool, th) if not v and f not in pool]
    other += [f for f in delay_sums(net, pool) if f not in pool]
    oh, _ = _match(net, other, value, unit, named)
    if oh:
        return StepCheck(sid, "E1", f"the result is correct but follows from a different theorem: {oh[0].describe()}",
                         facts=sorted(set(oh), key=repr), warnings=warnings)
    fresh = [f for f in clos if f not in pool]
    ch, _ = _match(net, [f for f in fresh if producible(f)], value, unit, named)
    if ch:
        prod = sorted(set().union(*(clos[f] for f in ch)) - {"given"})
        return StepCheck(sid, "GAP", f"the result is true ({ch[0].describe()}; via {', '.join(prod)}) but uses "
                         "intermediate results the derivation has not stated", facts=sorted(set(ch), key=repr),
                         warnings=warnings)
    ch, _ = _match(net, fresh, value, unit, named)
    if ch:
        prod = sorted(set().union(*(clos[f] for f in ch)) - {"given"})
        return StepCheck(sid, "E1", f"the result is true ({ch[0].describe()}) but {tid or jt} does not give it; it needs "
                         f"{', '.join(prod)} and intermediate results the derivation has not stated",
                         facts=sorted(set(ch), key=repr), warnings=warnings)
    if value[0] == "RL" and tid == "TH_BLIND":
        form = _blind_formula_error(net, pool, value)
        if form:
            return StepCheck(sid, "E3", f"wrong TH_BLIND latency formula: {form}", warnings=warnings)
    for code, mode in (("E4", Mode(unpropagated=True)), ("E5", Mode(ignore_cross=True))):
        mc = candidates_for(net, pool, jt, tid, value, mode)
        mh, _ = _match(net, [f for f, v in mc], value, unit, named)
        if mh:
            why = {"E4": "reuses an entry curve downstream, takes an output equal to its input, or computes an output "
                         "with the full server curve instead of the flow's own service",
                   "E5": "ignores cross traffic (a flow treated as alone at a shared server, or a flow missing from a sum)"}[code]
            return StepCheck(sid, code, f"the value {why}", warnings=warnings)
    kh, _ = _match(net, list(pool), value, unit, named)
    if kh:
        return StepCheck(sid, "E3", f"the result restates a known fact ({kh[0].describe()}), which is not what "
                         f"{tid or jt} concludes here", warnings=warnings)
    if value[0] == "N" and jt == "THEOREM":
        same = [f for f, v in cands if not v and compatible(value, unit, f)]
        if same and all(value[1] < f.value[1] and not close(value[1], f.value[1]) for f in same):
            return StepCheck(sid, "E9", f"the bound {fmt(value)} is below every correct conclusion of {tid or 'the theorem'} "
                             f"(smallest {fmt(min(same, key=lambda f: f.value[1]).value)})", warnings=warnings)
    return StepCheck(sid, "E3", f"{fmt(value)} is not a correct conclusion of {tid or jt} from the stated and given facts",
                     warnings=warnings)


BLIND_WRONG_FORMS = {
    "T + bc/R": lambda R, T, bc, rc: T + bc / R,
    "T + bc/(R - rc)": lambda R, T, bc, rc: T + bc / (R - rc),
    "(T + bc)/(R - rc) (factor R missing)": lambda R, T, bc, rc: (T + bc) / (R - rc),
}


def _blind_formula_error(net: Net, pool, value):
    """Name a known wrong latency form if the stated residual uses one (rate R - rc right, latency wrong)."""
    for mode, note in ((NORMAL, ""), (Mode(unpropagated=True), ", with the cross flow's entry curve reused downstream")):
        for s in svc_facts(pool):
            if len(s.where) != 1:
                continue
            R, T = s.value[1], s.value[2]
            k = s.where[0]
            for H in subsets(s.flows, 1, proper=True):
                for c in arr_opts(net, pool, s.flows - H, k, mode):
                    bc, rc = c[1], c[2]
                    if rc >= R or not close(value[1], R - rc):
                        continue
                    for name, fn in BLIND_WRONG_FORMS.items():
                        if close(value[2], fn(R, T, bc, rc)):
                            return f"{name} instead of (R*T + bc)/(R - rc){note}"
    return None


def _unit_fits(unit, curve, i) -> bool:
    """Is a stated unit compatible with component i of a curve (TB: b kbit, r Mbit/s; RL: R Mbit/s, T ms)?"""
    if not unit:
        return True
    want = {("TB", 0): "kbit", ("TB", 1): "rate", ("RL", 0): "rate", ("RL", 1): "ms"}[(curve, i)]
    if want == "rate":
        return unit.replace(" ", "") in ("mbit/s", "mbps", "kbit/ms", "mb/s")
    return unit_kind(unit) == ("delay" if want == "ms" else "backlog")


def final_value(net: Net, ans: dict):
    if net.ask == "output":
        try:
            return ("TB", to_q(ans.get("b_out")), to_q(ans.get("r_out")))
        except (ValueError, TypeError):
            return None
    try:
        return ("N", to_q(ans.get("value")))
    except (ValueError, TypeError):
        return None


def grade(inst: dict, ans: dict, gaps: str = "deny", hyps: str = "require", clos: dict | None = None) -> dict:
    """Grade one answer to one instance. Returns a JSON-serialisable dict."""
    net = Net(inst)
    clos = clos if clos is not None else closure(net)
    ref = reference(net, clos)
    verdict = (ans.get("verdict") or "").strip().lower()
    steps = ans.get("steps") or []
    if not isinstance(steps, list):
        steps = []
    pool = set(givens(net))
    checks = []
    for st in steps:
        if not isinstance(st, dict):
            checks.append(StepCheck(None, "EMPTY", "step is not an object"))
            continue
        c = check_step(net, st, pool, clos)
        if c.status == "GAP" and any(p.status == "UNCHECKED" for p in checks):
            # the missing premises may be in an earlier step whose content is prose only
            c.status = "GAP_PROSE"
            c.detail += " (an earlier step states content only in prose)"
        checks.append(c)
        if c.status in ("OK", "GAP", "GAP_PROSE", "E1", "E2_UNLISTED"):
            pool |= set(c.facts)
    out = {"id": net.id, "reference": _ref_json(ref), "answer_verdict": verdict, "steps": [c.as_dict() for c in checks]}

    # ---- value (L1)
    fv = final_value(net, ans)
    if ref["verdict"] == "bound":
        if verdict != "bound" or fv is None:
            cat = "refused"
        elif val_close(fv, ref["value"]):
            cat = "exact"
        elif any(val_close(fv, t) for t in ref["targets"]):
            cat = "loose_valid"
        elif _below(fv, ref["value"]):
            cat = "below_reference"
        else:
            cat = "wrong_above"
    else:
        cat = "correct_refusal" if verdict in ("cannot_conclude", "no_finite_bound") else (
            "unjustified_bound" if verdict == "bound" else "wrong_verdict")
    out["value_cat"] = cat
    out["value_ok"] = cat in ("exact", "correct_refusal")

    # ---- refusal answers
    if verdict in ("cannot_conclude", "no_finite_bound"):
        if ref["verdict"] == "bound":
            out.update(verdict="INVALID", code="REFUSAL", first_error_step="final",
                       detail=f"a bound is derivable with the listed theorems ({fmt(ref['value'])})")
        else:
            block = blocking(net)
            text = " ".join([ans.get("reason") or ""] + [(st.get("claim") or "") for st in steps if isinstance(st, dict)])
            said = sorted(h for h in block if re.search(REASON_WORDS[h], text, re.I))
            out["blocking_hypotheses"] = sorted(block)
            if said:
                out.update(verdict="VALID", code=None, first_error_step=None,
                           detail=f"correct refusal; names the failing hypothesis ({', '.join(said)})")
            elif not text.strip():
                out.update(verdict="NO_DERIVATION", code=None, first_error_step=None,
                           detail="correct refusal with no reason and no steps")
            else:
                out.update(verdict="UNDECIDED", code=None, first_error_step=None,
                           detail="correct refusal, but its reason does not name a failing hypothesis ("
                                  + ", ".join(sorted(block)) + ") in words the checker recognises")
        return _finish(out, checks, gaps, hyps)
    if verdict != "bound":
        out.update(verdict="INVALID", code="VERDICT", first_error_step="final", detail=f"answer verdict '{verdict}'")
        return _finish(out, checks, gaps, hyps)

    # ---- bound answers
    content = [c for c in checks if c.status != "EMPTY"]
    if not content:
        out.update(verdict="NO_DERIVATION", code=None, first_error_step=None,
                   detail="a bound is claimed without steps" if not steps else "no step states anything checkable")
        return _finish(out, checks, gaps, hyps)
    if fv is None:
        out.update(verdict="INVALID", code="NO_VALUE", first_error_step="final", detail="verdict 'bound' without a value")
        return _finish(out, checks, gaps, hyps)
    hard = [c for c in checks if c.status in HARD_ERRORS]
    soft_set = (TRUE_BUT_UNJUSTIFIED if gaps == "deny" else set()) | ({"E2_UNLISTED"} if hyps == "require" else set())
    soft = [c for c in checks if c.status in soft_set]
    unchecked = [c for c in checks if c.status == "UNCHECKED"]
    targets = [f for f in pool if is_target(net, f)]
    support = [f for f in targets if val_close(fv, f.value)]
    out["final_supported"] = bool(support)
    first_bad = hard[0] if hard else None
    if soft and (first_bad is None or checks.index(soft[0]) < checks.index(first_bad)):
        first_bad = soft[0]
    if first_bad is not None:
        out.update(verdict="INVALID", code=first_bad.status, first_error_step=first_bad.id, detail=first_bad.detail)
        return _finish(out, checks, gaps, hyps)
    prose_gaps = [c for c in checks if c.status == "GAP_PROSE"]
    if prose_gaps and gaps == "deny":
        out.update(verdict="UNDECIDED", code=None, first_error_step=None,
                   detail=f"no step is wrong, but step {prose_gaps[0].id} rests on content stated only in prose")
        return _finish(out, checks, gaps, hyps)
    if support:
        loose = ref["verdict"] == "bound" and not val_close(fv, ref["value"])
        out.update(verdict="VALID_LOOSE" if loose else "VALID", code=None, first_error_step=None,
                   detail=("sound but looser than the reference " + fmt(ref["value"])) if loose else "")
        return _finish(out, checks, gaps, hyps)
    # final answer not established by the steps
    true_final = any(is_target(net, f) and val_close(fv, f.value) for f in clos)
    agg = _aggregate_fifo_case(net, pool, fv)
    if agg:
        out.update(verdict="INVALID", code=agg[0], first_error_step="final", detail=agg[1])
    elif unchecked and (true_final or ref["verdict"] != "bound" or not _below(fv, ref["value"])):
        out.update(verdict="UNDECIDED", code=None, first_error_step=None,
                   detail="no step is wrong, but the final answer rests on steps the checker cannot read "
                          f"({', '.join(str(c.id) for c in unchecked)})" + ("; the value itself is derivable" if true_final else ""))
    elif true_final:
        out.update(verdict="INVALID", code="UNSUPPORTED", first_error_step="final",
                   detail="the final value is derivable, but not from the steps given (they establish "
                          + (", ".join(fmt(f.value) for f in targets) or "no answer to the question") + ")")
    else:
        code = "E9" if ref["verdict"] == "bound" and _below(fv, ref["value"]) else "UNSUPPORTED"
        out.update(verdict="INVALID", code=code, first_error_step="final",
                   detail="the final value is not derivable with the listed theorems"
                   + (" and is below the reference" if code == "E9" else "")
                   + ("; the steps establish " + ", ".join(fmt(f.value) for f in targets) if targets else ""))
    return _finish(out, checks, gaps, hyps)


def _aggregate_fifo_case(net: Net, pool, fv):
    """A per-flow delay taken from TH_DELAY applied to the whole aggregate of a server (or of a run of
    servers crossed end to end by the whole aggregate)."""
    path = net.flows[net.foi]["path"]
    if net.ask != "delay":
        return None
    for f in pool:
        if f.kind == "BOUND" and f.where == ("delay", path) and len(f.flows) > 1 and net.foi in f.flows \
                and all(net.at_srv[k] == f.flows for k in path) and val_close(fv, f.value):
            if all(net.servers[k]["fifo"] for k in path):
                return ("E1", "the aggregate's delay bound is used as the flow's bound; at a FIFO server that is "
                              "TH_FIFO_AGG, not TH_DELAY")
            return ("E2", "the aggregate's delay bound is used as the flow's bound at a server not known to be FIFO")
    return None


def _below(a, b) -> bool:
    if a[0] == "N":
        return a[1] < b[1] and not close(a[1], b[1])
    return (a[1] < b[1] and not close(a[1], b[1])) or (a[2] < b[2] and not close(a[2], b[2]))


def _ref_json(ref):
    r = {"verdict": ref["verdict"], "value": fmt(ref["value"]) if ref["value"] is not None else None}
    if ref["value"] is not None:
        r["float"] = [float(x) for x in ref["value"][1:]]
    return r


def _finish(out, checks, gaps, hyps):
    out["policy"] = {"gaps": gaps, "hyps": hyps}
    out["n_steps"] = len(checks)
    out["n_unchecked"] = sum(c.status in ("UNCHECKED", "EMPTY") for c in checks)
    out["status_counts"] = {s: sum(c.status == s for c in checks) for s in sorted({c.status for c in checks})}
    out["warnings"] = sorted({w for c in checks for w in c.warnings})
    out["hard_errors"] = [{"step": c.id, "code": c.status} for c in checks if c.status in HARD_ERRORS]
    return out


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def load_instance(spec: str) -> dict:
    path, _, iid = spec.partition("#")
    data = json.loads(Path(path).read_text())
    if isinstance(data, dict) and "servers" in data:
        return data
    items = data if isinstance(data, list) else list(data.values())
    for it in items:
        if it.get("id") == iid:
            return it
    raise SystemExit(f"instance {iid!r} not found in {path}")


def load_answer(path: str) -> dict:
    d = json.loads(Path(path).read_text())
    return d["answer"] if isinstance(d, dict) and isinstance(d.get("answer"), dict) else d


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    opts = {"--gaps": "deny", "--hyps": "require"}
    for flag in opts:
        if flag in argv:
            i = argv.index(flag)
            opts[flag] = argv[i + 1]
            del argv[i:i + 2]
    gaps, hyps = opts["--gaps"], opts["--hyps"]
    assert gaps in ("deny", "allow") and hyps in ("require", "ignore")
    if argv and argv[0] == "--batch":
        insts = json.loads(Path(argv[1]).read_text())
        insts = insts if isinstance(insts, list) else list(insts.values())
        d = Path(argv[2])
        for inst in insts:
            f = d / f"{inst['id']}.json"
            if f.exists():
                r = grade(inst, load_answer(str(f)), gaps, hyps)
                print(json.dumps({k: r[k] for k in ("id", "verdict", "code", "first_error_step", "value_cat")}))
        return
    if len(argv) != 2:
        print(__doc__.split("usage:")[1])
        raise SystemExit(2)
    print(json.dumps(grade(load_instance(argv[0]), load_answer(argv[1]), gaps, hyps), indent=1))


if __name__ == "__main__":
    main()
