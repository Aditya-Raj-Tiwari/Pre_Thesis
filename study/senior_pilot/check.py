"""Small, exact checker for the closed fragment described in INSTRUCTIONS.md."""
from __future__ import annotations

import argparse
import ast
import json
from dataclasses import dataclass
from fractions import Fraction as Q
from pathlib import Path

HERE = Path(__file__).resolve().parent
TASKS = {t["id"]: t for t in json.loads((HERE / "tasks.json").read_text())}


class Review(Exception):
    """The machine cannot read this justification. A reviewer must decide."""


class Incorrect(Exception):
    """A checkable mathematical assertion failed."""


def require(condition, reason):
    if not condition:
        raise Incorrect(reason)


@dataclass(frozen=True)
class Form:
    """Linear in (b, T1, T2) for the fixed rates. Units are kbit or ms."""
    unit: str
    coeffs: tuple[Q, Q, Q]

    def at(self, point):
        return sum(a * x for a, x in zip(self.coeffs, point, strict=True))

    def scaled(self, k, unit):
        return Form(unit, tuple(k * a for a in self.coeffs))

    def plus(self, other, sign=1):
        require(self.unit == other.unit, "cannot add a time and a burst")
        return Form(self.unit, tuple(x + sign*y for x, y in zip(self.coeffs, other.coeffs)))


BURST = Form("kbit", (Q(1), Q(0), Q(0)))
T1 = Form("ms", (Q(0), Q(1), Q(0)))
T2 = Form("ms", (Q(0), Q(0), Q(1)))


def expression(text, env):
    """Read only dimensioned linear expressions. Never execute submitted code."""
    def read(node):
        if isinstance(node, ast.Name):
            if node.id in env:
                return env[node.id]
            if node.id in ("C", "L", "B"):
                raise Incorrect(f"{node.id} was never derived")
            raise Review(f"unknown symbol {node.id}")
        if (isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
                and node.func.id in ("min", "max") and len(node.args) == 2 and not node.keywords):
            a, b = map(read, node.args)
            if isinstance(a, Q) and isinstance(b, Q):
                return (min if node.func.id == "min" else max)(a, b)
            raise Review("only min/max of rates is supported")
        if isinstance(node, ast.BinOp):
            x, y = read(node.left), read(node.right)
            if isinstance(node.op, (ast.Add, ast.Sub)):
                sign = 1 if isinstance(node.op, ast.Add) else -1
                if isinstance(x, Q) and isinstance(y, Q):
                    return x + sign*y
                require(isinstance(x, Form) and isinstance(y, Form), "incompatible units")
                return x.plus(y, sign)
            if isinstance(node.op, ast.Mult):
                if isinstance(x, Q):
                    x, y = y, x
                if isinstance(x, Form) and x.unit == "ms" and isinstance(y, Q):
                    return x.scaled(y, "kbit")
            if isinstance(node.op, ast.Div) and isinstance(x, Form) and isinstance(y, Q):
                require(y > 0, "division by a rate that is not positive")
                if x.unit == "kbit":
                    return x.scaled(1/y, "ms")
        raise Review("expression outside the linear fragment")

    if not isinstance(text, str) or len(text) > 256 or not text.isascii():
        raise Review("expected a short ASCII formula")
    if "#" in text:
        # Python drops comments silently. A justification hidden there needs a reader.
        raise Review("comment text inside a formula")
    try:
        return read(ast.parse(text.strip(), mode="eval").body)
    except SyntaxError as exc:
        raise Review("unreadable expression") from exc


def rates(task):
    r, a, b = (Q(task[k]) for k in ("r", "R1", "R2"))
    if not 0 < r < min(a, b):
        raise Review("outside the strictly stable task family")
    return r, a, b


def point(task):
    x = tuple(Q(task[k]) for k in ("b", "T1", "T2"))
    if x[0] <= 0 or min(x[1:]) < 0:
        raise Review("expected positive burst and nonnegative latencies")
    return x


def reference(task):
    _, a, b = rates(task)
    burst, t1, t2 = point(task)
    return t1 + t2 + burst / min(a, b)


# Pairs (slower, faster) and arrival-rate fractions for the extra rate settings.
OTHER_RATES = ((Q(7, 2), Q(41, 5), Q(1, 2)), (Q(13, 3), Q(19, 2), Q(1, 3)),
               (Q(29, 4), Q(53, 6), Q(3, 5)))


def rate_settings(task):
    """The listed rates, then three others where the same server is slower and r < min.

    Fixed rates make every rate expression a constant, so a wrong rule such as R1-R2
    can equal min(R1,R2) by coincidence. Repeating the check at unrelated rates exposes
    it. This is random-point identity testing with fixed points, not a symbolic proof.
    """
    r, a, b = rates(task)
    settings = [(r, a, b)]
    for slow, fast, k in OTHER_RATES:
        if a == b:
            settings.append((k * slow, slow, slow))
        elif a < b:
            settings.append((k * slow, slow, fast))
        else:
            settings.append((k * slow, fast, slow))
    return settings


def general(task, steps):
    """Check the claimed rule for all bursts and latencies, at every rate setting.

    Returns the earliest failing step over all settings, so the first error of a draft
    does not depend on which rates happen to be listed.
    """
    results = [replay(dict(task, r=str(r), R1=str(a), R2=str(b)), steps)
               for r, a, b in rate_settings(task)]
    failed = [x for x in results if not x["ok"]]
    if failed:
        first = min(failed, key=lambda x: x["step"])
        if results[0]["ok"] or results[0]["step"] > first["step"]:
            first = dict(first, reason=first["reason"] + " (at other rates with the same slower server)")
        return first
    return dict(results[0], tight=all(x["tight"] for x in results))


def replay(task, steps, at=None):
    """Check a concrete point, or prove identities/inequalities by coefficients."""
    r, a, b = rates(task)
    env = dict(b=BURST, r=r, R1=a, R2=b, T1=T1, T2=T2)

    def form(step, field, unit):
        x = expression(step.get(field), env)
        require(isinstance(x, Form) and x.unit == unit, f"{field} must have unit {unit}")
        return x

    def compare(actual, expected, message, upper=False):
        delta = actual.plus(expected, -1)
        # All three variables vary independently. A negative coefficient
        # makes the inequality fail by increasing just that variable.
        values = delta.coeffs if at is None else [delta.at(at)]
        require(all(v >= 0 if upper else v == 0 for v in values), message)

    if not isinstance(steps, list) or not all(isinstance(s, dict) for s in steps):
        raise Review("expected an array of steps")
    if len(steps) != 2:
        raise Review("expected a two-step certificate")
    first, last = steps
    route = (first.get("rule"), last.get("rule"))
    if route not in (("concat", "delay"), ("concat", "shift"), ("output", "sum_hops")):
        raise Review("unrecognized proof route")

    def fields(step, *keys):
        if set(step) != {"rule", *keys}:
            raise Review("missing or additional step fields")

    index = 1
    try:
        if route[0] == "concat":
            fields(first, "rate", "latency")
            c = expression(first["rate"], env)
            require(c == min(a, b), "concatenation requires the bottleneck rate")
            latency = form(first, "latency", "ms")
            compare(latency, T1.plus(T2), "concatenation requires both latencies")
            env.update(C=c, L=latency)
            index = 2
            fields(last, "bound")
            bound = form(last, "bound", "ms")
            if route[1] == "delay":
                compare(bound, latency.plus(BURST.scaled(1/c, "ms")), "delay must equal L + b/C")
            else:
                # For t > 0, b + rt <= C(t + d - L) if r <= C and C(d-L) >= b.
                require(r <= c, "arrival rate exceeds service")
                compare(bound.plus(latency, -1).scaled(c, "kbit"), BURST,
                        "the proposed shift does not cover the burst", upper=True)
        else:
            fields(first, "burst")
            out = form(first, "burst", "kbit")
            compare(out, BURST.plus(T1.scaled(r, "kbit")), "hop 2 needs the propagated burst b + r*T1")
            env["B"] = out
            index = 2
            fields(last, "first", "second", "bound")
            d1, d2 = form(last, "first", "ms"), form(last, "second", "ms")
            compare(d1, T1.plus(BURST.scaled(1/a, "ms")), "wrong first-hop delay")
            compare(d2, T2.plus(out.scaled(1/b, "ms")), "wrong second-hop delay")
            bound = form(last, "bound", "ms")
            compare(bound, d1.plus(d2), "the two hop delays do not sum to this value")
        best = T1.plus(T2).plus(BURST.scaled(1/min(a, b), "ms"))
        return {"ok": True, "ms": str(bound.at(point(task) if at is None else at)),
                "tight": bound.coeffs == best.coeffs}
    except Incorrect as exc:
        return {"ok": False, "step": index, "reason": str(exc)}


def variants(task):
    burst, t1, t2 = point(task)
    return {"T2+1": (burst, t1, t2+1), "double_b": (2*burst, t1, t2),
            "T1+1": (burst, t1+1, t2)}


def grade(task, answer):
    """Separate value, diagnosis, instance, general method, and overall success."""
    result = {"status": "UNDECIDED", "value_matches": None, "diagnosis_ok": None,
              "solved": None}
    try:
        if not isinstance(answer, dict):
            raise Review("expected an answer object")
        ref = reference(task)
        result["reference_ms"] = str(ref)
        diagnosis = True
        if "draft" in task:
            error = general(task, task["draft"])
            if error["ok"]:
                raise Review("draft lacks a confirmed error")
            location = answer.get("first_error_step")
            diagnosis = type(location) is int and location == error["step"]
            result["diagnosis_ok"] = diagnosis
        elif "first_error_step" in answer:
            raise Review("first_error_step belongs only to audits")
        raw = answer.get("value_ms")
        if type(raw) not in (str, int):
            # A JSON float has already been rounded: 6.9999999999999999 arrives as 7.0.
            raise Review("missing value_ms, or not an exact string")
        value = Q(str(raw))
        result["value_matches"] = value == ref
        if answer.get("prose") or set(answer) - {"value_ms", "steps", "first_error_step", "prose"}:
            raise Review("untranslated content needs review")
        steps = answer.get("steps")
        if steps is None or steps == []:
            result.update(status="NO_DERIVATION", solved=False)
            return result
        instance = replay(task, steps, point(task))
        method = general(task, steps)
        result.update(instance=instance, method=method,
                      variants={name: replay(task, steps, p) for name, p in variants(task).items()})
        result["solved"] = False
        if not method["ok"]:
            result["status"] = "INVALID"
        elif not instance["ok"] or Q(instance["ms"]) != value:
            result.update(status="INVALID", reason="reported number differs from the derived bound")
        else:
            best = value == ref and method["tight"]
            result["status"] = "VALID" if best else "VALID_LOOSE"
            if value == ref and not best:
                # E.g. +3*T1 on task C, where T1 = 0 hides the slack.
                result["reason"] = "best value here, but the general formula is looser elsewhere"
            result["solved"] = diagnosis and best
    except (Review, ValueError, ZeroDivisionError) as exc:
        result["reason"] = str(exc)
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("task", choices=TASKS)
    parser.add_argument("answer", type=Path)
    args = parser.parse_args()
    try:
        submission = json.loads(args.answer.read_text())
    except json.JSONDecodeError as exc:
        parser.error(f"invalid submission JSON: {exc}")
    print(json.dumps(grade(TASKS[args.task], submission), indent=2))
