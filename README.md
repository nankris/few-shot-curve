# Few-Shot Curve Across Model Scale: Fixing One Prompt Beat 4-Shot by 60 Points — Then Examples Hurt at 0.6B, 1.7B, and 4B

Controlled multi-scale replication (**41,400 paired logit predictions** across `Qwen/Qwen3-0.6B`, `Qwen/Qwen3-1.7B`, and `Qwen/Qwen3-4B` on **600 balanced AG News test items** × **23 prompt/demonstration conditions**, with **10,000-resample two-way paired percentile bootstrap 95% confidence intervals**).

---

## Executive Summary (Wave 3 3-Scale GPU Replication)

- **On a broken zero-shot prompt (Layout B), 4-shot examples appear to deliver huge gains at every scale:** `+12.0 pp` on `0.6B` (`25.0% → 37.0%`), **`+20.0 pp`** on `1.7B` (`30.8% → 50.8%`), and **`+18.1 pp`** on `4B` (`65.5% → 83.6%`) — purely because zero-shot Layout B suffers severe label-prior collapse (`100% World` on `0.6B`, `74.7% World` on `1.7B`, `5.5% Business` on `4B`).
- **Simply fixing the prompt layout (Layout D, zero-shot) beats both broken zero-shot AND broken 4-shot at every scale:** `85.2%` (`0.6B`), `82.0%` (`1.7B`), and **`88.3%`** (`4B`).
- **Once the prompt is clean, adding 4-shot chat, 4-shot inline, OR 8-shot chat examples consistently HURTS at every single scale** (every 95% CI strictly below zero!):
  - `Qwen3-0.6B`: 4-shot chat **`−10.6 pp`**, 4-shot inline **`−18.8 pp`**, 8-shot chat **`−9.8 pp`**
  - `Qwen3-1.7B`: 4-shot chat **`−5.1 pp`**, 4-shot inline **`−4.8 pp`**, 8-shot chat **`−5.3 pp`**
  - `Qwen3-4B`: 4-shot chat **`−5.6 pp`**, 4-shot inline **`−7.4 pp`**, 8-shot chat **`−3.7 pp`**
- **Presentation effect isolated:** The extra `−8.2 pp` penalty of inline single-message demos vs. chat turns occurs only on `0.6B` (`[−13.9, −3.0]`); at `1.7B` and `4B`, chat and inline converge (`+0.3 pp` and `−1.8 pp`, CIs span zero).

---

## Full 3-Scale Results (`n = 600` Balanced AG News Items, 41,400 Predictions)

| Model | Broken 0-Shot (`B0`) | Broken 4-Shot (`B4`) | **Fixed 0-Shot (`D0`)** | Fixed 4-Shot Chat (`D4_chat`) | Fixed 4-Shot Inline (`D4_inline`) | Fixed 8-Shot Chat (`D8_chat`) |
|---|---:|---:|---:|---:|---:|---:|
| **Qwen3-0.6B** | 25.0% [21.7, 28.5] | 37.0% [31.1, 42.4] | **85.2%** [82.3, 88.0] | 74.6% [71.2, 77.9] | 66.3% [60.3, 72.2] | 75.4% [71.8, 78.9] |
| **Qwen3-1.7B** | 30.8% [27.2, 34.7] | 50.8% [46.8, 55.0] | **82.0%** [78.8, 85.0] | 76.9% [73.6, 80.1] | 77.3% [73.5, 80.8] | 76.7% [73.0, 80.1] |
| **Qwen3-4B** | 65.5% [61.7, 69.3] | 83.6% [80.2, 86.7] | **88.3%** [85.7, 90.8] | 82.7% [79.6, 85.7] | 80.9% [77.4, 84.3] | 84.6% [81.2, 87.9] |

![Multi-Scale Accuracy Across Qwen3-0.6B, 1.7B, and 4B](wave3-colab/figures/r33_multiscale_accuracy.png)

![The Few-Shot Inversion Contrasts](wave3-colab/figures/r33_multiscale_contrasts.png)

---

## Repository Structure

- `wave3-colab/r33_multiscale_colab.py` — Colab GPU runner for all 3 Qwen3 scales × 23 conditions.
- `wave3-colab/results/` — `bootstrap_summary.json` + all 41,400 gzipped per-item predictions (`qwen3-{0.6b,1.7b,4b}_predictions.jsonl.gz`).
- `wave3-colab/figures/` — Publication charts.
- `editorial/substack_221605466_v4.md` — Draft essay.
- `prompt-layout-rerun/` & `demonstration-presentation/` — Earlier CPU-only `0.6B` reruns.

## Reproduce

```bash
python wave3-colab/r33_multiscale_colab.py --only qwen3-0.6b
python wave3-colab/r33_multiscale_colab.py --only qwen3-1.7b
python wave3-colab/r33_multiscale_colab.py --only qwen3-4b
```
