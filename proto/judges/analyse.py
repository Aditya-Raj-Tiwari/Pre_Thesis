"""L4 analysis: judges and L2 against known truth (gold) and against each other (natural).

usage: python3 judges/analyse.py   (needs $NC_PRIVATE)
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "check"))
import score  # noqa: E402

P = Path(os.environ["NC_PRIVATE"]) / "main"
key = json.loads((P / "judge_key.json").read_text())
gold = {g["gid"]: g for g in json.loads((P / "gold.json").read_text())}
refs = json.loads((P / "reference.json").read_text())
items = {i["id"]: i for i in json.loads((ROOT / "items/main/items.json").read_text())}
CURRENT = {(r["model"], r["sample"], r["item"]): r["proof_status"]
           for r in map(json.loads, open(ROOT / "results/main/l1l2.jsonl")) if r["cond"] == "names" and "proof_status" in r}
judges = {}
for name in ("codex", "neon"):
    f = ROOT / "judges/out" / f"{name}.json"
    if f.exists():
        judges[name] = json.loads(f.read_text())


def l2_verdict(jid):
    k = key[jid]
    if k["src"] == "gold":
        res = score.score_derive(items[k["item"]], refs[k["item"]], gold[k["gid"]]["answer"])
        return "valid" if res["proof_status"] == "valid" else ("undecided" if res["proof_status"] == "undecided" else "flawed")
    import re as _re
    model, sample, item = _re.fullmatch(r"N-(.+)-(s\d+)-(.+)", k["gid"]).groups()
    cur = CURRENT[(model, sample, item)]  # L2 verdict from the current checker, not the one frozen at build time
    return {"valid": "valid", "invalid": "flawed", "undecided": "undecided"}[cur]


def kappa_ac1_pabak(a, b):
    """Binary agreement statistics for two label lists (valid/flawed)."""
    n = len(a)
    if n == 0:
        return float("nan"), float("nan"), float("nan"), float("nan")
    po = sum(x == y for x, y in zip(a, b)) / n
    pa, pb = sum(x == "flawed" for x in a) / n, sum(x == "flawed" for x in b) / n
    pe = pa * pb + (1 - pa) * (1 - pb)
    kappa = (po - pe) / (1 - pe) if pe < 1 else float("nan")
    pi = (pa + pb) / 2
    pe_ac1 = 2 * pi * (1 - pi)
    ac1 = (po - pe_ac1) / (1 - pe_ac1) if pe_ac1 < 1 else float("nan")
    return po, kappa, ac1, 2 * po - 1


def prf(pred, truth):
    tp = sum(p == "flawed" and t == "flawed" for p, t in zip(pred, truth))
    fp = sum(p == "flawed" and t == "valid" for p, t in zip(pred, truth))
    fn = sum(p != "flawed" and t == "flawed" for p, t in zip(pred, truth))
    tn = sum(p != "flawed" and t == "valid" for p, t in zip(pred, truth))
    prec = tp / (tp + fp) if tp + fp else float("nan")
    rec = tp / (tp + fn) if tp + fn else float("nan")
    return tp, fp, fn, tn, prec, rec


gids = sorted(j for j in key if key[j]["src"] == "gold")
nids = sorted(j for j in key if key[j]["src"] == "natural")
print("## L4: checkers against known truth (40 gold derivations: 20 valid, 20 seeded faults)\n")
print("| Checker | Accuracy | Faults caught (recall) | False alarms on valid | Precision | First wrong step correct | Error code correct |")
print("|---|---|---|---|---|---|---|")
truth = [key[j]["truth"] for j in gids]
checkers = {"L2 (deterministic)": {j: l2_verdict(j) for j in gids}}
for name, out in judges.items():
    checkers[f"{name} judge"] = {j: (out.get(j) or {}).get("verdict", "missing") for j in gids}
for name, pred in checkers.items():
    p = [pred[j] for j in gids]
    tp, fp, fn, tn, prec, rec = prf(p, truth)
    acc = (tp + tn) / len(gids)
    step = code = "–"
    if name.endswith("judge"):
        out = judges[name.split()[0]]
        flawed = [j for j in gids if key[j]["truth"] == "flawed"]
        step = f"{sum((out.get(j) or {}).get('first_wrong_step') == key[j]['error_step'] for j in flawed)}/{len(flawed)}"
        code = f"{sum(((out.get(j) or {}).get('error_code') or '').upper() == key[j]['error_code'] for j in flawed)}/{len(flawed)}"
    print(f"| {name} | {acc:.0%} | {tp}/{tp+fn} | {fp}/{fp+tn} | {prec:.2f} | {step} | {code} |")

print("\nPer seeded error code (faults caught):\n")
codes = sorted({key[j]["error_code"] for j in gids if key[j]["truth"] == "flawed"})
print("| Code | n | " + " | ".join(checkers) + " |")
print("|---|---|" + "---|" * len(checkers))
for c in codes:
    js = [j for j in gids if key[j]["error_code"] == c]
    print(f"| {c} | {len(js)} | " + " | ".join(f"{sum(checkers[n][j] == 'flawed' for j in js)}/{len(js)}" for n in checkers) + " |")

print("\n## L4: agreement on natural model answers (no ground truth)\n")
nat = {"L2": {j: l2_verdict(j) for j in nids}}
for name, out in judges.items():
    nat[name] = {j: (out.get(j) or {}).get("verdict", "missing") for j in nids}
print(f"{len(nids)} natural answers: 15 drawn from the 27 answers the build-time L2 flagged, plus 15 drawn from the 153 it passed (flaws over-represented; not a random sample).\n")
print("| Pair | n (both decided) | Raw agreement | Cohen's κ | Gwet's AC1 | PABAK |")
print("|---|---|---|---|---|---|")
names = list(nat)
for i in range(len(names)):
    for k in range(i + 1, len(names)):
        a, b = nat[names[i]], nat[names[k]]
        js = [j for j in nids if a[j] in ("valid", "flawed") and b[j] in ("valid", "flawed")]
        po, kap, ac1, pabak = kappa_ac1_pabak([a[j] for j in js], [b[j] for j in js])
        print(f"| {names[i]} vs {names[k]} | {len(js)} | {po:.0%} | {kap:.2f} | {ac1:.2f} | {pabak:.2f} |")
print("\nGold-set agreement statistics (vs truth):\n")
print("| Checker | Cohen's κ | Gwet's AC1 | PABAK |")
print("|---|---|---|---|")
for name, pred in checkers.items():
    js = [j for j in gids if pred[j] in ("valid", "flawed")]
    po, kap, ac1, pabak = kappa_ac1_pabak([pred[j] for j in js], [key[j]["truth"] for j in js])
    print(f"| {name} | {kap:.2f} | {ac1:.2f} | {pabak:.2f} |")

dis = [j for j in nids if len({nat[n][j] for n in nat}) > 1]
print(f"\nNatural answers where the three checkers disagree: {len(dis)} → listed for adjudication in judges/disagreements.md")
lines = ["# Disagreements on natural answers (for adjudication)\n"]
for j in dis:
    lines.append(f"## {j} ({key[j]['gid']})\n- L2: {nat['L2'][j]} {key[j].get('l2_errors')}\n"
                 + "".join(f"- {n}: {nat[n][j]} — {(judges[n].get(j) or {}).get('error_code')} step {(judges[n].get(j) or {}).get('first_wrong_step')}: {(judges[n].get(j) or {}).get('reason')}\n" for n in judges))
(ROOT / "judges/disagreements.md").write_text("\n".join(lines))
