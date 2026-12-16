# Coordinator adjudication of L2 "undecided" answers (documented stand-in for expert review)

All six T3 answers with a value below the (non-tight) SFA method reference were checked by hand: none is a valid tighter bound.
- luna-low names s3 T3-15, T3-16; wrong_cards s1 T3-13: a single TH_BLIND step that "returns" a delay number; no derivation → invalid (unsupported).
- luna-low correct_cards s1 T3-09, T3-10, T3-11: residual curve computed, then the delay formula mixes the residual rate with the raw server latency (e.g. 0.2 + 6/47 instead of 30/47 + 6/47) → invalid (E3).
(T3-16 correct_cards was already flagged E3 by L2.)
The three sibling refusals (S3-09, S3-10, S4-21, wrong_cards) were correct ("strict service is missing"); they were "undecided" only because the model wrote theorem_id as the string "null" — fixed in the checker (normalisation), not adjudicated.
