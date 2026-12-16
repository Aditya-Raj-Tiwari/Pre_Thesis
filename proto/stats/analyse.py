"""Statistics for the prototype (descriptive, item-clustered).

usage: python3 stats/analyse.py results/main/l1l2.jsonl > results/main/stats.md
"""
from __future__ import annotations

import collections
import json
import math
import random
import sys

rows = [json.loads(l) for l in open(sys.argv[1])]
import os as _os
_ov = _os.path.join(_os.path.dirname(sys.argv[1]), "overrides.json")
N_OVERRIDE = 0
if _os.path.exists(_ov):
    _keys = {tuple(k) for k in json.load(open(_ov))["reason_correct"]}
    for r in rows:
        if (r["model"], r["cond"], r["sample"], r["item"]) in _keys and [e[0] for e in r["errors"]] == ["REASON"]:
            r["proof_ok"], r["errors"], r["proof_status"] = True, [], "valid"
            N_OVERRIDE += 1
B = 4000
rng = random.Random(1)


def per_item(rs, field):
    """Average `field` over samples within each item -> {item: (mean, family)}."""
    acc = collections.defaultdict(list)
    fam = {}
    for r in rs:
        acc[r["item"]].append(float(bool(r[field])))
        fam[r["item"]] = r["family"]
    return {i: (sum(v) / len(v), fam[i]) for i, v in acc.items()}


def boot_ci(item_means):
    """Family-clustered bootstrap of the mean over items. NOTE: on T1–T4 every family has one item,
    so this is an ordinary item-level bootstrap."""
    fams = collections.defaultdict(list)
    for i, (m, f) in item_means.items():
        fams[f].append(m)
    keys = list(fams)
    if not keys:
        return float("nan"), float("nan"), float("nan")
    est = sum(m for m, _ in item_means.values()) / len(item_means)
    vals = []
    for _ in range(B):
        sample = [rng.choice(keys) for _ in keys]
        xs = [m for k in sample for m in fams[k]]
        vals.append(sum(xs) / len(xs))
    vals.sort()
    return est, vals[int(0.025 * B)], vals[int(0.975 * B) - 1]


def fmt(est, lo, hi):
    return f"{100*est:.0f}% [{100*lo:.0f}, {100*hi:.0f}]"


def mcnemar_exact(b, c):
    """Two-sided exact McNemar p-value for discordant counts b, c."""
    n = b + c
    if n == 0:
        return 1.0
    k = min(b, c)
    p = sum(math.comb(n, i) for i in range(0, k + 1)) / 2 ** n
    return min(1.0, 2 * p)


def section(title):
    print(f"\n## {title}\n")


models = sorted({r["model"] for r in rows})
main = [r for r in rows if r["cond"] == "names"]

section("Derive items with a numeric reference (T1–T4) — prototype, not powered: descriptive only")
print("| Model | n items × samples | Value correct | Proof correct (L2) | Right value, invalid proof | Right value, L2 undecided (off-list step / below method ref) |")
print("|---|---|---|---|---|---|")
for m in models:
    rs = [r for r in main if r["model"] == m and r["type"] == "derive" and r["tier"] in ("T1", "T2", "T3a", "T3b", "T4")]
    if not rs:
        continue
    v = boot_ci(per_item(rs, "value_ok"))
    p = boot_ci(per_item(rs, "proof_ok"))
    vw = sum(1 for r in rs if r["value_ok"] and r.get("proof_status", "invalid") == "invalid")
    vu = sum(1 for r in rs if r["value_ok"] and r.get("proof_status") == "undecided")
    vc = sum(1 for r in rs if r["value_ok"])
    wv = sum(1 for r in rs if not r["value_ok"] and r["proof_ok"])
    n_items = len({r["item"] for r in rs})
    n_s = len({r["sample"] for r in rs})
    print(f"| {m} | {n_items} × {n_s} | {fmt(*v)} | {fmt(*p)} | {vw}/{vc} | {vu}/{vc} |")

section("By tier (value / proof, responses pooled over samples)")
tiers = ["T1", "T2", "T3a", "T3b", "T4"]
print("| Model | " + " | ".join(tiers) + " |")
print("|---|" + "---|" * len(tiers))
for m in models:
    cells = []
    for t in tiers:
        rs = [r for r in main if r["model"] == m and r["tier"] == t]
        cells.append(f"{sum(r['value_ok'] for r in rs)}/{sum(r['proof_ok'] for r in rs)} of {len(rs)}" if rs else "–")
    print(f"| {m} | " + " | ".join(cells) + " |")

section("Theorem-switching siblings and false claims (refusal behaviour)")
print("| Model | Siblings: correct refusal | Siblings: + correct reason | False claims: rejected | False claims: + correct reason |")
print("|---|---|---|---|---|")
for m in models:
    sib = [r for r in main if r["model"] == m and r["tier"].endswith("sibling")]
    fc = [r for r in main if r["model"] == m and r["type"] == "false-claim"]
    print(f"| {m} | {sum(r['value_ok'] for r in sib)}/{len(sib)} | {sum(r['proof_ok'] for r in sib)}/{len(sib)} | "
          f"{sum(r['value_ok'] for r in fc)}/{len(fc)} | {sum(r['proof_ok'] for r in fc)}/{len(fc)} |")

section("Find-the-error items")
print("| Model | First wrong step located | Step and error code both correct |")
print("|---|---|---|")
for m in models:
    fe = [r for r in main if r["model"] == m and r["type"] == "find-the-error"]
    print(f"| {m} | {sum(r['value_ok'] for r in fe)}/{len(fe)} | {sum(r['proof_ok'] for r in fe)}/{len(fe)} |")

section("Error codes found by L2 (numeric derive items T1–T4, main condition)")
NUM = ("T1", "T2", "T3a", "T3b", "T4")
main_num = [r for r in main if r["tier"] in NUM]
codes = sorted({e[0] for r in main_num for e in r["errors"]})
print("| Model | " + " | ".join(codes) + " | undocumented hypotheses |")
print("|---|" + "---|" * (len(codes) + 1))
for m in models:
    c = collections.Counter(e[0] for r in main_num if r["model"] == m for e in r["errors"])
    u = sum(len(r["undocumented_hyps"]) for r in main_num if r["model"] == m)
    print(f"| {m} | " + " | ".join(str(c.get(k, 0)) for k in codes) + f" | {u} |")

section("Value categories (numeric derive items T1–T4)")
cats = sorted({r["value_cat"] for r in main if r["tier"] in NUM})
print("| Model | " + " | ".join(cats) + " |")
print("|---|" + "---|" * len(cats))
for m in models:
    c = collections.Counter(r["value_cat"] for r in main if r["model"] == m and r["tier"] in NUM)
    print(f"| {m} | " + " | ".join(str(c.get(k, 0)) for k in cats) + " |")

abl = [r for r in rows if r["cond"] != "names"]
if abl:
    section("Context ablation (RQ3): same 22 items, 1 sample per condition")
    print("| Model | Condition | Derive value correct | Derive proof correct | Unjustified bound on non-strict / non-FIFO / unstable items | False claims rejected with reason | E2 count |")
    print("|---|---|---|---|---|---|---|")
    ids = {r["item"] for r in abl}
    for m in sorted({r["model"] for r in abl}):
        for cond in ["names", "correct_cards", "wrong_cards"]:
            rs = [r for r in rows if r["model"] == m and r["cond"] == cond and r["item"] in ids and (cond != "names" or r["sample"] == "s1")]
            if not rs:
                continue
            der = [r for r in rs if r["type"] == "derive" and not r["tier"].endswith("sibling")]
            sib = [r for r in rs if r["tier"].endswith("sibling")]
            fc = [r for r in rs if r["type"] == "false-claim"]
            e2 = sum(1 for r in rs for e in r["errors"] if e[0] == "E2")
            print(f"| {m} | {cond} | {sum(r['value_ok'] for r in der)}/{len(der)} | {sum(r['proof_ok'] for r in der)}/{len(der)} | "
                  f"{sum(1 for r in sib if r['value_cat'] == 'unjustified_bound')}/{len(sib)} | {sum(r['proof_ok'] for r in fc)}/{len(fc)} | {e2} |")

print(f"\nAdjudicated overrides applied (correct refusal reasons missed by the keyword check): {N_OVERRIDE}.")
print(f"\nParse failures: {sum(1 for r in rows if not r['parse_ok'])} of {len(rows)} responses. "
      f"Values below a non-tight (SFA) method reference sent to review: {sum(1 for r in rows if r['needs_review'])}.")
