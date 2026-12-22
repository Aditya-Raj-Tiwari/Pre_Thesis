"""How often does a tolerance-based value check accept a burst-propagation error (E4)?

For the two families where a cross flow's burst must be carried downstream (cross-feeds-in, shared-two-hop),
draw many random instances with the probe's parameter ranges, compute the reference (tightest valid bound
with the closed list) and the E4 value (cross flow's entry curve reused downstream), and report the share
of instances where |E4 - ref| / ref is within a tolerance tau. The result depends on the parameter ranges
(here the probe's: T in 0.1-0.6 ms, R in 20-100 Mbit/s, b in 2-12 kbit, r in 2-8 Mbit/s).
Exact worst cases (claim truth) are not computed here; see crosscheck.py.

usage: .venv/bin/python study/tasks/probe/tolerance_scan.py
"""
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import build as B  # noqa: E402

N = 2000
TAUS = [0.001, 0.005, 0.01, 0.02, 0.05]


def main():
    rng = random.Random(7)
    out = {}
    for fam in ("cross-feeds-in", "shared-two-hop"):
        rel = []
        tries = 0
        while len(rel) < N and tries < 20 * N:
            tries += 1
            b, r, R, T = B.draw(rng)
            if fam == "cross-feeds-in":
                inst = {"servers": {"S1": B.server(R(), T(), True, False), "S2": B.server(R(), T(), True, False),
                                    "S3": B.server(R(), T(), True, False)},
                        "flows": {"f": B.flow(b(), r(), ["S2", "S3"]), "c1": B.flow(b(), r(), ["S1", "S2"])},
                        "foi": "f", "ask": "delay"}
            else:
                inst = {"servers": {"S1": B.server(R(), T(), True, False), "S2": B.server(R(), T(), True, False)},
                        "flows": {"f": B.flow(b(), r(), ["S1", "S2"]), "c1": B.flow(b(), r(), ["S1", "S2"])},
                        "foi": "f", "ask": "delay"}
            if not B.stable(inst):
                continue
            ref, _, _ = B.best_delay(inst)
            e4 = B.traps(fam, inst)
            key = [k for k in e4 if k.startswith("E4")][0]
            v = float(e4[key])
            rel.append(abs(v - float(ref)) / float(ref))
        out[fam] = rel
        print(f"{fam}: n={len(rel)}  median rel. diff {sorted(rel)[len(rel)//2]:.4f}")
        for t in TAUS:
            print(f"   accepted by a value check with tolerance {t:>6.1%}: {sum(x <= t for x in rel) / len(rel):6.1%}")


if __name__ == "__main__":
    main()
