# Few-shot learning measured

**Headline: “Four examples took a 0.6B model from 25.0% to 42.4%.”**

**Verdict: DISPROVEN** under the fixed joint rule in README.md.

| Examples | Mean accuracy (95% CI) | Draw accuracies | Draw variance (pp²) | SD (pp) |
|---:|---:|---|---:|---:|
| 0 | 25.00% (20.33–30.00) | 25.00% | — | — |
| 1 | 25.22% (23.56–26.89) | 25.00%, 25.00%, 25.67% | 0.15 | 0.38 |
| 2 | 32.11% (30.00–34.22) | 35.00%, 26.00%, 35.33% | 28.04 | 5.30 |
| 4 | 42.44% (38.33–46.56) | 40.00%, 45.67%, 41.67% | 8.48 | 2.91 |
| 8 | 40.33% (36.00–44.56) | 52.67%, 27.00%, 41.33% | 165.44 | 12.86 |

Four minus zero examples: +17.44 pp (paired 95% CI +13.44 to +21.56). Eight minus four: -2.11 pp (paired 95% CI -5.11 to +0.78). The k=4 draw SD is 2.91 pp; “large” was preregistered as >=3 pp. The >=15 pp rise component is inconclusive; flattening within ±5 pp is inconclusive; observed large draw variation at k=4 is not supported. The joint verdict concerns this exact rule, including its observed k=4 SD cutoff; it does not disprove few-shot learning generally. At k=8 the draw range is 25.67 pp and the SD is 12.86 pp.

The zero-shot condition predicted World for 300/300 items. This weak, label-biased baseline makes the gain specific to this fixed prompt and letter-label mapping; it is not a general estimate of Qwen3 news comprehension. We retained the specified prompt rather than tuning it after observing results. Per-condition prediction counts and confusion matrices are saved in results/label_counts.json and results/validation.json.

## What was measured

The same 300 fixed test articles (75 per class) were scored for every condition. The three draws use disjoint-seed, nested training demonstrations, exactly balanced at k=4 and k=8; k=1 and k=2 use class counts differing by at most one. k means total examples, not examples per class. Each article is capped at 128 tokenizer tokens. The model receives a fixed A/B/C/D category mapping and the Qwen chat template with thinking disabled. Each label is one token; final-token log-softmax gives its exact conditional log-likelihood and the highest score wins. There is no generation, tuning, weight update, or selection of the best draw.

CIs use 10,000 paired item bootstraps, averaging the correctness across all three draws per item. They condition on these specific demonstrations. This preregistered bootstrap resamples items without class stratification, so class counts vary across replicates despite the original balanced design. Draw variance is sample variance of three whole-test accuracies, not binomial item variance; only three draws give weak information about variation across all possible prompts. The fixed balanced test design and selected text length limit generalization. AG News may have appeared in pretraining, so this measures prompting behavior rather than proving learning from previously unseen data.

## Comparison with earlier experiments

A LoRA r16 fine-tune from my [LoRA rank sweep](https://github.com/nankris/lora-rank-sweep) reached 90.9%, and a linear probe from my [tiny-model narrow-job study](https://github.com/nankris/tiny-model-narrow-job) reached 89%. Our four-example mean is 42.44%, -48.46 pp versus LoRA and -46.56 pp versus the probe. These numbers are descriptive references: their test samples, model setup and training resources have not been matched or independently verified here. Prompt examples require no parameter updates; LoRA and a linear probe involve training.

## Two-sentence takeaway

In this fixed letter-label prompt, four labelled examples raised accuracy from 25.0% to 42.4% on the same 300 news articles. Eight examples averaged 40.3%, and changing which eight examples were shown moved accuracy between 27.0% and 52.7%.

## Sources and reproducibility

Final scoring used full-prompt bfloat16 forwards on NVIDIA L4, with no prefix cache, and took 145.34 seconds for 3,900 predictions. A failed cached attempt was excluded in full after a numerical agreement check failed; it is retained in results/failed-cache-attempt/. The observed account balance delta across attempts was 0.43 CU (164.50 to 164.07, rounded to 0.01 CU); the Colab session was explicitly stopped and the final usage snapshot showed zero active assignments. See results/compute.json and README.md for execution repairs and cost measurement limits.

Public model: https://huggingface.co/Qwen/Qwen3-0.6B ; public data: https://huggingface.co/datasets/sh0416/ag_news . Frozen test texts, demonstration indices, revision, label scores and predictions are in results/. README.md specifies seeds, decision rule and reproduction commands; results/metadata.json records the execution environment. chart.png shows conditional CIs and all three draw accuracies.
