"""Grade the difficulty-probe answers (study/tasks/probe/runs/*.json) with grader v2.

Each run file is {"model", "answers": [{"id", "answer"}]}. Writes private/probe_grades.json
(git-ignored: it quotes reference values) and prints a per-model table.

usage: python3 study/grader/probe.py
"""
from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROBE = HERE.parent / "tasks" / "probe"
sys.path.insert(0, str(HERE))
import grade as G  # noqa: E402

POLICIES = {"strict": ("deny", "require"), "no_hyp_names": ("deny", "ignore"),
            "gaps_ok": ("allow", "require"), "lenient": ("allow", "ignore")}


def main():
    insts = {i["id"]: i for i in json.loads((PROBE / "instances.json").read_text())}
    clos = {iid: G.closure(G.Net(inst)) for iid, inst in insts.items()}
    out = {"instances": sorted(insts), "models": {}}
    for f in sorted((PROBE / "runs").glob("*.json")):
        d = json.loads(f.read_text())
        model = d.get("model") or f.stem
        res = []
        for a in d["answers"]:
            ans = a.get("answer") if isinstance(a.get("answer"), dict) else {}
            row = {"id": a["id"], "family": insts[a["id"]].get("family")}
            for p, (gaps, hyps) in POLICIES.items():
                g = G.grade(insts[a["id"]], ans, gaps=gaps, hyps=hyps, clos=clos[a["id"]])
                row[p] = {k: g.get(k) for k in ("verdict", "code", "first_error_step", "detail", "value_cat", "value_ok")}
                if p == "strict":
                    row["steps"] = g["steps"]
                    row["reference"] = g["reference"]
            res.append(row)
        out["models"][model] = {"file": f.name, "answers": res}
    priv = HERE / "private"
    priv.mkdir(exist_ok=True)
    (priv / "probe_grades.json").write_text(json.dumps(out, indent=1))
    print(f"{'model':<34} n  value  VALID strict / no_hyp_names / gaps_ok / lenient   right-value-invalid (strict, lenient)   first-error codes (strict)")
    for model, m in out["models"].items():
        rs = m["answers"]
        n = len(rs)
        val = sum(r["strict"]["value_ok"] for r in rs)
        ok = {p: sum(r[p]["verdict"] in ("VALID", "VALID_LOOSE") for r in rs) for p in POLICIES}
        exact_ok = {p: sum(r[p]["verdict"] == "VALID" for r in rs) for p in POLICIES}
        rvi = {p: sum(r["strict"]["value_ok"] and r[p]["verdict"] not in ("VALID", "VALID_LOOSE") for r in rs) for p in POLICIES}
        codes = Counter(r["strict"]["code"] for r in rs if r["strict"]["verdict"] == "INVALID")
        und = sum(r["strict"]["verdict"] == "UNDECIDED" for r in rs)
        print(f"{model:<34} {n:<2} {val:>2}/{n}  {exact_ok['strict']:>2} / {exact_ok['no_hyp_names']:>2} / {exact_ok['gaps_ok']:>2} / "
              f"{exact_ok['lenient']:>2} (+loose {ok['lenient'] - exact_ok['lenient']})   {rvi['strict']}/{val}, {rvi['lenient']}/{val}"
              f"   {dict(codes)}" + (f" undecided {und}" if und else ""))
    print()
    print("per item, strict verdicts (V valid, L valid-loose, I invalid, U undecided, N no derivation):")
    models = list(out["models"])
    print("      " + " ".join(f"{m[:12]:>12}" for m in models))
    for iid in sorted(insts):
        cells = []
        for m in models:
            r = next((x for x in out["models"][m]["answers"] if x["id"] == iid), None)
            if r is None:
                cells.append(f"{'-':>12}")
                continue
            v = {"VALID": "V", "VALID_LOOSE": "L", "INVALID": "I", "UNDECIDED": "U", "NO_DERIVATION": "N"}[r["strict"]["verdict"]]
            c = r["strict"]["code"] or ""
            cells.append(f"{(v + ' ' + c + ' ' + r['strict']['value_cat'][:5]).strip():>12}")
        print(f"{iid:<5} " + " ".join(cells))


if __name__ == "__main__":
    main()
