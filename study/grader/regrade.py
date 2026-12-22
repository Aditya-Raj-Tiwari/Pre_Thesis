"""Re-grade every stored prototype answer with grader v2 and compare with the old L2 checker.

Reads proto/runs/<split>/<model>/<cond>/<sample>/<item>.json (448 answers) and the old
results proto/results/<split>/l1l2.jsonl. Derive items are graded by grade.py; false-claim
and find-the-error items are not derivations and keep the old key-based grading (same code).

Writes (git-ignored, they quote reference values):
  private/regrade.jsonl        one row per answer: old and new verdicts, codes, details, per policy
  private/disagreements.md     every derive answer where old and new disagree, with the step-level reason
Prints the summary tables that REPORT.md quotes.

usage: python3 study/grader/regrade.py
"""
from __future__ import annotations

import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROTO = HERE.parents[1] / "proto"
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(PROTO / "check"))
import grade as G  # noqa: E402
import score as OLD  # noqa: E402  (proto/check/score.py, the old L2; imported, not run)

POLICIES = {"strict": ("deny", "require"), "no_hyp_names": ("deny", "ignore"),
            "gaps_ok": ("allow", "require"), "lenient": ("allow", "ignore")}
VALIDISH = ("VALID", "VALID_LOOSE")


def old_class(row):
    return row.get("proof_status") or ("valid" if row.get("proof_ok") else "invalid")


def new_class(v):
    return {"VALID": "valid", "VALID_LOOSE": "valid", "INVALID": "invalid", "UNDECIDED": "undecided",
            "NO_DERIVATION": "invalid"}[v]


def main():
    sys.path.insert(0, str(PROTO))
    from gen.generate import build  # build() only computes; nothing is written
    rows = []
    for split in ("main", "dev"):
        B = build({"main": 2026, "dev": 7}[split])
        gen_items = {i["id"]: i for i in B.items}
        insts = {i["id"]: i for i in json.loads((HERE / "instances" / f"{split}.json").read_text())}
        clos = {iid: G.closure(G.Net(inst)) for iid, inst in insts.items()}
        old = {(r["model"], r["cond"], r["sample"], r["item"]): r
               for r in map(json.loads, (PROTO / "results" / split / "l1l2.jsonl").read_text().splitlines())}
        for key, o in sorted(old.items()):
            model, cond, sample, iid = key
            f = PROTO / "runs" / split / model / cond / sample / f"{iid}.json"
            ans = json.loads(f.read_text())["answer"]
            row = {"split": split, "model": model, "cond": cond, "sample": sample, "item": iid, "tier": o["tier"],
                   "type": o["type"], "old_value_ok": o["value_ok"], "old_value_cat": o["value_cat"],
                   "old_status": old_class(o), "old_errors": o.get("errors"), "old_off_list": o.get("off_list")}
            if o["type"] != "derive":
                row.update(new={p: {"verdict": "KEY", "class": old_class(o)} for p in POLICIES})
                rows.append(row)
                continue
            rerun = OLD.score_derive(gen_items[iid], B.private[iid], ans)
            row["old_rerun_status"] = rerun["proof_status"]
            new = {}
            for p, (gaps, hyps) in POLICIES.items():
                g = G.grade(insts[iid], ans, gaps=gaps, hyps=hyps, clos=clos[iid])
                new[p] = {"verdict": g["verdict"], "class": new_class(g["verdict"]), "code": g["code"],
                          "step": g["first_error_step"], "detail": g["detail"], "value_cat": g["value_cat"],
                          "value_ok": g["value_ok"], "status_counts": g["status_counts"]}
                if p == "strict":
                    row["steps"] = g["steps"]
                    row["reference"] = g["reference"]
            row["new"] = new
            rows.append(row)
    priv = HERE / "private"
    priv.mkdir(exist_ok=True)
    with open(priv / "regrade.jsonl", "w") as fh:
        for r in rows:
            fh.write(json.dumps(r) + "\n")
    report(rows)
    tolerance_sensitivity(rows)


def tolerance_sensitivity(rows):
    """Strict policy with the flat 1e-3 relative tolerance instead of the precision-aware one."""
    G.PRECISION_AWARE = False
    changed = []
    try:
        for split in ("main", "dev"):
            insts = {i["id"]: i for i in json.loads((HERE / "instances" / f"{split}.json").read_text())}
            clos = {}
            for r in rows:
                if r["split"] != split or r["type"] != "derive":
                    continue
                iid = r["item"]
                clos.setdefault(iid, G.closure(G.Net(insts[iid])))
                f = PROTO / "runs" / split / r["model"] / r["cond"] / r["sample"] / f"{iid}.json"
                g = G.grade(insts[iid], json.loads(f.read_text())["answer"], clos=clos[iid])
                if g["verdict"] != r["new"]["strict"]["verdict"]:
                    changed.append((split, r["model"], r["cond"], r["sample"], iid, r["new"]["strict"]["verdict"],
                                    r["new"]["strict"]["code"], g["verdict"], g["code"]))
    finally:
        G.PRECISION_AWARE = True
    print(f"\nflat 1e-3 tolerance instead of precision-aware [strict]: {len(changed)} verdicts change")
    for c in changed:
        print("   ", *c)


def pct(a, b):
    return f"{a}/{b}" + (f" ({100 * a / b:.0f}%)" if b else "")


def report(rows):
    der = [r for r in rows if r["type"] == "derive"]
    print(f"answers: {len(rows)} (derive {len(der)}, false-claim/find-the-error {len(rows) - len(der)} graded by key)")
    vc = sum(r["old_value_ok"] == r["new"]["strict"]["value_ok"] for r in der)
    print(f"value (L1) agreement old vs new on derive answers: {vc}/{len(der)}")
    for r in der:
        if r["old_value_ok"] != r["new"]["strict"]["value_ok"]:
            print("   L1 differs:", r["split"], r["model"], r["cond"], r["sample"], r["item"], r["old_value_cat"], "->",
                  r["new"]["strict"]["value_cat"])
    print()
    stale = [r for r in der if r["old_status"] != r["old_rerun_status"]]
    print(f"stored old results that the old checker no longer reproduces: {len(stale)}")
    for r in stale:
        print("   ", r["split"], r["model"], r["cond"], r["sample"], r["item"], r["old_status"], "->", r["old_rerun_status"])
    for p in POLICIES:
        agree = sum(r["old_rerun_status"] == r["new"][p]["class"] for r in der)
        print(f"proof status agreement old (re-run) vs new [{p}]: {pct(agree, len(der))}")
    for p in POLICIES:
        agree = sum(r["old_status"] == r["new"][p]["class"] for r in der)
        print(f"proof status agreement old vs new [{p}]: {pct(agree, len(der))}")
        cm = Counter((r["old_status"], r["new"][p]["class"]) for r in der)
        print("   old -> new:", dict(sorted(cm.items())))
    print()
    print("new verdicts [strict]:", dict(Counter(r["new"]["strict"]["verdict"] for r in der)))
    print("first-error codes [strict]:", dict(Counter(r["new"]["strict"]["code"] for r in der
                                                     if r["new"]["strict"]["verdict"] == "INVALID")))
    print()
    # headline: names condition, T1-T4, per model (the prototype report's table)
    print("names condition, T1-T4 (20 items x 3 samples): value | proof valid old | new strict | new gaps_ok | new lenient | right-value-invalid old -> new strict/gaps_ok/lenient")
    for model in sorted({r["model"] for r in der if r["split"] == "main"}):
        rs = [r for r in der if r["split"] == "main" and r["model"] == model and r["cond"] == "names"
              and r["tier"] in ("T1", "T2", "T3a", "T3b", "T4")]
        if not rs:
            continue
        n = len(rs)
        val = sum(r["old_value_ok"] for r in rs)
        old_ok = sum(r["old_status"] == "valid" for r in rs)
        new_ok = {p: sum(r["new"][p]["class"] == "valid" for r in rs) for p in POLICIES}
        rvi_old = sum(r["old_value_ok"] and r["old_status"] != "valid" for r in rs)
        rvi = {p: sum(r["old_value_ok"] and r["new"][p]["class"] != "valid" for r in rs) for p in POLICIES}
        und = {p: sum(r["new"][p]["class"] == "undecided" for r in rs) for p in POLICIES}
        print(f"  {model:<12} value {val}/{n} | old {old_ok}/{n} | strict {new_ok['strict']}/{n} | gaps_ok "
              f"{new_ok['gaps_ok']}/{n} | lenient {new_ok['lenient']}/{n} | RVI old {rvi_old}/{val} -> "
              f"{rvi['strict']}/{val}, {rvi['gaps_ok']}/{val}, {rvi['lenient']}/{val} (undecided strict {und['strict']})")
        per_item = defaultdict(list)
        for r in rs:
            per_item[r["item"]].append(r)
        for p in ("strict", "lenient"):
            k = [sum(x["new"][p]["class"] == "valid" for x in v) for v in per_item.values()]
            print(f"      [{p}] proof valid in >=1 of 3: {sum(c > 0 for c in k)}/20, in all 3: {k.count(3)}/20")
    print()
    # disagreements
    dis = [r for r in der if r["old_status"] != r["new"]["strict"]["class"]]
    cls = Counter((r["old_status"], r["new"]["strict"]["verdict"], r["new"]["strict"]["code"]) for r in dis)
    print(f"disagreements [strict]: {len(dis)}")
    for k, v in cls.most_common():
        print(f"   {v:>3}  old {k[0]:<9} -> {k[1]} {k[2]}")
    write_disagreements(der)


def write_disagreements(der):
    out = ["# Old L2 vs grader v2: every disagreement on derive answers (strict policy)", "",
           "Generated by regrade.py. Private: quotes reference values.", ""]
    dis = [r for r in der if r["old_status"] != r["new"]["strict"]["class"]]
    for r in sorted(dis, key=lambda r: (r["old_status"], r["new"]["strict"]["verdict"], str(r["new"]["strict"]["code"]),
                                        r["model"], r["item"])):
        n = r["new"]["strict"]
        out.append(f"## {r['split']}/{r['model']}/{r['cond']}/{r['sample']}/{r['item']} ({r['tier']})")
        out.append(f"- old: {r['old_status']} (value {r['old_value_cat']}; errors {r['old_errors']}; off-list {r['old_off_list']})")
        out.append(f"- new: {n['verdict']} {n['code'] or ''} at step {n['step']} (value {n['value_cat']}): {n['detail']}")
        out.append(f"- other policies: " + ", ".join(f"{p} {r['new'][p]['verdict']}" for p in POLICIES if p != "strict"))
        for s in r.get("steps", []):
            out.append(f"  - step {s['id']}: {s['status']} {s['detail'][:200]}")
        out.append("")
    (HERE / "private" / "disagreements.md").write_text("\n".join(out))


if __name__ == "__main__":
    main()
