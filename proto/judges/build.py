"""Build the anonymised L4 judge set and the student's blind labelling sheet.

Judge set = 40 known-truth gold derivations (20 valid, 20 seeded faults)
          + up to 30 natural model answers (all L2-invalid/undecided derive answers
            first, then valid ones), shuffled, ids J01..Jnn.
Human sheet = 25 natural answers (blind), for the student to label.
Keys (hidden): $NC_PRIVATE/main/judge_key.json
"""
from __future__ import annotations

import json
import os
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
P = Path(os.environ["NC_PRIVATE"]) / "main"
rng = random.Random(42)
items = {i["id"]: i for i in json.loads((ROOT / "items/main/items.json").read_text())}
gold = json.loads((P / "gold.json").read_text())
rows = [json.loads(l) for l in open(ROOT / "results/main/l1l2.jsonl")]
NUMERIC = ("T1", "T2", "T3a", "T3b", "T4")


def render_steps(ans):
    out = []
    for s in ans.get("steps") or []:
        hyps = ", ".join(f"{h.get('name')} ({h.get('satisfied_by')})" for h in (s.get("hypotheses") or []) if isinstance(h, dict))
        res = s.get("result")
        res_s = ""
        if isinstance(res, dict):
            if res.get("type") == "token_bucket":
                res_s = f"token bucket (b = {res.get('b')}, r = {res.get('r')})"
            elif res.get("type") == "rate_latency":
                res_s = f"rate-latency (R = {res.get('R')}, T = {res.get('T')})"
            elif res.get("kind") == "number":
                res_s = f"{res.get('value')} {res.get('unit', '')}"
        out.append(f"Step {s.get('id')}: [{s.get('theorem_id') or s.get('justification_type')}] {s.get('claim')}"
                   + (f" | hypotheses: {hyps}" if hyps else "") + (f" | result: {res_s}" if res_s else ""))
    fin = {k: ans.get(k) for k in ("verdict", "value", "b_out", "r_out") if ans.get(k) is not None}
    return "\n".join(out) + f"\nFinal answer: {json.dumps(fin)}"


def card(jid, iid, ans):
    it = items[iid]
    return f"# {jid}\n\n## Problem\n{it['text']}\n\nTask: {it['task']}\n\n## Submitted derivation\n{render_steps(ans)}\n"


if (ROOT / "judges/input").exists() and any((ROOT / "judges/input").iterdir()) and "--force" not in __import__("sys").argv:
    raise SystemExit("judge set already built and judged; rebuilding would re-shuffle J-ids (use --force only for a new study)")
entries = []
for g in gold:
    entries.append({"src": "gold", "gid": g["gid"], "item": g["item"], "truth": g["truth"],
                    "error_code": g["error_code"], "error_step": g["error_step"], "answer": g["answer"]})

nat = [r for r in rows if r["cond"] == "names" and r["tier"] in NUMERIC and r["parse_ok"]]
bad = [r for r in nat if r.get("proof_status") in ("invalid", "undecided")]
good = [r for r in nat if r.get("proof_status") == "valid"]
rng.shuffle(bad); rng.shuffle(good)
chosen = bad[:15] + good[: 30 - min(15, len(bad))]


def load_ans(r):
    f = ROOT / "runs/main" / r["model"] / r["cond"] / r["sample"] / f"{r['item']}.json"
    return json.loads(f.read_text())["answer"]


for r in chosen:
    entries.append({"src": "natural", "gid": f"N-{r['model']}-{r['sample']}-{r['item']}", "item": r["item"],
                    "truth": None, "l2": r.get("proof_status"), "l2_errors": r["errors"], "answer": load_ans(r)})
rng.shuffle(entries)
out = ROOT / "judges/input"
out.mkdir(parents=True, exist_ok=True)
key = {}
for n, e in enumerate(entries, 1):
    jid = f"J{n:02d}"
    (out / f"{jid}.md").write_text(card(jid, e["item"], e["answer"]))
    key[jid] = {k: v for k, v in e.items() if k != "answer"}
(P / "judge_key.json").write_text(json.dumps(key, indent=1))

# human blind sheet: 25 natural answers (all of `chosen` that fit, different shuffle)
human = [e for e in entries if e["src"] == "natural"]
rng.shuffle(human)
human = human[:25]
hdir = ROOT / "human_labels"
hdir.mkdir(exist_ok=True)
sheet = ["# Blind labelling sheet (to be labelled by the student, not by a model)\n",
         "For each answer decide: is every step of the derivation valid for this problem? "
         "Write your labels in labels.csv (columns: hid, verdict valid|flawed, first_wrong_step, error_code, minutes_spent, note). "
         "Do not look at results/ or judges/ before you finish.\n",
         "Error codes: E1 wrong theorem, E2 missing/violated hypothesis, E3 invalid min-plus/calculation step, E4 burst propagation, "
         "E5 residual-service misuse, E7 toy-case generalisation, E9 unsound value, E10 valid but loose, E12 theorem not in list.\n"]
hkey = {}
for n, e in enumerate(human, 1):
    hid = f"H{n:02d}"
    sheet.append(card(hid, e["item"], e["answer"]).replace("# " + hid, "## " + hid, 1))
    hkey[hid] = e["gid"]
(hdir / "sheet.md").write_text("\n".join(sheet))
(hdir / "labels.csv").write_text("hid,verdict,first_wrong_step,error_code,minutes_spent,note\n" + "".join(f"{h},,,,,\n" for h in hkey))
(P / "human_key.json").write_text(json.dumps(hkey, indent=1))
print(f"judge set: {len(entries)} items ({sum(e['src']=='gold' for e in entries)} gold, {len(chosen)} natural; "
      f"{len(bad)} L2-invalid/undecided natural answers available); human sheet: {len(hkey)}")
