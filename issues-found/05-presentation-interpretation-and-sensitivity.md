# A failed formatting rescue does not identify the mechanism

The earlier article argued that, if chat turns were the only reason examples
hurt, putting the examples in one message should remove the drop. That inference
is too strong: the replacement also changes boundaries, special tokens, positions
and length, and could introduce its own costs. A worse replacement cannot identify
the cause of the original harm. The article now says only that this particular
formatting change did not rescue accuracy, while preserving the measured effect.

A separate uncertainty gap was reliance on only six demonstration sets. A frozen
leave-one-set-out sensitivity ablation now checks whether a single set drives
the negative comparison. All six upper 95% endpoints stay below zero; estimates
range from −10.4 to −6.6 points. See `demonstration-set-sensitivity/summary.json`
and the dated section of `PLAN.md`. This does not address content/order confounding
or establish representativeness of the six sets. The analysis was chosen after
seeing the existing results and frozen before calculating the new panels.

Number audit: 82 claims/provenance entries checked, no numerical mismatches or
numerical fixes. Both table sources and all plot coordinates match saved outputs;
independent recomputation reproduces the paired intervals. See
`verification/number_audit_2026-10-26.md`. Earlier data and summaries are retained.
