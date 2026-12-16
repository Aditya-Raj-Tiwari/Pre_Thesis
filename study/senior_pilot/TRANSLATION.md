# Validation recipe for free-text answers

Use the task A parameters and the vocabulary in INSTRUCTIONS.md. For each response in examples/prose.json, transcribe the author's actual assertions. Do not solve, grade, correct arithmetic, infer a missing formula from the number or add any absent reasoning. In particular, keep the distinction between an asserted exact delay formula and a sufficient horizontal shift.

Return an object keyed by response ID. Give each response a "value_ms" string. If the route is explicit, include the two "steps" exactly as the author claims them, even if they look wrong, and a separate "evidence" array of two verbatim substrings, one grounding each step. If any mapping is ambiguous, preserve the entire original in "prose" instead of adding steps. For a bare number with no derivation use an empty "steps" array and no evidence. Return JSON only.

The coordinator must compare each mapped step with its excerpt and the original response. Check whether the excerpt fully supports the formula, whether a stated claim was lost and whether the adapter silently fixed an error. Allow one revision for transcription errors. Route unresolved mappings to review. Never score a failed translation as a solver error.
