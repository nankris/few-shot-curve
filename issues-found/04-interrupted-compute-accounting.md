# Interrupted scoring and incomplete compute accounting

## What
An interrupted scoring invocation saved predictions but no end-of-run timing footer.

## Evidence
At continuation, `demonstration-presentation/results/predictions.jsonl` contained
1,740 rows while `compute.jsonl` accounted for 1,609 test rows plus the pilot.
Each saved prediction includes its forward-pass time. The run writes and flushes
one complete row at a time, and resumption checks uniqueness before appending.

## Impact
Summing invocation footers undercounts wall time and does not establish a peak
memory measurement for the interrupted invocation. This does not invalidate
completed predictions; full coverage and label-logit validation are required.

## Fix/status
Retain all raw rows. Report total saved test-forward time separately from recorded
invocation wall time and peak RSS. Explicitly mark incomplete invocation telemetry
in the summary. Resume under the same memory limit, software and model contract.


## Long elapsed-time observation during completion
A subsequent invocation recorded 479 additional rows over 11,808.64 elapsed
seconds. One saved row alone recorded 10,652.55 seconds; the median across the
first 2,234 rows was 0.424 seconds. Timing uses wall-clock measurements, not
process CPU time. These logs cannot establish the cause of the long interval.
The twenty-minute checkpoint is tested between forwards, so it could not enforce
its intended duration during that interval. The observed invocation exceeded the
ninety-minute target. Predictions were retained and the remaining rows resumed.
Report the long intervals rather than subtracting them or calling elapsed time
active CPU compute. This is an execution limitation, not an accuracy exclusion.
