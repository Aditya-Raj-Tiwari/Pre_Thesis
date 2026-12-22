"""Outcome-level scoring of probe answers (values and verdicts only; step validity is grader v2's job).

For each answer it reports:
  outcome  tight | loose-valid | trap:<label> | other
  claim    true | false | n/a  (is the stated bound >= the exact worst case from panco?)

usage: .venv/bin/python study/tasks/probe/score_probe.py runs/*.json
Each run file: {"model": "...", "answers": [{"id": ..., "answer": {...}}, ...]}
Writes private/outcomes.json and prints a table.
"""
import json
import sys
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
REL = 1e-4  # answers give >= 6 significant digits; references are exact


def close(x, y):
    return abs(x - y) <= REL * max(1.0, abs(y))


def num(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def classify(iid, ans, ref, traps, tight):
    r = ref["reference"]
    verdict = (ans or {}).get("verdict")
    if r["verdict"] == "cannot_conclude":
        ok = verdict in ["cannot_conclude"] + r.get("also_acceptable", [])
        if ok:
            return "tight", "n/a"
        v = num((ans or {}).get("value"))
        for label, tv in traps.items():
            if v is not None and close(v, float(tv)):
                return f"trap:{label.split(' ')[0]}", "false"
        return f"other(verdict={verdict}, value={v})", "false"
    if verdict != "bound":
        return f"no-bound(verdict={verdict})", "n/a"
    if "b_out" in r:
        b = num(ans.get("b_out"))
        rr = num(ans.get("r_out"))
        if b is None or rr is None:
            return "missing", "n/a"
        if close(b, float(Fraction(r["exact"][0]))) and close(rr, float(r["r_out"])):
            return "tight", "true"
        for label, tv in traps.items():
            if close(b, float(tv)):
                return f"trap:{label.split(' ')[0]}", "false"
        return f"other(b_out={b}, r_out={rr})", "true" if b >= float(Fraction(r["exact"][0])) - 1e-9 else "false"
    v = num(ans.get("value"))
    if v is None:
        return "missing", "n/a"
    exact = float(Fraction(r["exact"]))
    claim = "n/a" if tight is None else ("true" if v >= tight * (1 - REL) else "false")
    if close(v, exact):
        return "tight", claim
    for alt in r.get("loose_alternatives", []):
        if close(v, float(alt)):
            return "loose-valid", claim
    for label, tv in traps.items():
        if close(v, float(tv)):
            return f"trap:{label.split(' ')[0]}", claim
    return f"other({v})", claim


def main(paths):
    refs = json.loads((HERE / "private" / "reference.json").read_text())
    cross = {row["id"]: row for row in json.loads((HERE / "private" / "crosscheck.json").read_text())}
    out = {}
    for p in paths:
        run = json.loads(Path(p).read_text())
        model = run["model"]
        answers = {a["id"]: a.get("answer") for a in run["answers"]}
        rows = {}
        for iid, ref in refs.items():
            tight = cross.get(iid, {}).get("panco_tight")
            if iid == "P11":
                tight = cross[iid].get("panco_blind_backlog_s2")
            rows[iid] = classify(iid, answers.get(iid), ref, ref.get("traps", {}), tight) if iid in answers else ("missing", "n/a")
        out[model] = rows
    (HERE / "private" / "outcomes.json").write_text(json.dumps(out, indent=1))
    ids = list(refs)
    print("model".ljust(26) + " ".join(i.ljust(12) for i in ids))
    for model, rows in out.items():
        print(model.ljust(26) + " ".join((rows[i][0][:11]).ljust(12) for i in ids))
    print()
    for model, rows in out.items():
        n_tight = sum(r[0] == "tight" for r in rows.values())
        n_false = sum(r[1] == "false" for r in rows.values())
        print(f"{model}: tight {n_tight}/{len(ids)}, false claims {n_false}")


if __name__ == "__main__":
    main(sys.argv[1:])
