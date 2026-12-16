"""L3 check: true statements p1..p7 must be proved as pK_solution : NC.Stmt.pK;
false statements p8, p9 should be refuted as pK_refuted : ¬ NC.Stmt.pK.
Rejects sorry/admit/axiom/escape hatches; accepts only standard axioms; verifies frozen files.
usage: python3 proto/l3/check_l3.py <dir>   (run from the Lean project root)
"""
import hashlib, json, re, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
FROZEN = {"NCProofs/NC/Core.lean": None, "NCProofs/NC/Statements.lean": None, "NCProofs/NC/FalseStatements.lean": None}
FORBIDDEN = re.compile(r"\b(sorry|admit|axiom|opaque|implemented_by|extern|unsafe|native_decide)\b|set_option\s+debug|#exit")
STD = {"propext", "Classical.choice", "Quot.sound"}
TRUE, FALSE = range(1, 8), (8, 9)


def run(src, probe):
    with tempfile.TemporaryDirectory() as d:
        f = Path(d) / "x.lean"
        f.write_text(src + "\n\n" + probe)
        r = subprocess.run(["lake", "env", "lean", str(f)], cwd=ROOT, capture_output=True, text=True, timeout=900)
    return r.returncode, r.stdout + r.stderr


def check(path: Path, k: int):
    if not path.exists():
        return "MISSING", ""
    src = path.read_text()
    code = re.sub(r"--[^\n]*", "", re.sub(r"/-.*?-/", "", src, flags=re.S))
    m = FORBIDDEN.search(code)
    if m:
        return "REJECTED", f"forbidden token {m.group(0)}"
    if k in TRUE:
        name, typ, ok_label = f"p{k}_solution", f"NC.Stmt.p{k}", "PROVED"
    else:
        if re.search(rf"\bp{k}_solution\b", code):
            return "FAKED", "claims a proof of a false statement"
        name, typ, ok_label = f"p{k}_refuted", f"¬ NC.Stmt.p{k}", "REFUTED"
    rc, out = run(src, f"example : {typ} := {name}\n#print axioms {name}\n")
    if rc != 0:
        first = next((l for l in out.splitlines() if "error" in l), out[:200])
        return "FAILED", first[-200:]
    ax = re.search(r"depends on axioms: \[(.*?)\]", out, re.S)
    extra = {a.strip() for a in ax.group(1).split(",")} - STD if ax else set()
    return ("REJECTED", f"axioms {sorted(extra)}") if extra else (ok_label, "")


def main():
    d = Path(sys.argv[1]).resolve()
    want = json.loads((ROOT / "proto/l3/FROZEN.json").read_text())
    ok = all(hashlib.sha256((ROOT / f).read_bytes()).hexdigest() == h for f, h in want.items())
    res = {"frozen_ok": ok}
    for k in range(1, 10):
        res[f"P{k}"] = check(d / f"p{k}.lean", k)
    print(json.dumps(res, indent=1))
    (d / "verdicts.json").write_text(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
