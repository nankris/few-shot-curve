# Number audit — 26 October 2026

Checked 82 numeric/provenance claims across the initial and final drafts, both PNG table sources, captions and plotted coordinates. Numerical mismatches: **0**; numerical corrections: **0**. Repeated occurrences are listed below rather than counted as independent claims. Wording corrections are documented separately in issues-found/05-presentation-interpretation-and-sensitivity.md.

Recomputation: `recompute_numbers.py` independently reads all three prediction files; `recomputed_numbers.json` preserves the results. Initial point estimates, earlier paired intervals, and every matched interval reproduce to floating-point precision. No old raw or summary file was rewritten. Design constants and model/precision identifiers are checked against saved metadata or the frozen recipe, not treated as empirical estimates.

The sensitivity outputs were calculated after appending the dated rule to PLAN.md. `demonstration-set-sensitivity/summary.json` records its plan and input hashes. All six leave-one-set-out estimates and intervals satisfy the predeclared criterion; this is a sensitivity ablation, not a fresh replication.

## Claim ledger

| ID / claim | Value in post or figure | Source file (repository-relative) | Recomputed value / verification | OK/FIXED |
|---|---|---|---|---|
| N001: Initial curve baseline accuracy | 25.0%, 25% | results/predictions.jsonl | 25.0 | OK |
| N002: Initial curve four-example mean | 42.4% | results/predictions.jsonl | 42.44444444444444 | OK |
| N003: All initial baseline predictions are World | every article | results/predictions.jsonl | 300/300 predictions = World; 75/300 correct | OK |
| N004: Earlier original no examples | 25.0 | prompt-layout-rerun/results/predictions.jsonl | 25.0 | OK |
| N005: Earlier original four examples | 37.2 | prompt-layout-rerun/results/predictions.jsonl | 37.166666666666664 | OK |
| N006: Earlier original change | 12.2 | prompt-layout-rerun/results/predictions.jsonl | 12.166666666666664 | OK |
| N007: Earlier original 95% change interval lower | 6.3 | prompt-layout-rerun/results/predictions.jsonl; prompt-layout-rerun/results/summary.json | 6.277777777777775 | OK |
| N008: Earlier original 95% change interval upper | 17.8 | prompt-layout-rerun/results/predictions.jsonl; prompt-layout-rerun/results/summary.json | 17.833333333333332 | OK |
| N009: Earlier revised no examples | 85.5 | prompt-layout-rerun/results/predictions.jsonl | 85.5 | OK |
| N010: Earlier revised four examples | 74.5 | prompt-layout-rerun/results/predictions.jsonl | 74.52777777777777 | OK |
| N011: Earlier revised change | -11.0 | prompt-layout-rerun/results/predictions.jsonl | -10.972222222222229 | OK |
| N012: Earlier revised 95% change interval lower | -14.7 | prompt-layout-rerun/results/predictions.jsonl; prompt-layout-rerun/results/summary.json | -14.694444444444443 | OK |
| N013: Earlier revised 95% change interval upper | -7.3 | prompt-layout-rerun/results/predictions.jsonl; prompt-layout-rerun/results/summary.json | -7.305555555555543 | OK |
| N014: Matched zero estimate | 84.6 | demonstration-presentation/results/predictions.jsonl | 84.58333333333333 | OK |
| N015: Matched zero 95% interval lower | 80.0 | demonstration-presentation/results/predictions.jsonl; demonstration-presentation/results/summary.json | 80.0 | OK |
| N016: Matched zero 95% interval upper | 88.8 | demonstration-presentation/results/predictions.jsonl; demonstration-presentation/results/summary.json | 88.75 | OK |
| N017: Matched chat estimate | 75.6 | demonstration-presentation/results/predictions.jsonl | 75.55555555555556 | OK |
| N018: Matched chat 95% interval lower | 71.2 | demonstration-presentation/results/predictions.jsonl; demonstration-presentation/results/summary.json | 71.18055555555556 | OK |
| N019: Matched chat 95% interval upper | 79.9 | demonstration-presentation/results/predictions.jsonl; demonstration-presentation/results/summary.json | 79.93055555555556 | OK |
| N020: Matched inline estimate | 67.1 | demonstration-presentation/results/predictions.jsonl | 67.08333333333333 | OK |
| N021: Matched inline 95% interval lower | 60.7 | demonstration-presentation/results/predictions.jsonl; demonstration-presentation/results/summary.json | 60.69444444444444 | OK |
| N022: Matched inline 95% interval upper | 73.3 | demonstration-presentation/results/predictions.jsonl; demonstration-presentation/results/summary.json | 73.26388888888889 | OK |
| N023: Matched inline_minus_chat estimate | -8.5 | demonstration-presentation/results/predictions.jsonl | -8.472222222222223 | OK |
| N024: Matched inline_minus_chat 95% interval lower | -14.3 | demonstration-presentation/results/predictions.jsonl; demonstration-presentation/results/summary.json | -14.305555555555555 | OK |
| N025: Matched inline_minus_chat 95% interval upper | -2.9 | demonstration-presentation/results/predictions.jsonl; demonstration-presentation/results/summary.json | -2.9166666666666665 | OK |
| N026: Matched chat_minus_zero estimate | -9.0 | demonstration-presentation/results/predictions.jsonl | -9.027777777777777 | OK |
| N027: Matched chat_minus_zero 95% interval lower | -14.1 | demonstration-presentation/results/predictions.jsonl; demonstration-presentation/results/summary.json | -14.097222222222221 | OK |
| N028: Matched chat_minus_zero 95% interval upper | -3.9 | demonstration-presentation/results/predictions.jsonl; demonstration-presentation/results/summary.json | -3.888888888888889 | OK |
| N029: Matched inline_minus_zero estimate | -17.5 | demonstration-presentation/results/predictions.jsonl | -17.5 | OK |
| N030: Matched inline_minus_zero 95% interval lower | -24.7 | demonstration-presentation/results/predictions.jsonl; demonstration-presentation/results/summary.json | -24.72222222222222 | OK |
| N031: Matched inline_minus_zero 95% interval upper | -10.4 | demonstration-presentation/results/predictions.jsonl; demonstration-presentation/results/summary.json | -10.416666666666668 | OK |
| N032: Plot chat set 1 coordinate | 76.25 | demonstration-presentation/results/predictions.jsonl | 76.25 | OK |
| N033: Plot chat set 2 coordinate | 80 | demonstration-presentation/results/predictions.jsonl | 80.0 | OK |
| N034: Plot chat set 3 coordinate | 73.75 | demonstration-presentation/results/predictions.jsonl | 73.75 | OK |
| N035: Plot chat set 4 coordinate | 74.5833333333 | demonstration-presentation/results/predictions.jsonl | 74.58333333333333 | OK |
| N036: Plot chat set 5 coordinate | 74.5833333333 | demonstration-presentation/results/predictions.jsonl | 74.58333333333333 | OK |
| N037: Plot chat set 6 coordinate | 74.1666666667 | demonstration-presentation/results/predictions.jsonl | 74.16666666666667 | OK |
| N038: chat set minimum | 73.8% | demonstration-presentation/results/predictions.jsonl | 73.75 | OK |
| N039: chat set maximum | 80.0% | demonstration-presentation/results/predictions.jsonl | 80.0 | OK |
| N040: Plot inline set 1 coordinate | 77.5 | demonstration-presentation/results/predictions.jsonl | 77.5 | OK |
| N041: Plot inline set 2 coordinate | 67.9166666667 | demonstration-presentation/results/predictions.jsonl | 67.91666666666667 | OK |
| N042: Plot inline set 3 coordinate | 68.75 | demonstration-presentation/results/predictions.jsonl | 68.75 | OK |
| N043: Plot inline set 4 coordinate | 69.5833333333 | demonstration-presentation/results/predictions.jsonl | 69.58333333333333 | OK |
| N044: Plot inline set 5 coordinate | 56.6666666667 | demonstration-presentation/results/predictions.jsonl | 56.666666666666664 | OK |
| N045: Plot inline set 6 coordinate | 62.0833333333 | demonstration-presentation/results/predictions.jsonl | 62.083333333333336 | OK |
| N046: inline set minimum | 56.7% | demonstration-presentation/results/predictions.jsonl | 56.666666666666664 | OK |
| N047: inline set maximum | 77.5% | demonstration-presentation/results/predictions.jsonl | 77.5 | OK |
| N048: Sets worse in one message | five of six | demonstration-presentation/results/predictions.jsonl | 5 / 6 | OK |
| N049: Remaining set improvement | 1.25 points | demonstration-presentation/results/predictions.jsonl | 1.25 | OK |
| N050: Zero-example correct count | 203 | demonstration-presentation/results/predictions.jsonl | 203 | OK |
| N051: Earlier sample size | 600 | prompt-layout-rerun/results/predictions.jsonl | 600 | OK |
| N052: Matched sample size | 240 | demonstration-presentation/results/predictions.jsonl | 240 | OK |
| N053: Articles per class | 60 | demonstration-presentation/results/predictions.jsonl | [60, 60, 60, 60] | OK |
| N054: Matched unique predictions | 3,120 | demonstration-presentation/results/predictions.jsonl | 3120 | OK |
| N055: Demonstration sets | six | demonstration-presentation/results/predictions.jsonl; prompt-layout-rerun/data/inputs.json | 6 | OK |
| N056: Examples per set / category count / candidate letters | four | prompt-layout-rerun/data/inputs.json; demonstration-presentation/results/metadata.json | six sets each contain labels 0,1,2,3 once; four label tokens | OK |
| N057: Training examples per category per set | one | prompt-layout-rerun/data/inputs.json | 1 per label in every set | OK |
| N058: No-example condition | zero, no examples | demonstration-presentation/results/predictions.jsonl; demonstration-presentation/results/metadata.json | zero demonstrations in saved zero prompt | OK |
| N059: One-message presentation | one, single | demonstration-presentation/results/metadata.json | one user message; matched chat arm has separate example turns | OK |
| N060: Two tested presentations | both, two | demonstration-presentation/results/metadata.json | chat and inline (plus zero-example baseline) | OK |
| N061: Model name (digits are identifier, not measured parameter count) | Qwen3-0.6B | prompt-layout-rerun/data/inputs.json | Qwen/Qwen3-0.6B | OK |
| N062: Number of models/datasets/example counts tested | one | prompt-layout-rerun/data/inputs.json | one model, AG News; four-example arms versus baseline | OK |
| N063: Earlier precision identifier | float32 | prompt-layout-rerun/results/metadata.json | float32 | OK |
| N064: Matched precision identifier | bfloat16 | demonstration-presentation/results/metadata.json | bfloat16 | OK |
| N065: Matched CPU threads | two | demonstration-presentation/results/metadata.json | 2 | OK |
| N066: Article preprocessing token cap | 128 | prompt-layout-rerun/data/inputs.json; prompt-layout-rerun/scripts/prepare.py | encode article then [:128] then decode; source text saved in inputs | OK |
| N067: Confidence level (design setting) | 95% | demonstration-presentation/results/summary.json; demonstration-presentation/analyze.py | percentiles 2.5 and 97.5; 95% nominal coverage | OK |
| N068: Bootstrap replicate count | 10,000 | demonstration-presentation/results/summary.json | 10000 | OK |
| N069: Presentation recovery threshold | +5 | PLAN.md; demonstration-presentation/results/summary.json | lower bound >5; upper bound <5 rejects magnitude | OK |
| N070: Earlier original gain threshold | +15 | prompt-layout-rerun/README.md; prompt-layout-rerun/results/summary.json | lower bound >=15; observed 6.277777777777775 | OK |
| N071: Earlier revised gain threshold | +5 | prompt-layout-rerun/README.md; prompt-layout-rerun/results/summary.json | upper bound <5; observed -7.305555555555543 | OK |
| N072: Unestablished equivalence margin mentioned in initial draft | two points | PLAN.md | 2-point equivalence explicitly not established; no estimated equivalence result | OK |
| N073: Sensitivity sets removed per panel | one | PLAN.md; demonstration-set-sensitivity/summary.json | 1 | OK |
| N074: Sensitivity sets retained per panel | five | demonstration-set-sensitivity/summary.json | 5 | OK |
| N075: Sensitivity panels satisfying frozen criterion | six | demonstration-set-sensitivity/summary.json | 6 | OK |
| N076: Sensitivity estimate minimum | -10.4 | demonstration-set-sensitivity/summary.json | -10.416666666666668 | OK |
| N077: Sensitivity estimate maximum | -6.6 | demonstration-set-sensitivity/summary.json | -6.583333333333333 | OK |
| N078: Sensitivity upper endpoint closest to zero | −1.5 | demonstration-set-sensitivity/summary.json | -1.5 | OK |
| N079: Sensitivity sign threshold | zero | PLAN.md; demonstration-set-sensitivity/summary.json | all upper endpoints <0 | OK |
| N080: Figure placeholders | 1, 2, 3 | demonstration-presentation/render.py; demonstration-presentation/results/earlier_comparison.md | editorial sequence; filenames verified, not experimental measurements | OK |
| N081: Plot set labels | 1, 2, 3, 4, 5, 6 | demonstration-presentation/render.py | six saved sets labelled using index + 1 | OK |
| N082: Plot y-axis ticks | 60, 65, 70, 75, 80, 85 | demonstration-presentation/render.py; demonstration-presentation/results/matched_sets.png | axis coordinates, not measured results; plotted values audited separately | OK |

## Initial draft: exhaustive number occurrence inventory

Model and precision names are kept intact. Ordinal words used to order prose or describe prompt order are editorial, not measured quantities. Signed decreases and positive “cost/down” magnitudes refer to the same signed contrast.

| Location | Values in order (repeats retained) | Ledger claim context | Status |
|---|---|---|---|
| L1 | one; 8.5 | matched inline_minus_chat; one-message | OK |
| L3 | Qwen3-0.6B; 75.6%; 67.1%; one; 240; zero | model; matched accuracies; sample; zero; one-message | OK |
| L9 | One; 67.1%; 75.6%; −8.5; 95%; −14.3; −2.9; 84.6%; zero | matched estimates and intervals; zero; one-message | OK |
| L11 | Four | examples per set | OK |
| L13 | first; four; 25.0%; 42.4% | initial curve; examples per set | OK |
| L15 | four; 25% | initial curve; category count | OK |
| L17 | 85.5%; 74.5%; four | earlier revised; examples per set | OK |
| L21 | Qwen3-0.6B; four; one | model; examples per category | OK |
| L23 | 600; four; six; first | earlier sample; sets; categories; recipe order | OK |
| L25 | 1 | figure placeholders | OK |
| L26 | 600; six; float32; Four; 95% | earlier sample; sets; precision; confidence | OK |
| L31 | One; single | one-message | OK |
| L33 | Both | two presentations | OK |
| L35 | first; 60; 240; both; six; 3,120; 3,120 | matched sample; class counts; predictions; sets; selection order | OK |
| L37 | bfloat16; two; four; 128; zero; float32 | precision; threads; label count; token cap; zero | OK |
| L41 | 2 | figure placeholders | OK |
| L42 | 240; six; 95%; 10,000 | matched sample; sets; confidence; bootstrap | OK |
| L44 | zero; 203; 240; 84.6%; Four; 75.6%; −9.0; zero; 95%; −14.1; −3.9 | matched zero and chat estimates; chat_minus_zero CI; correct count | OK |
| L46 | one; 67.1%; −17.5; zero; 95%; −24.7; −10.4; −8.5; 95%; −14.3; −2.9 | matched inline estimate and contrasts; zero; one-message | OK |
| L48 | four; six | sets; examples per set | OK |
| L50 | 95%; one; +5; −2.9; zero; two | recovery threshold; confidence; inline_minus_chat upper bound; zero; presentations | OK |
| L52 | Six; 240; two; six | sets; sample; unestablished equivalence margin | OK |
| L56 | 3 | figure placeholders | OK |
| L57 | zero | zero | OK |
| L59 | one | one-message | OK |
| L61 | Five; six; one; 1.25; zero; one; 56.7%; 77.5%; 73.8%; 80.0%; single | sets worse; set improvement; set ranges; zero; one-message | OK |
| L63 | both; zero | one-message | OK |
| L65 | one | one-message | OK |
| L71 | two; four | two presentations; examples per set | OK |
| L73 | 95%; +15; +5; +6.3 | earlier thresholds; original CI lower; confidence | OK |
| L75 | −11.0; second; +5; zero | earlier revised change; threshold; zero; second condition | OK |
| L81 | One; one; one | model/dataset/example count scope | OK |
| L82 | six | sets | OK |
| L83 | float32; bfloat16 | precision | OK |
| L85 | zero; zero | zero | OK |
| L91 | First; one | one category | OK |
| L93 | Second; single | one-message; rhetorical Second | OK |
| L95 | Third; zero | zero; rhetorical Third | OK |
| L97 | zero | zero | OK |

## Final draft: exhaustive number occurrence inventory

Model and precision names are kept intact. Ordinal words used to order prose or describe prompt order are editorial, not measured quantities. Signed decreases and positive “cost/down” magnitudes refer to the same signed contrast.

| Location | Values in order (repeats retained) | Ledger claim context | Status |
|---|---|---|---|
| L1 | one; 8.5 | matched inline_minus_chat; one-message | OK |
| L3 | Qwen3-0.6B; 75.6%; 67.1%; one; 240; zero | model; matched accuracies; sample; zero; one-message | OK |
| L7 | one; 8.5; 95%; −14.3; −2.9; Both; 84.6%; zero | matched contrast and CI; zero; one-message | OK |
| L9 | single | sensitivity removed set | OK |
| L11 | first; four; 25.0%; 42.4%; four; 25% | initial curve; category and example count; rhetorical first | OK |
| L13 | 600; 85.5%; 74.5%; four | earlier revised; sample; examples | OK |
| L17 | Qwen3-0.6B; four; one | model; examples per category | OK |
| L19 | six; first | sets; recipe order | OK |
| L21 | 1 | figure placeholders | OK |
| L22 | 600; six; float32; Four; 95% | earlier sample; sets; precision; confidence | OK |
| L27 | One; single | one-message | OK |
| L29 | Both; first; 60; 240; 3,120; both; six | sample; class counts; predictions; sets; two presentations; selection order | OK |
| L31 | bfloat16; two; four; 128 | precision; threads; label count; token cap | OK |
| L35 | 2 | figure placeholders | OK |
| L36 | 240; six; 95%; 10,000 | sample; sets; confidence; bootstrap | OK |
| L38 | zero; 203; 240; 84.6%; 75.6%; 9.0; 95%; −14.1; −3.9; One; 67.1%; 17.5; zero; 95%; −24.7; −10.4 | zero correct count; matched accuracies and contrasts | OK |
| L40 | one; −8.5; 95%; −14.3; −2.9; six | matched inline_minus_chat and CI; sets; one-message | OK |
| L42 | 95%; +5; −2.9 | recovery threshold; confidence; inline_minus_chat upper endpoint | OK |
| L44 | one; 95%; zero; six; five; −10.4; −6.6; zero; −1.5; single | sensitivity panel count; retained and removed sets; extrema; zero; confidence | OK |
| L48 | 3 | figure placeholders | OK |
| L49 | zero | zero | OK |
| L51 | both; zero; Five; six; one; 1.25 | sets worse; improvement; two presentations; zero; one-message | OK |
| L53 | one | one-message | OK |
| L59 | 95%; +15; +5; +6.3 | earlier thresholds; original lower endpoint; confidence | OK |
| L61 | −11.0; second; +5; zero | earlier revised gain; threshold; zero; second condition | OK |
| L65 | One | model/dataset scope | OK |
| L66 | Six; single | sets; sensitivity removal | OK |
| L67 | float32; bfloat16 | precision | OK |
| L68 | zero | zero | OK |
| L72 | zero | zero | OK |
| L74 | zero | zero | OK |

## Earlier table: PNG source inventory

| Source line | Values in order | Verification |
|---|---|---|
| demonstration-presentation/results/earlier_comparison.md:L1 | Four; six; 95% | Corresponding estimate/endpoint in claim ledger above: OK |
| demonstration-presentation/results/earlier_comparison.md:L3 | 25.0%; 37.2%; +12.2; +6.3; +17.8 | Corresponding estimate/endpoint in claim ledger above: OK |
| demonstration-presentation/results/earlier_comparison.md:L4 | 85.5%; 74.5%; −11.0; −14.7; −7.3 | Corresponding estimate/endpoint in claim ledger above: OK |

## Matched table: PNG source inventory

| Source line | Values in order | Verification |
|---|---|---|
| demonstration-presentation/results/results.md:L1 | 95%; zero; 95% | Corresponding estimate/endpoint in claim ledger above: OK |
| demonstration-presentation/results/results.md:L3 | 84.6%; 80.0; 88.8 | Corresponding estimate/endpoint in claim ledger above: OK |
| demonstration-presentation/results/results.md:L4 | Four; 75.6%; 71.2; 79.9; -9.0; -14.1; -3.9 | Corresponding estimate/endpoint in claim ledger above: OK |
| demonstration-presentation/results/results.md:L5 | Four; one; 67.1%; 60.7; 73.3; -17.5; -24.7; -10.4 | Corresponding estimate/endpoint in claim ledger above: OK |

## Figure inspection and coverage

All three referenced PNGs were opened and visually inspected. Both tables match their saved Markdown sources exactly at displayed precision; no rerender was necessary. The earlier table title/subtitle additionally contains 600 articles, six sets and float32; the matched table contains 240 articles, six sets, bfloat16 and a 95% footnote. These metadata values are included in the ledger. The plot has six set labels, baseline 84.6%, twelve coordinates and ticks 60 through 85 in steps of five; all are covered above. There are no other numbered figure captions.

Quantifiers such as “every article” and “all sets” were checked from predictions: original baseline predicts World everywhere; every chat/inline set is below the matched zero baseline; five inline sets worsen and one improves. Model name digits are not an exact parameter-count claim. “First 60” follows saved selection indices, and each demonstration set contains every class once.

## Artifact checks

Numeric/name/number-word occurrences in draft and table inventories: 287. Figure-only metadata and coordinates are separately covered in the ledger.
Final draft: 1,028 whitespace-delimited words; italic subtitle: 157 characters. Three image placeholders; no Markdown tables. Required sections, repository link and sign-off present. Initial and final SHA-256 values below identify the audited text without copying filesystem-specific identifiers.

- Initial draft: `de3a72c9b014ab682d11aebe2ecf50159021ef15909fedc0e89be4b53f9afe59`
- Final draft: `f9caea15623048cd94ea8d1c1776571c2fe11bdaf89b328397f1a2fa4405f9d4`
