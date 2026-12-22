"""Cross-check probe references against panco (an independent NC tool).

Expected relations (the reference is the tightest bound derivable with the closed theorem list):
  - single-flow or exact-match cases: panco value == reference
  - blind (strict, unknown scheduling) networks: panco BlindLP (tight LP bound) <= reference
  - FIFO networks: panco FIFO methods (stronger FIFO theorems) <= reference
A panco value ABOVE the reference would mean the reference is not a valid bound.

usage: .venv/bin/python study/tasks/probe/crosscheck.py   (needs lp_solve on PATH)
Writes private/crosscheck.json (values derive from the private references).
"""
import json
import os
import sys
import tempfile
from pathlib import Path

import panco.lpSolvePath
panco.lpSolvePath.LPSOLVEPATH = panco.lpSolvePath.LPSOLVEPATH or ["lp_solve", "-s5"]
from panco.blind.blindLP import BlindLP  # noqa: E402
from panco.descriptor.curves import RateLatency, TokenBucket  # noqa: E402
from panco.descriptor.flow import Flow  # noqa: E402
from panco.descriptor.network import Network  # noqa: E402
from panco.descriptor.server import Server  # noqa: E402
from panco.fifo.fifoLP import FifoLP  # noqa: E402
from panco.fifo.sfaLP import SfaLP  # noqa: E402
from panco.fifo.tfaLP import TfaLP  # noqa: E402

HERE = Path(__file__).resolve().parent
F = lambda x: float(eval(str(x)))  # noqa: E731  (exact strings like "7/3")


def to_panco(inst):
    names = list(inst["servers"])
    servers = [Server([RateLatency(F(inst["servers"][k]["R"]), F(inst["servers"][k]["T"]))], []) for k in names]
    order = [inst["foi"]] + [g for g in inst["flows"] if g != inst["foi"]]
    flows = [Flow([TokenBucket(F(inst["flows"][g]["b"]), F(inst["flows"][g]["r"]))],
                  [names.index(k) for k in inst["flows"][g]["path"]]) for g in order]
    return Network(servers, flows), names


def main():
    insts = json.loads((HERE / "instances.json").read_text())
    refs = json.loads((HERE / "private" / "reference.json").read_text())
    rows = []
    with tempfile.TemporaryDirectory() as d:
        os.chdir(d)  # panco writes some LP files (blind_tree.lp, fifoLP_delay.lp) into the working directory
        for inst in insts:
            ref = refs[inst["id"]]["reference"]
            net, names = to_panco(inst)
            row = {"id": inst["id"], "family": refs[inst["id"]]["family"], "ask": inst["ask"]}
            strict = all(v["strict"] for v in inst["servers"].values())
            fifo = all(v["fifo"] for v in inst["servers"].values())
            if inst["ask"] == "delay":
                row["reference"] = ref.get("value")
                if strict:
                    row["panco_blind_lp"] = BlindLP(net, filename=os.path.join(d, "b.lp")).delay(0)
                if fifo:
                    row["panco_fifo_tfa"] = TfaLP(net, filename=os.path.join(d, "t.lp")).delay(0)
                    row["panco_fifo_sfa"] = SfaLP(net, filename=os.path.join(d, "s.lp")).delay(0)
                    row["panco_fifo_plp"] = FifoLP(net, filename=os.path.join(d, "f.lp")).delay(0)
                    row["panco_fifo_elp"] = FifoLP(net, polynomial=False, filename=os.path.join(d, "e.lp")).delay(0)
                if ref.get("value") is not None:
                    rv = F(ref["exact"])
                    # tight method for the server model: exact FIFO LP if all servers are FIFO, else the blind LP
                    tight = row.get("panco_fifo_elp") if fifo else row.get("panco_blind_lp")
                    row["panco_tight"] = tight
                    row["sound"] = None if tight is None else rv >= tight - 1e-6 * max(1, rv)
                    row["price_of_theorem_list"] = None if tight is None else (rv - tight) / tight
            elif inst["ask"] == "backlog":
                row["reference"] = ref["value"]
                # backlog at server 2 of a single flow: panco on the sub-network server 2 with the server-1 output curve
                s1, s2 = inst["servers"]["S1"], inst["servers"]["S2"]
                f = inst["flows"]["f"]
                b_out = F(f["b"]) + F(f["r"]) * F(s1["T"])
                # a zero cross flow works around a panco index bug for single-flow networks
                sub = Network([Server([RateLatency(F(s2["R"]), F(s2["T"]))], [])],
                              [Flow([TokenBucket(b_out, F(f["r"]))], [0]), Flow([TokenBucket(0, 0)], [0])])
                row["panco_blind_backlog_s2"] = BlindLP(sub, filename=os.path.join(d, "bb.lp")).backlog(0)
                row["sound"] = abs(row["panco_blind_backlog_s2"] - F(ref["exact"])) < 1e-6
            else:
                row["reference"] = [ref["b_out"], ref["r_out"]]
                row["note"] = "output curve: checked by hand (b + r * total residual latency); panco has no output-curve API used here"
            rows.append(row)
            print(json.dumps(row))
    (HERE / "private" / "crosscheck.json").write_text(json.dumps(rows, indent=1))


if __name__ == "__main__":
    sys.exit(main())
