"""Unit tests for grader v2.  Run: python3 -m unittest discover -s study/grader/tests -v"""
from __future__ import annotations

import copy
import json
import sys
import unittest
from fractions import Fraction as Q
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "proto"))
import grade as G  # noqa: E402

MAIN = {i["id"]: i for i in json.loads((HERE / "instances" / "main.json").read_text())}
PROBE_FILE = ROOT / "study" / "tasks" / "probe" / "instances.json"
PROBE = {i["id"]: i for i in json.loads(PROBE_FILE.read_text())} if PROBE_FILE.exists() else {}


def tb(b, r):
    return {"kind": "curve", "type": "token_bucket", "b": float(b), "r": float(r)}


def rl(R, T):
    return {"kind": "curve", "type": "rate_latency", "R": float(R), "T": float(T)}


def num(x, unit="ms"):
    return {"kind": "number", "value": float(x), "unit": unit}


def step(i, tid, result, hyps=(), claim="", jt=None):
    return {"id": i, "claim": claim, "justification_type": jt or ("THEOREM" if tid else "DEFINITION"),
            "theorem_id": tid, "hypotheses": [{"name": h, "satisfied_by": "given"} for h in hyps],
            "inputs": [], "result": result}


def blind(R, T, bc, rc):
    return Q(R) - Q(rc), (Q(R) * Q(T) + Q(bc)) / (Q(R) - Q(rc))


def ref_answer(iid):
    from gen.generate import build
    r = build(2026).private[iid]
    fin = r["reference"]
    extra = {"b_out": float(fin["b_out"]), "r_out": float(fin["r_out"])} if "b_out" in fin else {"value": float(fin["value"])}
    return {"verdict": "bound", **extra, "steps": copy.deepcopy(r["ref_steps"])}


class References(unittest.TestCase):
    def test_instances_match_generator_references(self):
        """The grader's own exact reference equals the prototype generator's on all 48 derive items."""
        from gen.generate import build
        for split, seed in (("main", 2026), ("dev", 7)):
            P = build(seed).private
            for inst in json.loads((HERE / "instances" / f"{split}.json").read_text()):
                ref = G.reference(G.Net(inst))
                r = P[inst["id"]]["reference"]
                with self.subTest(split=split, item=inst["id"]):
                    if r["verdict"] != "bound":
                        self.assertEqual(ref["verdict"], "no_bound")
                    elif "b_out" in r:
                        self.assertEqual(f"{float(ref['value'][1]):.6g}", r["b_out"])
                    else:
                        self.assertEqual(f"{float(ref['value'][1]):.6g}", r["value"])

    @unittest.skipUnless(PROBE, "probe instances not present")
    def test_probe_references(self):
        priv = ROOT / "study" / "tasks" / "probe" / "private" / "reference.json"
        if not priv.exists():
            self.skipTest("probe references are private and not present")
        R = json.loads(priv.read_text())
        for iid, inst in PROBE.items():
            ref = G.reference(G.Net(inst))
            r = R[iid]["reference"]
            with self.subTest(item=iid):
                if r["verdict"] != "bound":
                    self.assertEqual(ref["verdict"], "no_bound")
                elif inst["ask"] == "output":
                    self.assertEqual([str(x) for x in ref["value"][1:]], r["exact"])
                else:
                    self.assertEqual(str(ref["value"][1]), r["exact"])


class KnownTruth(unittest.TestCase):
    def test_reference_derivations_valid_and_rounding_unchanged(self):
        import gold
        for c in gold.cases_for("main"):
            if c["set"] in ("ok", "rounded4"):
                with self.subTest(set=c["set"], item=c["item"]):
                    self.assertEqual(G.grade(c["inst"], c["answer"])["verdict"], "VALID")

    def test_mutants_invalid_at_the_right_step(self):
        """The prototype's 20 mutants and the 16 decoys the old checker accepted."""
        import gold
        for c in gold.cases_for("main"):
            if c["set"] in ("proto_mut", "legacy_mut"):
                g = G.grade(c["inst"], c["answer"])
                with self.subTest(set=c["set"], item=c["item"]):
                    self.assertEqual(g["verdict"], "INVALID")
                    self.assertEqual(str(g["first_error_step"]), str(c["step"]))
                    if c["code"]:
                        self.assertEqual(g["code"], c["code"])


class ErrorClasses(unittest.TestCase):
    def test_T3b_entry_curve_trap_is_E4(self):
        inst = MAIN["T3-13"]          # f (4, 8), c1 (2, 6); S1 (80, 0.6), S2 (20, 0.6), both strict
        a = ref_answer("T3-13")
        R, T = blind(20, Q(3, 5), 2, 6)   # cross flow's ENTRY curve reused at server 2
        a["steps"][4]["result"] = rl(R, T)
        g = G.grade(inst, a)
        self.assertEqual((g["verdict"], g["code"], g["first_error_step"]), ("INVALID", "E4", 5))

    def test_blind_on_non_strict_server_is_E2(self):
        inst = MAIN["S3-09"]
        s, f = inst["servers"], inst["flows"]
        R1, T1 = blind(s["S1"]["R"], Q(s["S1"]["T"]), f["c1"]["b"], f["c1"]["r"])
        R2, T2 = blind(s["S2"]["R"], Q(s["S2"]["T"]), f["c2"]["b"], f["c2"]["r"])
        Rc, Tc = min(R1, R2), T1 + T2
        d = Tc + Q(f["f"]["b"]) / Rc
        a = {"verdict": "bound", "value": float(d), "steps": [
            step(1, "TH_BLIND", rl(R1, T1), ["strict", "stability"], "residual at server 1"),
            step(2, "TH_BLIND", rl(R2, T2), ["strict", "stability"], "residual at server 2"),
            step(3, "TH_CONCAT", rl(Rc, Tc)), step(4, "TH_DELAY", num(d), ["stability"])]}
        g = G.grade(inst, a)
        self.assertEqual((g["verdict"], g["code"], g["first_error_step"]), ("INVALID", "E2", 1))

    def test_fifo_agg_on_non_fifo_server_is_E2(self):
        inst = MAIN["S4-21"]
        s = inst["servers"]["S1"]
        fl = inst["flows"]
        B = sum(Q(v["b"]) for v in fl.values())
        Rr = sum(Q(v["r"]) for v in fl.values())
        d = Q(s["T"]) + B / Q(s["R"])
        a = {"verdict": "bound", "value": float(d), "steps": [
            step(1, "TH_TB_SUM", tb(B, Rr)), step(2, "TH_FIFO_AGG", num(d), ["fifo", "stability"])]}
        g = G.grade(inst, a)
        self.assertEqual((g["verdict"], g["code"], g["first_error_step"]), ("INVALID", "E2", 2))

    def test_claim_naming_the_wrong_server(self):
        a = ref_answer("T3-09")
        a["steps"][1]["result"], a["steps"][2]["result"] = a["steps"][2]["result"], a["steps"][1]["result"]
        a["steps"][1]["claim"] = "residual at server 1"
        g = G.grade(MAIN["T3-09"], a)
        self.assertEqual((g["verdict"], g["first_error_step"]), ("INVALID", 2))

    def test_gap_policy(self):
        a = ref_answer("T3-13")
        del a["steps"][3]                  # drop the cross flow's output curve; the next residual needs it
        self.assertEqual(G.grade(MAIN["T3-13"], a)["code"], "GAP")
        self.assertEqual(G.grade(MAIN["T3-13"], a, gaps="allow")["verdict"], "VALID")

    def test_missing_hypothesis_policy_and_extra_names(self):
        a = ref_answer("T2-05")
        a["steps"][-1]["hypotheses"] = [{"name": "positive_rate", "satisfied_by": "x"}]
        self.assertEqual(G.grade(MAIN["T2-05"], a)["code"], "E2_UNLISTED")
        self.assertEqual(G.grade(MAIN["T2-05"], a, hyps="ignore")["verdict"], "VALID")
        b = ref_answer("T2-05")
        b["steps"][-1]["hypotheses"].append({"name": "strict", "satisfied_by": "extra"})
        self.assertEqual(G.grade(MAIN["T2-05"], b)["verdict"], "VALID")

    def test_prose_only_is_undecided_and_empty_is_no_derivation(self):
        inst = MAIN["T3-09"]
        ref = ref_answer("T3-09")
        prose = {"verdict": "bound", "value": ref["value"], "steps": [
            {"id": 1, "claim": "Residual at server 1 is RL(47, 0.638) and so on.", "justification_type": "THEOREM",
             "theorem_id": "TH_BLIND", "hypotheses": [], "inputs": [], "result": None}]}
        self.assertEqual(G.grade(inst, prose)["verdict"], "UNDECIDED")
        self.assertEqual(G.grade(inst, {"verdict": "bound", "value": ref["value"], "steps": []})["verdict"], "NO_DERIVATION")

    def test_type_error(self):
        v = ref_answer("T2-05")["value"]
        a = {"verdict": "bound", "value": v, "steps": [step(1, "TH_CONCAT", num(v))]}
        self.assertEqual(G.grade(MAIN["T2-05"], a)["code"], "TYPE")

    def test_precision_aware_matching(self):
        self.assertTrue(G.close(G.to_q(0.4583), Q(11, 24)))
        self.assertTrue(G.close(G.to_q(float(Q(343, 184))), Q(343, 184)))   # a float of the exact value
        self.assertTrue(G.close(G.to_q(0.33333333404), Q(1, 3)))           # wrong only beyond the 6th digit
        self.assertFalse(G.close(G.to_q(2.123456), Q(21235, 10000)))       # 7 digits written, wrong in the 5th
        self.assertFalse(G.close(G.to_q(0.66), Q(2, 3)))


@unittest.skipUnless(PROBE, "probe instances not present")
class ProbeRules(unittest.TestCase):
    """The coordinator's rules for the probe items."""

    def test_rule1_blind_on_concatenation_is_E2_even_when_tight(self):
        inst = PROBE["P05"]        # f (8,5), c1 (6,3) share S1 (40,0.6) and S2 (25,0.2), both strict
        s, f = inst["servers"], inst["flows"]
        Rc, Tc = min(Q(s["S1"]["R"]), Q(s["S2"]["R"])), Q(s["S1"]["T"]) + Q(s["S2"]["T"])
        Rr, Tr = blind(Rc, Tc, f["c1"]["b"], f["c1"]["r"])     # TH_BLIND applied to the concatenation
        d = Tr + Q(f["f"]["b"]) / Rr
        self.assertLess(d, G.reference(G.Net(inst))["value"][1])   # tighter than anything the list justifies
        a = {"verdict": "bound", "value": float(d), "steps": [
            step(1, "TH_CONCAT", rl(Rc, Tc)), step(2, "TH_BLIND", rl(Rr, Tr), ["strict", "stability"]),
            step(3, "TH_DELAY", num(d), ["stability"])]}
        g = G.grade(inst, a)
        self.assertEqual((g["verdict"], g["code"], g["first_error_step"]), ("INVALID", "E2", 2))

    def test_rule2_fifo_tandem(self):
        inst = PROBE["P07"]        # two FIFO servers, both flows cross both
        s, f = inst["servers"], inst["flows"]
        (R1, T1), (R2, T2) = [(Q(s[k]["R"]), Q(s[k]["T"])) for k in ("S1", "S2")]
        B, Rt = sum(Q(v["b"]) for v in f.values()), sum(Q(v["r"]) for v in f.values())
        d = T1 + T2 + B / min(R1, R2)
        a = {"verdict": "bound", "value": float(d), "steps": [
            step(1, "TH_CONCAT", rl(min(R1, R2), T1 + T2)), step(2, "TH_TB_SUM", tb(B, Rt)),
            step(3, "TH_FIFO_AGG", num(d), ["fifo", "stability"])]}
        self.assertEqual(G.grade(inst, a)["verdict"], "VALID")
        d1, B2 = T1 + B / R1, B + Rt * T1
        d2 = T2 + B2 / R2
        hop = {"verdict": "bound", "value": float(d1 + d2), "steps": [
            step(1, "TH_TB_SUM", tb(B, Rt)), step(2, "TH_FIFO_AGG", num(d1), ["fifo", "stability"]),
            step(3, "TH_OUTPUT", tb(B2, Rt), ["stability"]),
            step(4, "TH_FIFO_AGG", num(d2), ["fifo", "stability"]), step(5, "ALGEBRA", num(d1 + d2), jt="ALGEBRA")]}
        self.assertEqual(G.grade(inst, hop)["verdict"], "VALID_LOOSE")

    def test_rule3_wrong_blind_latency_forms(self):
        inst = PROBE["P01"]        # one cross flow joins at S2
        s, c = inst["servers"]["S2"], inst["flows"]["c1"]
        R, T, bc, rc = Q(s["R"]), Q(s["T"]), Q(c["b"]), Q(c["r"])
        for wrong in (T + bc / R, T + bc / (R - rc)):
            a = {"verdict": "bound", "value": 1.0, "steps": [step(1, "TH_BLIND", rl(R - rc, wrong), ["strict"], "residual at S2")]}
            g = G.grade(inst, a)
            self.assertEqual((g["code"], g["first_error_step"]), ("E3", 1))
            self.assertIn("formula", g["detail"])

    def test_rule4_both_refusals_correct_on_P10(self):
        for v in ("cannot_conclude", "no_finite_bound"):
            a = {"verdict": v, "value": None, "reason": "server 2 is neither strict nor FIFO", "steps": []}
            self.assertEqual(G.grade(PROBE["P10"], a)["verdict"], "VALID")


if __name__ == "__main__":
    unittest.main()
