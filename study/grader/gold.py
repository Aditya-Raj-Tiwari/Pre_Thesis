"""Known-truth test sets for grader v2, and its confusion matrix on them.

All sets are built from the prototype generator's reference derivations (build(seed).private,
computed in memory; nothing is read from or written to proto/). Because they contain reference
derivations, the per-case results are written only to study/grader/private/ (git-ignored).

Sets (for each split, main = seed 2026 and dev = seed 7):
  ok          the 20 reference derivations (T1-T4)                         truth: valid
  proto_mut   the prototype's 20 single-fault mutants (proto/gold/gold.py,
              error propagated to the final value, as a model would)       truth: flawed at a known step
  legacy_mut  the 16 decoys that the old L2 checker accepted (study/senior_pilot/
              audit_legacy.py: one step replaced, final value kept)        truth: flawed at a known step
  perturb     every step result of every reference derivation scaled by 1.07
              in one component, later steps unchanged                       truth: flawed at that step
  swap_th     each THEOREM step cites another listed theorem of the same
              result type                                                   truth: flawed (E1) at that step
  unlisted    a required hypothesis removed from a THEOREM step             truth: flawed (E2 unlisted) at that step
  rounded4    every number rounded to 4 significant digits                  truth: valid
  dropped     one THEOREM step removed (not the last)                       reported only (GAP expected if needed later)

usage: python3 study/grader/gold.py      prints the matrix, writes private/gold_results.json
"""
from __future__ import annotations

import copy
import json
import sys
from collections import Counter, defaultdict
from fractions import Fraction as Q
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROTO = HERE.parents[1] / "proto"
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(PROTO))
import grade as G  # noqa: E402
from engine.nc import RL, TB, th_blind, th_concat, th_delay, th_output, th_tb_sum  # noqa: E402
from gen.generate import build  # noqa: E402

SEEDS = {"main": 2026, "dev": 7}
Fq = lambda x: Q(str(x))  # noqa: E731
SAME_TYPE = {"TH_DELAY": "TH_FIFO_AGG", "TH_FIFO_AGG": "TH_DELAY", "TH_BACKLOG": "TH_DELAY",
             "TH_BLIND": "TH_CONCAT", "TH_CONCAT": "TH_BLIND", "TH_OUTPUT": "TH_TB_SUM", "TH_TB_SUM": "TH_OUTPUT"}


def rl(R, T):
    return {"kind": "curve", "type": "rate_latency", "R": float(R), "T": float(T)}


def tb(b, r):
    return {"kind": "curve", "type": "token_bucket", "b": float(b), "r": float(r)}


def num(x, unit="ms"):
    return {"kind": "number", "value": float(x), "unit": unit}


def proto_mutate(r):
    """Copied from proto/gold/gold.py (mutate), with the reference record passed in."""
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


def legacy_mutate(record):
    """Copied from study/senior_pilot/audit_legacy.py (mutated): one step replaced, final value kept."""
    steps = copy.deepcopy(record["ref_steps"])
    tier = record["tier"]
    if tier == "T2":
        steps[-2]["result"] = steps[1]["result"]; idx = len(steps) - 2
    elif tier == "T3a":
        steps[1]["result"], steps[2]["result"] = steps[2]["result"], steps[1]["result"]; idx = 1
    elif tier == "T3b":
        burst, rate = record["params"]["c"]
        steps[3]["result"] = dict(kind="curve", type="token_bucket", b=burst, r=rate); idx = 3
    elif tier == "T4":
        burst, rate = record["params"]["flows"][0]
        steps[0]["result"] = dict(kind="curve", type="token_bucket", b=burst, r=rate); idx = 0
    else:
        return None
    return steps, steps[idx]["id"]


def final_of(ref):
    r = ref["reference"]
    return {"b_out": float(r["b_out"]), "r_out": float(r["r_out"])} if "b_out" in r else {"value": float(r["value"])}


def sig(x, n):
    return float(f"{float(x):.{n}g}")


def rounded(ans, n):
    a = copy.deepcopy(ans)
    for st in a["steps"]:
        res = st.get("result")
        if isinstance(res, dict):
            for k in ("b", "r", "R", "T", "value"):
                if isinstance(res.get(k), (int, float)):
                    res[k] = sig(res[k], n)
    for k in ("value", "b_out", "r_out"):
        if isinstance(a.get(k), (int, float)):
            a[k] = sig(a[k], n)
    return a


def perturb_result(res):
    res = copy.deepcopy(res)
    key = {"token_bucket": "b", "rate_latency": "T"}.get(res.get("type"), "value")
    res[key] = float(res[key]) * 1.07 if float(res[key]) != 0 else 0.5
    return res


def cases_for(split):
    B = build(SEEDS[split])
    insts = {i["id"]: i for i in json.loads((HERE / "instances" / f"{split}.json").read_text())}
    out = []
    for iid, r in B.private.items():
        if not r["ref_steps"]:
            continue
        inst = insts[iid]
        base = {"verdict": "bound", **final_of(r), "steps": r["ref_steps"]}
        out.append(dict(set="ok", item=iid, inst=inst, truth="valid", step=None, code=None, answer=base))
        steps, fin, code, step = proto_mutate(r)
        out.append(dict(set="proto_mut", item=iid, inst=inst, truth="flawed", step=step, code=code,
                        answer={"verdict": "bound", **fin, "steps": steps}))
        lm = legacy_mutate(r)
        if lm:
            out.append(dict(set="legacy_mut", item=iid, inst=inst, truth="flawed", step=lm[1], code=None,
                            answer={**base, "steps": lm[0]}))
        for i, st in enumerate(r["ref_steps"]):
            a = copy.deepcopy(base)
            a["steps"][i]["result"] = perturb_result(st["result"])
            if i == len(base["steps"]) - 1:   # the last step carries the final answer: keep them consistent
                v = a["steps"][i]["result"]
                if "value" in a and "value" in v:
                    a["value"] = v["value"]
                elif "b_out" in a:
                    a["b_out"] = v["b"]
            out.append(dict(set="perturb", item=iid, inst=inst, truth="flawed", step=st["id"], code=None, answer=a))
            tid = st.get("theorem_id")
            if tid in SAME_TYPE and not (tid == "TH_BACKLOG"):
                a = copy.deepcopy(base)
                a["steps"][i]["theorem_id"] = SAME_TYPE[tid]
                out.append(dict(set="swap_th", item=iid, inst=inst, truth="flawed", step=st["id"], code="E1", answer=a))
            if tid in G.REQUIRED_HYPS:
                a = copy.deepcopy(base)
                req = G.REQUIRED_HYPS[tid]
                a["steps"][i]["hypotheses"] = [h for h in st["hypotheses"] if h["name"] not in req]
                out.append(dict(set="unlisted", item=iid, inst=inst, truth="flawed", step=st["id"], code="E2_UNLISTED", answer=a))
            if st.get("justification_type") == "THEOREM" and i < len(base["steps"]) - 1:
                a = copy.deepcopy(base)
                del a["steps"][i]
                out.append(dict(set="dropped", item=iid, inst=inst, truth=None, step=st["id"], code=None, answer=a))
        out.append(dict(set="rounded4", item=iid, inst=inst, truth="valid", step=None, code=None, answer=rounded(base, 4)))
    return out


def run(policies=(("deny", "require"), ("allow", "ignore"))):
    results = []
    clos_cache = {}
    for split in SEEDS:
        for c in cases_for(split):
            key = (split, c["item"])
            if key not in clos_cache:
                clos_cache[key] = G.closure(G.Net(c["inst"]))
            for gaps, hyps in policies:
                g = G.grade(c["inst"], c["answer"], gaps=gaps, hyps=hyps, clos=clos_cache[key])
                results.append({"split": split, "set": c["set"], "item": c["item"], "truth": c["truth"],
                                "true_step": c["step"], "true_code": c["code"], "gaps": gaps, "hyps": hyps,
                                "verdict": g["verdict"], "code": g["code"], "step": g["first_error_step"],
                                "detail": g["detail"], "answer": c["answer"]})
    return results


def summarize(results):
    lines = []
    for gaps, hyps in sorted({(r["gaps"], r["hyps"]) for r in results}):
        rs = [r for r in results if r["gaps"] == gaps and r["hyps"] == hyps]
        lines.append(f"policy gaps={gaps} hyps={hyps}")
        by = defaultdict(list)
        for r in rs:
            by[r["set"]].append(r)
        for name in ("ok", "rounded4", "proto_mut", "legacy_mut", "perturb", "swap_th", "unlisted", "dropped"):
            grp = by.get(name, [])
            if not grp:
                continue
            verdicts = Counter(r["verdict"] for r in grp)
            if grp[0]["truth"] == "valid":
                okn = sum(r["verdict"] == "VALID" for r in grp)
                lines.append(f"  {name:<11} n={len(grp):<4} judged VALID {okn}/{len(grp)}   {dict(verdicts)}")
            elif grp[0]["truth"] == "flawed":
                flagged = [r for r in grp if r["verdict"] not in ("VALID", "VALID_LOOSE")]
                at = sum(str(r["step"]) == str(r["true_step"]) for r in flagged)
                codes = [r for r in flagged if r["true_code"]]
                code_ok = sum(r["code"] == r["true_code"] for r in codes)
                lines.append(f"  {name:<11} n={len(grp):<4} flagged {len(flagged)}/{len(grp)}, at the true step "
                             f"{at}/{len(grp)}" + (f", code agrees {code_ok}/{len(codes)}" if codes else "")
                             + f"   {dict(verdicts)}")
            else:
                lines.append(f"  {name:<11} n={len(grp):<4} {dict(verdicts)}  codes {dict(Counter(r['code'] for r in grp))}")
    return "\n".join(lines)


def main():
    results = run()
    priv = HERE / "private"
    priv.mkdir(exist_ok=True)
    (priv / "gold_results.json").write_text(json.dumps(results, indent=1))
    text = summarize(results)
    print(text)
    (priv / "gold_summary.txt").write_text(text + "\n")
    misses = [r for r in results if r["gaps"] == "deny" and r["hyps"] == "require" and (
        (r["truth"] == "valid" and r["verdict"] != "VALID") or
        (r["truth"] == "flawed" and (r["verdict"] in ("VALID", "VALID_LOOSE") or str(r["step"]) != str(r["true_step"]))))]
    for r in misses[:40]:
        print("MISS", r["split"], r["set"], r["item"], "true step", r["true_step"], "->", r["verdict"], r["code"], r["step"], r["detail"][:140])
    print(f"misses under the default policy: {len(misses)}")


if __name__ == "__main__":
    main()
