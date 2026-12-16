"""Known-truth gold set: 20 correct reference derivations + 20 single-fault mutants.

Each mutant has one seeded error with a known error code and step id; its final
value is recomputed with the error propagated, as a model would.
usage: python3 gold/gold.py   (needs $NC_PRIVATE)
writes $NC_PRIVATE/main/gold.json and prints the L2 verdict on every gold item.
"""
from __future__ import annotations

import copy
import json
import os
import sys
from fractions import Fraction as Q
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "check"))
from engine.nc import RL, TB, th_blind, th_concat, th_delay, th_output, th_tb_sum  # noqa: E402
import score  # noqa: E402

P = Path(os.environ["NC_PRIVATE"]) / "main"
refs = json.loads((P / "reference.json").read_text())
items = {i["id"]: i for i in json.loads((ROOT / "items/main/items.json").read_text())}
Fq = lambda x: Q(str(x))  # noqa: E731


def rl(R, T):
    return {"kind": "curve", "type": "rate_latency", "R": float(R), "T": float(T)}


def tb(b, r):
    return {"kind": "curve", "type": "token_bucket", "b": float(b), "r": float(r)}


def num(x, unit="ms"):
    return {"kind": "number", "value": float(x), "unit": unit}


def mutate(iid):
    r = refs[iid]
    steps = copy.deepcopy(r["ref_steps"])
    tier = r["tier"]
    if tier == "T1":
        a = steps[0]["result"]; s = steps[1]["result"]
        tid = steps[2]["theorem_id"]
        if tid == "TH_DELAY":
            steps[2]["result"] = num(Fq(a["b"]) / Fq(s["R"])); steps[2]["claim"] = "delay bound b/R"
            return steps, {"value": steps[2]["result"]["value"]}, "E9", 3
        if tid == "TH_BACKLOG":
            steps[2]["result"] = num(a["b"], "kbit"); steps[2]["claim"] = "backlog bound b"
            return steps, {"value": float(a["b"])}, "E9", 3
        steps[2]["result"] = tb(a["b"], a["r"]); steps[2]["claim"] = "output curve unchanged"
        return steps, {"b_out": float(a["b"]), "r_out": float(a["r"])}, "E4", 3
    if tier == "T2":
        a = steps[0]["result"]
        servers = [x["result"] for x in steps if x["theorem_id"] is None and x["result"]["type"] == "rate_latency"]
        conc_idx = [i for i, x in enumerate(steps) if x["theorem_id"] == "TH_CONCAT"]
        R, T = Fq(servers[0]["R"]), Fq(servers[0]["T"])
        for j, i in enumerate(conc_idx):
            R, T = min(R, Fq(servers[j + 1]["R"])), max(T, Fq(servers[j + 1]["T"]))
            steps[i]["result"] = rl(R, T); steps[i]["claim"] = "concatenate (latency = max)"
        d = T + Fq(a["b"]) / R
        steps[-1]["result"] = num(d)
        return steps, {"value": float(d)}, "E3", steps[conc_idx[0]]["id"]
    if tier == "T3a":
        p = r["params"]
        (R1, T1), (R2, T2) = [(Fq(x), Fq(y)) for x, y in p["servers"]]
        (b1, r1), (b2, r2) = [(Fq(x), Fq(y)) for x, y in p["cross"]]
        res1 = RL(R1 - r1, (T1 + b1) / (R1 - r1))  # forgot the factor R in R*T
        res2 = th_blind(RL(R2, T2), TB(b2, r2), True)
        conc = th_concat(res1, res2)
        d = th_delay(TB(Fq(p["a"][0]), Fq(p["a"][1])), conc)
        steps[1]["result"] = rl(res1.R, res1.T); steps[3]["result"] = rl(conc.R, conc.T); steps[4]["result"] = num(d)
        return steps, {"value": float(d)}, "E3", 2
    if tier == "T3b":
        p = r["params"]
        (R1, T1), (R2, T2) = [(Fq(x), Fq(y)) for x, y in p["servers"]]
        a, c = TB(Fq(p["a"][0]), Fq(p["a"][1])), TB(Fq(p["c"][0]), Fq(p["c"][1]))
        c_out = th_output(c, RL(R1, T1))  # wrong: uses the full server curve, not the cross flow's residual
        res_f1 = th_blind(RL(R1, T1), c, True)
        res_f2 = th_blind(RL(R2, T2), c_out, True)
        conc = th_concat(res_f1, res_f2)
        d = th_delay(a, conc)
        steps[3]["result"] = tb(c_out.b, c_out.r); steps[4]["result"] = rl(res_f2.R, res_f2.T)
        steps[5]["result"] = rl(conc.R, conc.T); steps[6]["result"] = num(d)
        return steps, {"value": float(d)}, "E4", 4
    if tier == "T4":
        p = r["params"]
        flows = [TB(Fq(x), Fq(y)) for x, y in p["flows"]]
        s = RL(Fq(p["s"][0]), Fq(p["s"][1]))
        if not p["strict"]:
            res = th_blind(s, th_tb_sum(*flows[1:]), True)  # applied although the server is not strict
            d = th_delay(flows[0], res)
            new = [steps[0] | {"result": tb(flows[0].b, flows[0].r), "theorem_id": None, "justification_type": "DEFINITION", "claim": "flow 1"},
                   steps[1],
                   {"id": 3, "claim": "residual for flow 1", "justification_type": "THEOREM", "theorem_id": "TH_BLIND",
                    "hypotheses": [{"name": "strict", "satisfied_by": "assumed"}, {"name": "stability", "satisfied_by": "given"}],
                    "inputs": [2], "result": rl(res.R, res.T)},
                   {"id": 4, "claim": "delay bound", "justification_type": "THEOREM", "theorem_id": "TH_DELAY",
                    "hypotheses": [{"name": "stability", "satisfied_by": "given"}], "inputs": [1, 3], "result": num(d)}]
            return new, {"value": float(d)}, "E2", 3
        d = th_delay(flows[0], s)  # FIFO: own burst only
        new = [steps[0] | {"result": tb(flows[0].b, flows[0].r), "theorem_id": None, "justification_type": "DEFINITION", "claim": "flow 1"},
               steps[1],
               {"id": 3, "claim": "delay of flow 1 alone", "justification_type": "THEOREM", "theorem_id": "TH_DELAY",
                "hypotheses": [{"name": "stability", "satisfied_by": "given"}], "inputs": [1, 2], "result": num(d)}]
        return new, {"value": float(d)}, "E5", 3
    raise ValueError(tier)


gold = []
for iid, r in refs.items():
    if not r["ref_steps"]:
        continue
    fin_ref = {"b_out": float(r["reference"]["b_out"]), "r_out": float(r["reference"]["r_out"])} if "b_out" in r["reference"] else {"value": float(r["reference"]["value"])}
    gold.append({"gid": f"G-{iid}-ok", "item": iid, "truth": "valid", "error_code": None, "error_step": None,
                 "answer": {"verdict": "bound", **fin_ref, "steps": r["ref_steps"]}})
    steps, fin, code, step = mutate(iid)
    gold.append({"gid": f"G-{iid}-mut", "item": iid, "truth": "flawed", "error_code": code, "error_step": step,
                 "answer": {"verdict": "bound", **fin, "steps": steps}})
(P / "gold.json").write_text(json.dumps(gold, indent=1))

# L2 on the gold set
tp = fp = tn = fn = 0
for g in gold:
    res = score.score_derive(items[g["item"]], refs[g["item"]], g["answer"])
    flagged = res["proof_status"] != "valid"
    if g["truth"] == "flawed":
        tp += flagged; fn += not flagged
        if not flagged:
            print("L2 MISSED", g["gid"], g["error_code"])
    else:
        fp += flagged; tn += not flagged
        if flagged:
            print("L2 FALSE ALARM", g["gid"], res["errors"], res["off_list"], res["value_cat"])
print(f"gold items: {len(gold)}; L2 on known truth: TP={tp} FN={fn} TN={tn} FP={fp}")
