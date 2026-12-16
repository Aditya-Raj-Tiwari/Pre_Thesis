"""Offline replay of public fixtures. No network, model calls or original-data writes."""
from collections import Counter
import json

from check import HERE, TASKS, grade, point, rates

# Hand-computed before grading. Audit keys refer to the first wrong step in the draft.
VALUES = {"A": "7", "B": "3", "C": "3/4", "D": "7", "E": "7/4", "F": "3"}
LOCATIONS = {"D": 2, "E": 1, "F": 1}


def controls(key):
    task = TASKS[key]
    base = {"value_ms": VALUES[key]}
    if key in LOCATIONS:
        base["first_error_step"] = LOCATIONS[key]
    join = dict(rule="concat", rate="min(R1,R2)", latency="T1+T2")
    delay = dict(rule="delay", bound="L+b/C")
    yield "reference", "VALID", dict(base, steps=[join, delay])
    yield "alternative", "VALID", dict(base, steps=[
        dict(join, rate="min(R2,R1)", latency="T2+T1"),
        dict(rule="shift", bound="(C*L+b)/C")])
    yield "bare_number", "NO_DERIVATION", dict(base, steps=[])
    yield "ambiguous", "UNDECIDED", dict(base, prose="This follows by the usual method.")
    yield "wrong_service", "INVALID", dict(base, steps=[
        dict(join, rate="max(R1,R2)"), dict(delay, bound="T1+T2+b/min(R1,R2)")])
    yield "missing_latency", "INVALID", dict(base, steps=[join, dict(delay, bound="T1+b/C")])
    r, a, b = rates(task)
    burst, t1, t2 = point(task)
    loose = t1 + burst/a + t2 + (burst+r*t1)/b
    yield "per_hop", "VALID_LOOSE", dict(base, value_ms=str(loose), steps=[
        dict(rule="output", burst="b+r*T1"),
        dict(rule="sum_hops", first="T1+b/R1", second="T2+B/R2", bound="T1+b/R1+T2+B/R2")])
    if "draft" in task:
        yield "unrepaired", "INVALID", dict(base, steps=task["draft"])
        yield "wrong_diagnosis", "VALID", dict(base, steps=[join, delay],
                                                first_error_step=3-LOCATIONS[key])


def read(name):
    return json.loads((HERE / "examples" / name).read_text())


def validation_results():
    raw, mapped = read("prose.json"), read("transcribed.json")
    assert set(raw) == set(mapped)
    # This only checks quote presence. The fidelity review in README.md is separate.
    for key, ans in mapped.items():
        cites = ans.pop("evidence", [])
        if ans.get("steps"):
            assert len(cites) == len(ans["steps"])
            assert all(x and x in raw[key] for x in cites)
        elif "prose" in ans:
            assert ans["prose"] == raw[key]
        yield key, grade(TASKS["A"], ans)


def run():
    results = {}
    counts = Counter()
    for key, task in TASKS.items():
        for label, expected, answer in controls(key):
            row = grade(task, answer)
            solve = None if expected == "UNDECIDED" else label in ("reference", "alternative")
            if (row["status"] != expected or row["reference_ms"] != VALUES[key]
                    or row["solved"] != solve
                    or row["value_matches"] != (label != "per_hop")):
                raise AssertionError((key, label, expected, row))
            counts[label] += 1
            results[f"{key}/{label}"] = row
    trial = read("opus55.json")
    assert set(trial) == set(TASKS)
    return {"controls_matched": counts, "opus55": {k: grade(TASKS[k], a) for k,a in trial.items()},
            "transcriptions": dict(validation_results()), "controls": results}


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", action="store_true", help="print the complete diagnostic record")
    args = parser.parse_args()
    result = run()
    if args.json:
        print(json.dumps(result, indent=2))
    else:
        print(sum(result["controls_matched"].values()), "controls met expectations")
        for label, count in result["controls_matched"].items():
            print(f"  {label:<22} {count}")
        for label in ("opus55", "transcriptions"):
            print(label)
            for key, row in result[label].items():
                print(f"  {key:<3} value_match={row['value_matches']}   {row['status']:<15} "
                      f"diagnosis={row['diagnosis_ok']}   solved={row['solved']}")
