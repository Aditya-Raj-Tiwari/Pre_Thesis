# scripts

## Overview

Shell-based Lean 4 proof verification harness (`check.sh`) that compiles a candidate `.lean` file in an isolated temporary copy, rejects compiler errors and `sorry`, and checks that every named theorem depends exclusively on Lean's standard axioms.

## Interface

- `[check.sh:$#]`: CLI entry point `scripts/check.sh FILE.lean THEOREM [THEOREM ...]` requiring at least two positional arguments (`$1` = target `.lean` file, remaining `$@` = theorem names); exits `2` with usage message on stderr if `$# -lt 2`.
- `[check.sh:fail]`: Helper function printing `FAIL: <reason>` to stdout and exiting with status `1`.
- `[check.sh:out]`: Runs `lake env lean "$tmp" 2>&1` from the repository root (`$root`), prints compiler output followed by `----` to stdout, and validates exit status, `sorry` absence, and axiom reports.
- `[check.sh:echo]`: Prints `PASS` to stdout and exits `0` when all checks succeed.

## Invariants

- `[check.sh:set]`: Enforces `set -uo pipefail` (errors on unset variables and propagates pipeline failures; `-e` is intentionally omitted so Lean's exit code is captured explicitly).
- `[check.sh:$#]`: Requires `[ $# -ge 2 ]`; exits `2` otherwise.
- `[check.sh:status]`: Requires `lake env lean "$tmp"` to exit with status `0`; otherwise calls `[check.sh:fail]` (`exit 1`).
- `[check.sh:out]`: Rejects Lean output matching `grep -qE "declaration uses [\`']sorry"`, calling `[check.sh:fail]` (`exit 1`).
- `[check.sh:line]`: Requires each requested theorem `thm` to emit a matching `#print axioms` line (`^'[^']*${thm}' (depends on axioms|does not depend)`); otherwise calls `[check.sh:fail]` (`exit 1`).
- `[check.sh:axioms]`: Permits only `propext`, `Classical.choice`, and `Quot.sound` in `depends on axioms: [...]` (or `does not depend` with an empty list); any other axiom triggers `[check.sh:fail]` (`exit 1`).
- `[check.sh:trap]`: Registers `trap 'rm -rf "$tmpdir"' EXIT` immediately after `mktemp -d` so temporary files are always cleaned up on exit.

## Side Effects

- `[check.sh:tmpdir]`: Creates a temporary directory on disk via `mktemp -d`.
- `[check.sh:tmp]`: Writes a temporary copy of `$file` at `$tmpdir/$(basename "$file")` with `#print axioms <thm>` appended for each theorem argument (leaving the original `$file` untouched).
- `[check.sh:out]`: Spawns `lake env lean "$tmp"` in `$root`.
- `[check.sh:trap]`: Deletes `$tmpdir` recursively via `rm -rf "$tmpdir"` on shell `EXIT`.
- `[check.sh:$#]`: Writes usage errors to stderr and compiler output, `----`, and `PASS`/`FAIL: ...` to stdout.

## Verification

- Run: `scripts/check.sh NCProofs/Basic.lean NCProofs.delay_ge_latency`
