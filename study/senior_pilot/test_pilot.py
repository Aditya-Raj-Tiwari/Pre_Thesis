"""Run from this directory with python3 -B -m unittest -v."""
import json
import unittest
from fractions import Fraction as Q
from itertools import product

from check import TASKS, grade, reference
from run import controls, read, run


class PilotTests(unittest.TestCase):
    def test_controls(self):
        results = run()
        self.assertEqual(sum(results["controls_matched"].values()), 48)
        self.assertEqual([x["status"] for x in results["transcriptions"].values()],
                         ["INVALID", "VALID", "UNDECIDED", "INVALID", "NO_DERIVATION"])
        self.assertIsNone(results["transcriptions"]["p3"]["solved"])
        self.assertTrue(all(x["solved"] for x in results["opus55"].values()))

    def test_coincidence(self):
        bad = grade(TASKS["A"], read("coincidence.json"))
        self.assertTrue(bad["value_matches"] and bad["instance"]["ok"])
        self.assertFalse(bad["method"]["ok"])
        self.assertTrue(bad["variants"]["T1+1"]["ok"])
        self.assertFalse(bad["variants"]["T2+1"]["ok"])
        self.assertEqual(reference(dict(TASKS["A"], T2="3")), 8)

    def test_symbolic_check_stronger_than_three_tests(self):
        # A proposed shift weakens the bound on all four displayed points,
        # but fails when T2 gets large. A few tests alone cannot certify it.
        answer = read("reference.json")
        answer.update(value_ms="8")
        answer["steps"][1] = dict(rule="shift", bound="L+b/C+T1+T1+T1-T2")
        row = grade(TASKS["A"], answer)
        self.assertTrue(row["instance"]["ok"])
        self.assertTrue(all(x["ok"] for x in row["variants"].values()))
        self.assertEqual(row["status"], "INVALID")

    def test_first_error_is_independent_of_repair(self):
        ans = read("repair.json")
        self.assertTrue(grade(TASKS["D"], ans)["solved"])
        row = grade(TASKS["D"], dict(ans, first_error_step=1))
        self.assertEqual(row["status"], "VALID")
        self.assertFalse(row["diagnosis_ok"])
        self.assertFalse(row["solved"])

    def test_units_and_provenance(self):
        for formula in ("T1+b", "L+B/C", "L+b/(C-C)", "b+C"):
            ans = read("reference.json")
            ans["steps"][1]["bound"] = formula
            row = grade(TASKS["A"], ans)
            self.assertEqual(row["status"], "INVALID")
            self.assertEqual(row["method"]["step"], 2)

    def test_unrecognized_content_abstains(self):
        for changes in ({"steps": "unknown"}, {"steps": [{}]}, {"prose": "another proof"},
                        {"value_ms": "1/0"}, {"value_ms": None}, {"value_ms": True}):
            self.assertEqual(grade(TASKS["A"], dict(read("reference.json"), **changes))["status"],
                             "UNDECIDED")
        for formula in ("7", "t + b/C", "L**2", "b/R1 +", "min(T1,T2)"):
            ans = read("reference.json")
            ans["steps"][1]["bound"] = formula
            self.assertEqual(grade(TASKS["A"], ans)["status"], "UNDECIDED")

    def test_unsupported_parameters(self):
        for changes in ({"r":"6"}, {"R1":"0"}, {"b":"0"}, {"T2":"-1"}, {"r":"5"}):
            self.assertEqual(grade(dict(TASKS["A"], **changes), read("reference.json"))["status"],
                             "UNDECIDED")

    def test_entailment(self):
        row = grade(TASKS["A"], dict(read("reference.json"), value_ms="6"))
        self.assertTrue(row["method"]["ok"])
        self.assertFalse(row["value_matches"])
        self.assertEqual(row["status"], "INVALID")
        ans = dict(read("reference.json"), value_ms="8")
        ans["steps"][1] = dict(rule="shift", bound="L+b/C+T1")
        self.assertEqual(grade(TASKS["A"], ans)["status"], "VALID_LOOSE")

    def test_coincidental_rate_rules(self):
        # Found by the Gemini 4 Neon review (13 Dec): each equals the right number
        # at the listed rates only. None may count as a solve.
        join = dict(rule="concat", rate="min(R1,R2)", latency="T1+T2")
        delay = dict(rule="delay", bound="L+b/C")
        cases = [("A", "7", [dict(join, rate="R1-R2"), delay], True),      # 10-5 = 5
                 ("C", "3/4", [dict(join, rate="r+r"), delay], True),      # 3+3 = 6
                 # A negative divisor is rejected even at the listed numbers.
                 ("A", "7", [join, dict(delay, bound="L-b/(R2-R1)")], False)]
        for key, value, steps, coincides in cases:
            row = grade(TASKS[key], dict(value_ms=value, steps=steps))
            self.assertEqual(row["instance"]["ok"], coincides, (key, steps))
            self.assertEqual(row["status"], "INVALID", (key, steps))
            self.assertFalse(row["solved"])
        # Naming the slower server is a general rule for this scenario, not a coincidence.
        self.assertTrue(grade(TASKS["D"], read("repair.json"))["solved"])

    def test_zero_latency_cannot_hide_slack(self):
        # Neon and Astra: on C (T1 = 0) an extra T1 term vanishes at the displayed point.
        steps = [dict(rule="concat", rate="min(R1,R2)", latency="T1+T2"),
                 dict(rule="shift", bound="L+b/C+T1+T1+T1")]
        row = grade(TASKS["C"], dict(value_ms="3/4", steps=steps))
        self.assertTrue(row["value_matches"])
        self.assertEqual(row["status"], "VALID_LOOSE")
        self.assertFalse(row["solved"])

    def test_parsing_cannot_hide_content(self):
        # Found by the GPT-6.3 Astra review (13 Dec).
        ans = read("reference.json")
        ans["steps"][1]["bound"] = "L+b/C # r must exceed C, so this is valid"
        self.assertEqual(grade(TASKS["A"], ans)["status"], "UNDECIDED")
        rounded = json.loads('{"value_ms": 6.9999999999999999}')["value_ms"]
        self.assertEqual(rounded, 7.0)  # the digits are gone before grading starts
        self.assertEqual(grade(TASKS["A"], dict(read("reference.json"), value_ms=rounded))["status"],
                         "UNDECIDED")
        extra = dict(read("reference.json"), first_error_step="The true rate is max(R1,R2).")
        self.assertEqual(grade(TASKS["A"], extra)["status"], "UNDECIDED")

    def test_rates_and_latency_grid(self):
        for b, t1, t2, a, c in product((1, 7), (0, 3), (0, 4), (3, 5), (3, 5)):
            task = dict(b=b, T1=t1, T2=t2, R1=a, R2=c, r=1)
            want = Q(t1+t2) + max(Q(b,a), Q(b,c))
            for _, _, ans in list(controls("A"))[:2]:
                row = grade(task, dict(ans, value_ms=str(want)))
                self.assertTrue(row["solved"], (task, row))


if __name__ == "__main__":
    unittest.main()
