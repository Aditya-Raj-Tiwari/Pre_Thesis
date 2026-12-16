"""Reproduce the 16 matched controls and three-trial summary, without touching saved runs."""
from collections import Counter
from copy import deepcopy
import json
from pathlib import Path
import sys

from check import grade

PROTO = Path(__file__).resolve().parents[2] / "proto"
sys.path.insert(0, str(PROTO))
sys.path.insert(0, str(PROTO / "check"))
from score import score_derive
from gen.generate import build


def mutated(item, record):
    """Keep the original conclusion. Replace a specific step with a plausible wrong object."""
    steps = deepcopy(record["ref_steps"])
    old = deepcopy(steps)
    tier = item["tier"]
    if tier == "T2":
        # Claim that concatenating all the servers gives exactly the first server.
        steps[-2]["result"] = steps[1]["result"]
    elif tier == "T3a":
        steps[1]["result"], steps[2]["result"] = steps[2]["result"], steps[1]["result"]
    elif tier == "T3b":
        burst, rate = record["params"]["c"]
        steps[3]["result"] = dict(kind="curve", type="token_bucket", b=burst, r=rate)
    elif tier == "T4":
        burst, rate = record["params"]["flows"][0]
        steps[0]["result"] = dict(kind="curve", type="token_bucket", b=burst, r=rate)
    else:
        raise ValueError(tier)
    assert steps != old and steps[-1] == old[-1]
    return dict(verdict="bound", value=float(record["reference"]["value"]), steps=steps)


def run():
    data = build(2026)
    assert data.items == json.loads((PROTO / "items/main/items.json").read_text())
    passed, total, overlapping = Counter(), Counter(), {}
    for item in data.items:
        tier = item["tier"]
        if tier not in {"T2", "T3a", "T3b", "T4"}:
            continue
        key = item["id"]
        record = data.private[key]
        decoy = mutated(item, record)
        control = dict(decoy, steps=record["ref_steps"])
        assert score_derive(item, record, control)["proof_ok"]
        result = score_derive(item, record, decoy)
        assert result["value_ok"]
        total[tier] += 1
        passed[tier] += int(result["proof_ok"])
        # Exactly two original tasks fall in the new checker's two-server fragment.
        if tier == "T2" and len(record["ref_steps"]) == 5:
            f, s1, s2 = [s["result"] for s in record["ref_steps"][:3]]
            task = dict(b=f["b"], r=f["r"], R1=s1["R"], T1=s1["T"], R2=s2["R"], T2=s2["T"])
            task = {k: str(v) for k, v in task.items()}
            verdict = grade(task, dict(value_ms=str(decoy["value"]), steps=[
                dict(rule="concat", rate="R1", latency="T1"),
                dict(rule="delay", bound="T1+T2+b/min(R1,R2)")]))
            assert verdict["value_matches"] and verdict["method"]["step"] == 1
            overlapping[key] = verdict["status"]
    summary = {}
    rows = [json.loads(s) for s in (PROTO / "results/main/l1l2.jsonl").read_text().splitlines()]
    for model in sorted({s["model"] for s in rows}):
        rs = [s for s in rows if s["cond"] == "names" and s["model"] == model
              and s["tier"] in ("T1", "T2", "T3a", "T3b", "T4")]
        ids = {s["item"] for s in rs}
        assert len(ids) == 20 and len(rs) == 60
        assert all({s["sample"] for s in rs if s["item"] == i} == {"s1","s2","s3"} for i in ids)

        def trials(field):
            counts = [sum(s[field] for s in rs if s["item"] == i) for i in ids]
            return dict(total_of_60=sum(counts), any_of_20=sum(n > 0 for n in counts),
                        all_of_20=counts.count(3))

        gaps = [s for s in rs if s["value_ok"] and s["proof_status"] == "invalid"]
        sizes = Counter()
        for row in gaps:
            path = PROTO / "runs/main" / model / "names" / row["sample"] / (row["item"] + ".json")
            sizes[str(len(json.loads(path.read_text())["answer"]["steps"]))] += 1
        summary[model] = dict(value=trials("value_ok"), legacy_L2=trials("proof_ok"),
                              right_value_invalid=len(gaps), steps_in_gap=dict(sizes),
                              undecided=sum(s["proof_status"] == "undecided" for s in rs))
    return dict(saved_rows=len(rows), main_numeric=summary,
                modified_cases=dict(total=total, accepted_by_legacy=passed,
                                    two_node_replay=overlapping),
                queued=Counter(s["value_cat"] for s in rows if s["needs_review"]))


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
