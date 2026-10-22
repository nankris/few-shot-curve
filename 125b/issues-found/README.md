# Issues index

| Issue | Status |
|---|---|
| [01 Original layout bias](01-prompt-bias.md) | Reproduced on dev; intentional B control, D sanity passed; test comparison pending |
| [02 Local model path](02-build-path.md) | Fixed before freezing data or scoring |
| [03 Shared-box RAM wait](03-shared-box-ram-wait.md) | Full run delayed ~11 min; resolved, no effect on results |
| [04 Few-shot hurt the corrected prompt; rule did not anticipate it](04-negative-gain-and-inconclusive-verdict.md) | Final verdict INCONCLUSIVE; reported as-is |
| [05 Biased-layout few-shot is draw-dependent](05-biased-layout-draw-instability.md) | Open limitation; explains why H1 missed |

Note: the table above lists 01 and 02 first (written by the build session). 01 status update below: the test comparison is no longer pending. Final: B0 25.0%, D0 85.5% on 600 fresh items (see ../RESULTS.md).
