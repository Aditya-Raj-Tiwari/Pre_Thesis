"""Exact network calculus for the prototype's curve class.

Curves: token bucket TB(b, r) (0 at t=0, b + r t for t>0) and rate-latency
RL(R, T) = R [t - T]^+. All arithmetic uses Fractions.

Units used throughout: bursts and backlogs in kbit, rates in Mbit/s
(= kbit/ms), latencies and delays in ms.
"""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction as Q
from typing import Optional

F = lambda x: Q(str(x)) if not isinstance(x, Q) else x  # noqa: E731


@dataclass(frozen=True)
class TB:
    b: Q
    r: Q

    def key(self):
        return ("TB", self.b, self.r)


@dataclass(frozen=True)
class RL:
    R: Q
    T: Q

    def key(self):
        return ("RL", self.R, self.T)


# ---- theorems (the closed list) -------------------------------------------
# Each returns None when a required hypothesis fails (no conclusion).

def th_delay(a: TB, s: RL) -> Optional[Q]:
    """TH_DELAY: hdev(TB, RL) = T + b/R if r <= R and R > 0."""
    if s.R <= 0 or a.r > s.R:
        return None
    return s.T + a.b / s.R


def th_backlog(a: TB, s: RL) -> Optional[Q]:
    """TH_BACKLOG: vdev(TB, RL) = b + r T if r <= R."""
    if s.R <= 0 or a.r > s.R:
        return None
    return a.b + a.r * s.T


def th_output(a: TB, s: RL) -> Optional[TB]:
    """TH_OUTPUT: output arrival curve TB(b + r T, r) if r <= R (causal server)."""
    if s.R <= 0 or a.r > s.R:
        return None
    return TB(a.b + a.r * s.T, a.r)


def th_concat(s1: RL, s2: RL) -> RL:
    """TH_CONCAT: RL(R1,T1) (x) RL(R2,T2) = RL(min R, T1+T2)."""
    return RL(min(s1.R, s2.R), s1.T + s2.T)


def th_blind(s: RL, cross: TB, strict: bool) -> Optional[RL]:
    """TH_BLIND: strict RL(R,T) minus TB(bc, rc), rc < R -> RL(R - rc, (R T + bc)/(R - rc))."""
    if not strict or cross.r >= s.R:
        return None
    Rr = s.R - cross.r
    return RL(Rr, (s.R * s.T + cross.b) / Rr)


def th_tb_sum(*curves: TB) -> TB:
    """TH_TB_SUM: sum of token buckets."""
    return TB(sum((c.b for c in curves), Q(0)), sum((c.r for c in curves), Q(0)))


def th_fifo_agg(flows: list[TB], s: RL, fifo: bool) -> Optional[Q]:
    """TH_FIFO_AGG: FIFO node, aggregate TB(sum b, sum r) with sum r <= R -> delay <= T + sum b / R."""
    if not fifo:
        return None
    return th_delay(th_tb_sum(*flows), s)


THEOREMS = {
    "TH_DELAY": {"hyps": ["stability", "positive_rate"], "text": "Token bucket (b, r) through a rate-latency server (R, T) with r <= R and R > 0: every bit is delayed at most T + b/R."},
    "TH_BACKLOG": {"hyps": ["stability", "positive_rate"], "text": "Same setting: the backlog is at most b + r T."},
    "TH_OUTPUT": {"hyps": ["stability", "causal"], "text": "Same setting, causal server: the output has token-bucket arrival curve (b + r T, r)."},
    "TH_CONCAT": {"hyps": [], "text": "Two servers in sequence offering rate-latency service curves (R1, T1) and (R2, T2) together offer the rate-latency service curve (min(R1, R2), T1 + T2)."},
    "TH_BLIND": {"hyps": ["strict", "stability"], "text": "Blind multiplexing: a server offering a STRICT rate-latency service curve (R, T), shared with cross traffic constrained by token bucket (bc, rc) with rc < R, offers the flow of interest the rate-latency service curve (R - rc, (R T + bc)/(R - rc)), whatever the scheduling."},
    "TH_FIFO_AGG": {"hyps": ["fifo", "stability"], "text": "FIFO server with rate-latency service curve (R, T) for the aggregate: if the aggregate arrival curve is the token bucket (sum b, sum r) with sum r <= R, every flow's delay is at most T + (sum b)/R."},
    "TH_TB_SUM": {"hyps": [], "text": "The sum of token buckets (b1, r1) and (b2, r2) is the token bucket (b1 + b2, r1 + r2); an aggregate of flows has the sum of their arrival curves as arrival curve."},
}

# A plausible-but-wrong card (for the context ablation, RQ3): drops the strictness
# hypothesis of TH_BLIND and the stability hypothesis of TH_DELAY.
WRONG_CARDS = {
    "TH_BLIND": "Blind multiplexing: a server offering a rate-latency service curve (R, T), shared with cross traffic constrained by token bucket (bc, rc), offers the flow of interest the rate-latency service curve (R - rc, (R T + bc)/(R - rc)), whatever the scheduling.",
    "TH_DELAY": "Token bucket (b, r) through a rate-latency server (R, T) with R > 0: every bit is delayed at most T + b/R.",
}
