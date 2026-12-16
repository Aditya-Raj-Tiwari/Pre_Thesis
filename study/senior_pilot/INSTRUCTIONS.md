# Two servers, one flow

Return a justified upper bound on **virtual delay** for the selected item. We want the smallest guarantee from the given curves. State a reusable derivation for **all positive bursts and all nonnegative latencies at the listed rates**, plus the answer for the displayed numbers. Rate expressions must also be general: they must stay correct for other rates as long as the same server remains the slower one and r stays below both. Naming the slower server (here `R2`) is fine; a rule that only matches these numbers, such as `R1-R2` when R1 = 10 and R2 = 5, is wrong. For an audit, also name the first incorrect step in the draft, counting from 1, and give the full corrected derivation. The draft's step number refers to the general claim.

One lossless flow crosses two causal servers in sequence. No cross traffic enters. Time is continuous, cumulative functions are nondecreasing and left-continuous, and departures never exceed arrivals. The input token bucket is zero at 0 and b + rt for t > 0. Server i offers a rate-latency service curve Ri max(t − Ti, 0). Bursts are in kbit, times in ms, and rates in kbit/ms. Each task has 0 < r < min(R1,R2).

## Answer format

Supply a JSON object with `value_ms` as a decimal or fraction string (quoted, because JSON numbers get rounded), `steps` as an ordered array, and `first_error_step` as an integer on audits. Use exact arithmetic. Put your mathematical justification in the steps. Free prose belongs in a separate `prose` field and requires human review. Explanations can use any sound method. The automatic reader knows these two-step forms.

- `concat` gives the exact combined `rate` and `latency`. These become C and L. Then `delay` reports the exact closed-form `bound` for that service, or `shift` supplies a sufficient horizontal shift `bound` for every interval.
- `output` gives the standard output `burst` of server 1, denoted B, with rate r. Then `sum_hops` gives the closed-form delays `first` and `second` and their sum `bound`.

Each step has a `rule` plus those named fields. Each field is a formula string. Allowed names are b, r, R1, T1, R2, T2 and the exports of the previous step. Use parentheses, +, − (typed as -), *, /, min and max. Only multiply a time by a rate, divide a burst by a rate, and take min or max of rates. Do not substitute displayed numbers into your general formula. For example, a transmission time can be written as `b/R1`.

An unfamiliar proof may instead be submitted as `{"value_ms":"…", "prose":"…"}`. It goes to review. A number alone earns a value score only. A correct but weaker bound earns derivation credit separately from matching the requested best bound.
