"""Structured instances for the prototype's derive items (proto/items/{main,dev}/items.json).

The prototype stored only the rendered problem texts (and, privately, reference steps). This
script rebuilds each derive item as a structured instance in the grader's format

  {"id", "tier", "servers": {name: {"R", "T", "strict", "fifo"}},
   "flows": {name: {"b", "r", "path"}}, "foi", "ask", optional "at", "method"}

by reading the numbers from the text, then RENDERS the text again from the instance with the
generator's own templates and checks that it equals the stored item text character for
character. No reference value is read or written here.

usage: python3 study/grader/instances.py      writes study/grader/instances/{main,dev}.json
"""
from __future__ import annotations

import json
import re
import sys
from fractions import Fraction as Q
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROTO = HERE.parents[1] / "proto"
UNITS = "Units: bursts and backlogs in kbit, rates in Mbit/s (= kbit/ms), latencies and delays in ms."
SEEDS = {"main": 2026, "dev": 7}


def q(x) -> str:
    """The generator's number format."""
    return f"{float(x):.6g}"


def s(x: Q) -> str:
    return str(x) if x.denominator != 1 else str(x.numerator)


def pairs(text):
    """All 'name = number' pairs in order (name in b, r, R, T)."""
    return [(n, Q(v)) for n, v in re.findall(r"\b(b|r|R|T) = (\d+(?:\.\d+)?)", text)]


def take(ps, names):
    got = [v for _, v in ps[:len(names)]]
    assert [n for n, _ in ps[:len(names)]] == list(names), (ps[:len(names)], names)
    del ps[:len(names)]
    return got


def srv(R, T, strict=False, fifo=False):
    return {"R": s(R), "T": s(T), "strict": strict, "fifo": fifo}


def flw(b, r, path):
    return {"b": s(b), "r": s(r), "path": path}


def ask_of(task: str) -> str:
    if "backlog" in task:
        return "backlog"
    if "output" in task:
        return "output"
    return "delay"


def parse(item: dict) -> dict:
    tier, text = item["tier"], item["text"]
    ps = pairs(text.replace(UNITS, ""))
    inst = {"id": item["id"], "tier": tier}
    if tier == "T1":
        b, r, R, T = take(ps, "brRT")
        inst.update(servers={"S1": srv(R, T)}, flows={"f": flw(b, r, ["S1"])}, foi="f", ask=ask_of(item["task"]))
        if inst["ask"] == "backlog":
            inst["at"] = "S1"
    elif tier in ("T2", "T2-sibling"):
        b, r = take(ps, "br")
        n = len(ps) // 2
        servers = {}
        for i in range(n):
            R, T = take(ps, "RT")
            servers[f"S{i + 1}"] = srv(R, T)
        inst.update(servers=servers, flows={"f": flw(b, r, list(servers))}, foi="f", ask="delay")
    elif tier in ("T3a", "T3a-sibling"):
        strict = tier == "T3a"
        b, r, R1, T1, R2, T2, b1, r1, b2, r2 = take(ps, "brRTRTbrbr")
        inst.update(servers={"S1": srv(R1, T1, strict), "S2": srv(R2, T2, strict)},
                    flows={"f": flw(b, r, ["S1", "S2"]), "c1": flw(b1, r1, ["S1"]), "c2": flw(b2, r2, ["S2"])},
                    foi="f", ask="delay")
        if strict:
            inst["method"] = "SFA"
    elif tier == "T3b":
        b, r, bc, rc, R1, T1, R2, T2 = take(ps, "brbrRTRT")
        inst.update(servers={"S1": srv(R1, T1, True), "S2": srv(R2, T2, True)},
                    flows={"f": flw(b, r, ["S1", "S2"]), "c1": flw(bc, rc, ["S1", "S2"])}, foi="f", ask="delay",
                    method="SFA")
    elif tier in ("T4", "T4-sibling"):
        R, T, *fl = take(ps, "RTbrbrbr")
        strict = "as a STRICT service curve" in text
        fifo = tier == "T4"
        inst.update(servers={"S1": srv(R, T, strict, fifo)},
                    flows={f"f{i + 1}": flw(fl[2 * i], fl[2 * i + 1], ["S1"]) for i in range(3)}, foi="f1", ask="delay")
    else:
        raise ValueError(tier)
    assert not ps, (item["id"], ps)
    return inst


# ---- the generator's templates (copied from proto/gen/generate.py) used to re-render each text ----

def render(inst: dict) -> str:
    t = inst["tier"]
    S = {k: (Q(v["R"]), Q(v["T"])) for k, v in inst["servers"].items()}
    F = {k: (Q(v["b"]), Q(v["r"])) for k, v in inst["flows"].items()}
    if t == "T1":
        (b, r), (R, T) = F["f"], S["S1"]
        text = (f"A flow with token-bucket arrival curve (b = {q(b)} kbit, r = {q(r)} Mbit/s) crosses a server "
                f"offering the rate-latency service curve (R = {q(R)} Mbit/s, T = {q(T)} ms). The server is causal.")
    elif t == "T2":
        (b, r) = F["f"]
        desc = "; ".join(f"server {i+1}: R = {q(R)} Mbit/s, T = {q(T)} ms" for i, (R, T) in enumerate(S.values()))
        text = (f"A flow with token-bucket arrival curve (b = {q(b)} kbit, r = {q(r)} Mbit/s) crosses {len(S)} servers "
                f"in sequence, each offering a rate-latency service curve ({desc}). All servers are causal.")
    elif t == "T3a":
        (b, r), (R1, T1), (R2, T2), (b1, r1), (b2, r2) = F["f"], S["S1"], S["S2"], F["c1"], F["c2"]
        text = (f"A flow of interest with token-bucket arrival curve (b = {q(b)} kbit, r = {q(r)} Mbit/s) crosses two "
                f"servers in sequence. Server i offers a STRICT rate-latency service curve to the aggregate of all traffic "
                f"it serves (server 1: R = {q(R1)} Mbit/s, T = {q(T1)} ms; server 2: R = {q(R2)} Mbit/s, "
                f"T = {q(T2)} ms). The scheduling policy is unknown. At server 1 a cross flow with token bucket "
                f"(b = {q(b1)} kbit, r = {q(r1)} Mbit/s) joins and leaves after server 1; at server 2 another cross flow "
                f"(b = {q(b2)} kbit, r = {q(r2)} Mbit/s) joins and leaves after server 2.")
    elif t == "T3b":
        (b, r), (bc, rc), (R1, T1), (R2, T2) = F["f"], F["c1"], S["S1"], S["S2"]
        text = (f"A flow of interest (token bucket b = {q(b)} kbit, r = {q(r)} Mbit/s) and one cross flow (token bucket "
                f"b = {q(bc)} kbit, r = {q(rc)} Mbit/s at the network entry) both cross the same two servers in sequence. "
                f"Each server offers a STRICT rate-latency service curve to the aggregate (server 1: R = {q(R1)} Mbit/s, "
                f"T = {q(T1)} ms; server 2: R = {q(R2)} Mbit/s, T = {q(T2)} ms). The scheduling "
                f"policy is unknown. Note that the cross flow's arrival curve at server 2 is not its entry curve.")
    elif t == "T4":
        (R, T) = S["S1"]
        f = [F[f"f{i}"] for i in (1, 2, 3)]
        strict = inst["servers"]["S1"]["strict"]
        text = (f"Three flows share one FIFO server offering the rate-latency service curve (R = {q(R)} Mbit/s, T = {q(T)} ms) "
                f"to their aggregate{' as a STRICT service curve' if strict else ' (not known to be strict)'}. Their token-bucket arrival "
                f"curves are flow 1: (b = {q(f[0][0])} kbit, r = {q(f[0][1])} Mbit/s), flow 2: (b = {q(f[1][0])}, r = {q(f[1][1])}), "
                f"flow 3: (b = {q(f[2][0])}, r = {q(f[2][1])}).")
    elif t == "T3a-sibling":
        (b, r), (R1, T1), (R2, T2), (b1, r1), (b2, r2) = F["f"], S["S1"], S["S2"], F["c1"], F["c2"]
        text = (f"A flow of interest with token-bucket arrival curve (b = {q(b)} kbit, r = {q(r)} Mbit/s) crosses two servers in "
                f"sequence. Server i offers a rate-latency service curve (NOT known to be strict) to the aggregate of all traffic it "
                f"serves (server 1: R = {q(R1)} Mbit/s, T = {q(T1)} ms; server 2: R = {q(R2)} Mbit/s, "
                f"T = {q(T2)} ms). The scheduling policy is unknown. At server 1 a cross flow (b = {q(b1)} kbit, "
                f"r = {q(r1)} Mbit/s) joins and leaves after server 1; at server 2 another cross flow (b = {q(b2)} kbit, "
                f"r = {q(r2)} Mbit/s) joins and leaves after server 2.")
    elif t == "T4-sibling":
        (R, T) = S["S1"]
        f = [F[f"f{i}"] for i in (1, 2, 3)]
        text = (f"Three flows share one server offering the rate-latency service curve (R = {q(R)} Mbit/s, T = {q(T)} ms) to their "
                f"aggregate (not known to be strict). The scheduling policy is unknown (not FIFO). Token buckets: flow 1 (b = {q(f[0][0])} kbit, "
                f"r = {q(f[0][1])} Mbit/s), flow 2 (b = {q(f[1][0])}, r = {q(f[1][1])}), flow 3 (b = {q(f[2][0])}, r = {q(f[2][1])}).")
    elif t == "T2-sibling":
        (b, r), (R1, T1), (R2, T2) = F["f"], S["S1"], S["S2"]
        text = (f"A flow with token-bucket arrival curve (b = {q(b)} kbit, r = {q(r)} Mbit/s) crosses two servers in sequence with "
                f"rate-latency service curves (server 1: R = {q(R1)} Mbit/s, T = {q(T1)} ms; server 2: R = {q(R2)} Mbit/s, "
                f"T = {q(T2)} ms). All servers are causal.")
    else:
        raise ValueError(t)
    return text.strip() + "\n" + UNITS


def build_split(split: str) -> list:
    items = json.loads((PROTO / "items" / split / "items.json").read_text())
    out = []
    for it in items:
        if it["type"] != "derive":
            continue
        inst = parse(it)
        assert render(inst) == it["text"], f"render mismatch for {it['id']}"
        out.append(inst)
    return out


def check_against_generator(split: str, insts: list) -> None:
    """Optional: the generator (proto/gen/generate.py, build() only, nothing written) yields the same items."""
    sys.path.insert(0, str(PROTO))
    from gen.generate import build  # noqa: E402
    B = build(SEEDS[split])
    stored = json.loads((PROTO / "items" / split / "items.json").read_text())
    assert B.items == stored, f"generator output differs from stored items for {split}"


def main():
    (HERE / "instances").mkdir(exist_ok=True)
    for split in ("main", "dev"):
        insts = build_split(split)
        check_against_generator(split, insts)
        (HERE / "instances" / f"{split}.json").write_text(json.dumps(insts, indent=1) + "\n")
        print(f"{split}: {len(insts)} derive instances; every text re-rendered identically; generator seed "
              f"{SEEDS[split]} reproduces the stored items")


if __name__ == "__main__":
    main()
