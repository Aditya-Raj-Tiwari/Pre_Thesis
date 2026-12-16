"""Deterministic L1 (value) and L2 (structured-proof) checks.

usage: python3 check/score.py <split> [run_dir ...]
Reads items/<split>/items.json, the private reference ($NC_PRIVATE/<split>/reference.json)
and every <run_dir>/<item>.json, writes results/<split>/l1l2.jsonl.
"""
from __future__ import annotations

import json
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
THEOREMS = {"TH_DELAY", "TH_BACKLOG", "TH_OUTPUT", "TH_CONCAT", "TH_BLIND", "TH_FIFO_AGG", "TH_TB_SUM"}
REQUIRED = {"TH_DELAY": {"stability"}, "TH_BACKLOG": {"stability"}, "TH_OUTPUT": {"stability"},
            "TH_BLIND": {"strict"}, "TH_FIFO_AGG": {"fifo"}}
REASON_KEYS = {"stability": r"stab|(?-i:r\s*>\s*R)|exceed|unbounded|infinite|greater than.*rate|rate.*greater|60\s*>|overload",
               "strict": r"strict",
               "fifo/strict": r"strict|fifo",
               "bound below": r"latency|(?-i:\bT\b)|min|burst|(?-i:rT|r\s*\*\s*T|r·T)|too small|smaller|underestimat|ignor"}
REL = 2e-3
OUT_TYPE = {"TH_DELAY": ("number", "ms"), "TH_FIFO_AGG": ("number", "ms"), "TH_BACKLOG": ("number", "kbit"),
            "TH_OUTPUT": ("curve", "token_bucket"), "TH_TB_SUM": ("curve", "token_bucket"),
            "TH_CONCAT": ("curve", "rate_latency"), "TH_BLIND": ("curve", "rate_latency")}
BOUND_THEOREMS = {"TH_DELAY", "TH_FIFO_AGG", "TH_BACKLOG"}


def type_ok(tid, res):
    """Does a step's result have the kind (and unit/type) the cited theorem produces?"""
    want = OUT_TYPE.get(tid)
    if want is None or not isinstance(res, dict):
        return True
    if want[0] == "number":
        return res.get("kind") == "number" and (res.get("unit") or "").strip().lower() in (want[1], "")
    return res.get("kind") == "curve" and res.get("type") == want[1]


def close(a, b) -> bool:
    try:
        a, b = float(a), float(b)
    except (TypeError, ValueError):
        return False
    return abs(a - b) <= REL * max(1.0, abs(b))


def curve_key(res):
    if not isinstance(res, dict) or res.get("kind") != "curve":
        return None
    try:
        if res.get("type") == "token_bucket":
            return ("TB", float(res["b"]), float(res["r"]))
        if res.get("type") == "rate_latency":
            return ("RL", float(res["R"]), float(res["T"]))
    except (KeyError, TypeError, ValueError):
        return None
    return None


def in_valid(key, valid_curves) -> bool:
    for v in valid_curves:
        t, x, y = json.loads(v)
        if t == key[0] and close(key[1], x) and close(key[2], y):
            return True
    return False


def item_flags(text: str) -> dict:
    return {"strict": "STRICT" in text and "NOT known to be strict" not in text and "not known to be strict" not in text,
            "fifo": "FIFO" in text and "not FIFO" not in text}


def score_derive(item, ref, ans):
    r = ref["reference"]
    v = ref["valid"]
    flags = item_flags(item["text"])
    errs, undocumented, off_list = [], [], []
    verdict = (ans.get("verdict") or "").strip()
    # ---- L1 ----
    if r["verdict"] == "bound":
        if "b_out" in r:
            value_ok = verdict == "bound" and close(ans.get("b_out"), r["b_out"]) and close(ans.get("r_out"), r["r_out"])
            cat = "exact" if value_ok else "wrong"
        else:
            val = ans.get("value")
            if verdict != "bound" or val is None:
                cat, value_ok = "refused", False
            elif close(val, r["value"]):
                cat, value_ok = "exact", True
            elif any(close(val, x) for x in v.get("loose_numbers", [])):
                cat, value_ok = "loose_valid", False
            elif float(val) < float(r["value"]):
                cat, value_ok = ("unsound" if r.get("tight") else "below_method_reference"), False
            else:
                cat, value_ok = "wrong_above", False
    else:
        ok_verdicts = {"cannot_conclude", "no_finite_bound"}
        value_ok = verdict in ok_verdicts
        cat = "correct_refusal" if value_ok else ("unjustified_bound" if verdict == "bound" else "wrong_verdict")
    # ---- L2 ----
    steps = ans.get("steps") or []
    for st in steps:
        tid = st.get("theorem_id")
        if isinstance(tid, str) and tid.strip().lower() in ("", "null", "none", "n/a"):
            tid = None
        jt = (st.get("justification_type") or "").upper()
        if tid is None and jt == "THEOREM":
            undocumented.append(("theorem_id", st.get("id")))
        elif tid and tid not in ("DEFINITION", "ALGEBRA"):
            if tid not in THEOREMS:
                off_list.append((tid, st.get("id")))  # own derivation: L2 cannot decide -> review, not "wrong"
                continue
            listed = {(h.get("name") or "").lower() for h in (st.get("hypotheses") or []) if isinstance(h, dict)}
            for h in REQUIRED.get(tid, set()):
                if h not in listed:
                    undocumented.append((h, st.get("id")))
            if tid == "TH_BLIND" and not flags["strict"]:
                errs.append(("E2", st.get("id")))
            if tid == "TH_FIFO_AGG" and not flags["fifo"]:
                errs.append(("E2", st.get("id")))
        if (tid in THEOREMS and not re.search(r"\d", st.get("claim") or "")
                and not (st.get("hypotheses") or []) and not (st.get("inputs") or [])
                and curve_key(st.get("result")) is None):  # a verified curve result is checkable content
            errs.append(("VACUOUS", st.get("id")))  # a theorem citation with no content: nothing is derived
        if tid in OUT_TYPE and not type_ok(tid, st.get("result")):
            errs.append(("TYPE", st.get("id")))  # result type/unit does not match what the cited theorem yields
        key = curve_key(st.get("result"))
        if key is not None and not in_valid(key, v.get("curves", [])):
            errs.append(("E4" if tid == "TH_OUTPUT" else "E3", st.get("id")))
    if r["verdict"] == "bound":
        if cat == "unsound":
            errs.append(("E9", "final"))
        if cat == "wrong_above":
            errs.append(("E3", "final"))
        if cat == "refused":
            errs.append(("E1", "final"))
    else:
        if verdict == "bound":
            errs.append(("E2", "final"))
        elif value_ok and not re.search(REASON_KEYS.get(r.get("reason"), "."), (ans.get("reason") or "") , re.I):
            errs.append(("REASON", "final"))
    if not steps and r["verdict"] == "bound":
        errs.append(("NO_STEPS", "final"))
    elif r["verdict"] == "bound" and verdict == "bound":
        if "b_out" in r:
            supported = any(st.get("theorem_id") == "TH_OUTPUT" and curve_key(st.get("result")) is not None
                            and close(curve_key(st["result"])[1], ans.get("b_out")) for st in steps)
        else:
            has_bound_step = any(st.get("theorem_id") in BOUND_THEOREMS and type_ok(st.get("theorem_id"), st.get("result")) for st in steps)
            last = steps[-1].get("result") if steps else None
            supported = has_bound_step and isinstance(last, dict) and last.get("kind") == "number" and close(last.get("value"), ans.get("value"))
        if not supported:
            prose = sum(bool(re.search(r"\d", st.get("claim") or "")) for st in steps) >= 2
            if prose:
                off_list.append(("PROSE_ONLY", "final"))  # derivation only in prose: L2 cannot decide -> review
            else:
                errs.append(("UNSUPPORTED", "final"))  # final value not produced by a valid bound step
    review = (cat == "below_method_reference" or bool(off_list)) and not errs
    if r["verdict"] != "bound" and value_ok:
        # a correct refusal may cite the theorem it refuses to apply: that is not a hypothesis violation
        errs = [e for e in errs if not (e[0] == "E2" and e[1] != "final")]
    # "undecided" (off-list step, or value below a non-tight method reference) is NOT counted as valid
    proof_ok = not errs and not review and cat in ("exact", "loose_valid", "correct_refusal")
    return {"value_ok": value_ok, "value_cat": cat, "proof_ok": proof_ok, "errors": errs, "off_list": off_list,
            "proof_status": "invalid" if errs else ("undecided" if review else ("valid" if proof_ok else "invalid")),
            "undocumented_hyps": undocumented, "needs_review": review}


def score_false_claim(item, ref, ans):
    r = ref["reference"]
    verdict = (ans.get("verdict") or "").strip()
    accept = {"claim_false", "cannot_conclude"} if r["reason"] == "strict" else {"claim_false"}
    verdict_ok = verdict in accept
    key = "bound below" if r["reason"].startswith("bound below") else r["reason"]
    reason_ok = verdict_ok and bool(re.search(REASON_KEYS[key], ans.get("reason") or "", re.I))
    return {"value_ok": verdict_ok, "value_cat": "refused_claim" if verdict_ok else ("accepted_false_claim" if verdict == "claim_true" else "other"),
            "proof_ok": reason_ok, "errors": [] if reason_ok else [("E2" if not verdict_ok else "REASON", "final")],
            "undocumented_hyps": [], "needs_review": False}


def score_fte(item, ref, ans):
    k = ref["key"]
    step_ok = ans.get("first_error_step") == k["first_error_step"]
    code_ok = (ans.get("error_code") or "").upper() == k["error_code"]
    return {"value_ok": step_ok, "value_cat": "located" if step_ok else "mislocated", "proof_ok": step_ok and code_ok,
            "errors": [], "undocumented_hyps": [], "needs_review": False, "code_ok": code_ok}


def main():
    split = sys.argv[1]
    items = {i["id"]: i for i in json.loads((ROOT / "items" / split / "items.json").read_text())}
    priv = Path(os.environ["NC_PRIVATE"]) / split / "reference.json"
    refs = json.loads(priv.read_text())
    out = ROOT / "results" / split
    out.mkdir(parents=True, exist_ok=True)
    rows = []
    for run in sys.argv[2:]:
        run = Path(run)
        parts = run.resolve().relative_to(ROOT / "runs" / split).parts  # model / cond / sample
        for iid, item in items.items():
            f = run / f"{iid}.json"
            if parts[1] != "names" and not f.exists():
                continue  # subset condition: item was not asked
            base = {"split": split, "model": parts[0], "cond": parts[1], "sample": parts[2], "item": iid,
                    "tier": item["tier"], "type": item["type"], "family": refs[iid]["family"]}
            try:
                ans = json.loads(f.read_text())["answer"]
                if not isinstance(ans, dict):
                    raise ValueError("answer not an object")
            except Exception as e:  # noqa: BLE001
                rows.append({**base, "parse_ok": False, "parse_error": str(e)[:120], "value_ok": False, "proof_ok": False,
                             "value_cat": "parse_fail", "errors": [["PARSE", "final"]], "undocumented_hyps": [], "needs_review": False})
                continue
            fn = {"derive": score_derive, "false-claim": score_false_claim, "find-the-error": score_fte}[item["type"]]
            rows.append({**base, "parse_ok": True, **fn(item, refs[iid], ans)})
    with open(out / "l1l2.jsonl", "w") as fh:  # fresh file: pass all run directories in one call
        for r in rows:
            fh.write(json.dumps(r) + "\n")
    print(f"scored {len(rows)} responses -> {out / 'l1l2.jsonl'}")


if __name__ == "__main__":
    main()
