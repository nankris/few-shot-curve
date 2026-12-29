"""R33 Wave 3 Multi-Scale GPU Replication: Qwen3-0.6B, Qwen3-1.7B, Qwen3-4B on all 600 AG News items.

Tests Layout B (0-shot & 4-shot), Layout D (0-shot, 4-shot chat, 4-shot inline, 8-shot chat)
using exact logits over ['A','B','C','D'] (Layout B) and [' A',' B',' C',' D'] (Layout D).
"""
import json, math, os, sys, time
from pathlib import Path
import numpy as np
import torch
from transformers import AutoTokenizer, AutoModelForCausalLM

MODELS = [
    ("qwen3-0.6b", "Qwen/Qwen3-0.6B", "c1899de289a04d12100db370d81485cdf75e47ca"),
    ("qwen3-1.7b", "Qwen/Qwen3-1.7B", None),
    ("qwen3-4b",   "Qwen/Qwen3-4B",   None),
]

LETTERS = "ABCD"
INSTRUCTIONS_B = (
    "Classify the news article. Choose exactly one label: "
    "A = World; B = Sports; C = Business; D = Science and Technology. "
    "Reply with only the label letter.\n\n"
)

def user_d(t):
    return (
        f"Article: {t}\n\nWhich topic is this article about?\n"
        "A. World\nB. Sports\nC. Business\nD. Science/Technology\n\n"
        "Answer with just the letter."
    )

def build_prompt(tok, cond, text, draws):
    if cond == "B0":
        content = INSTRUCTIONS_B + f"Article: {text}\nLabel:"
        msgs = [{"role": "user", "content": content}]
        return tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True, enable_thinking=False)
    elif cond.startswith("B4_"):
        d = int(cond.split("_")[1])
        demos = draws[d]
        content = INSTRUCTIONS_B + "".join(f"Article: {x['text']}\nLabel: {LETTERS[x['label']]}\n\n" for x in demos) + f"Article: {text}\nLabel:"
        msgs = [{"role": "user", "content": content}]
        return tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True, enable_thinking=False)
    elif cond == "D0":
        msgs = [{"role": "user", "content": user_d(text)}]
        return tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True, enable_thinking=False) + "The answer is"
    elif cond.startswith("D4_chat_"):
        d = int(cond.split("_")[2])
        demos = draws[d]
        msgs = []
        for x in demos:
            msgs.append({"role": "user", "content": user_d(x["text"])})
            msgs.append({"role": "assistant", "content": "The answer is " + LETTERS[x["label"]]})
        msgs.append({"role": "user", "content": user_d(text)})
        return tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True, enable_thinking=False) + "The answer is"
    elif cond.startswith("D4_inline_"):
        d = int(cond.split("_")[2])
        demos = draws[d]
        content = "\n\n".join([user_d(x["text"]) + "\nThe answer is " + LETTERS[x["label"]] for x in demos] + [user_d(text)])
        msgs = [{"role": "user", "content": content}]
        return tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True, enable_thinking=False) + "The answer is"
    elif cond.startswith("D8_chat_"):
        p = int(cond.split("_")[2])
        demos = draws[2 * p] + draws[2 * p + 1]
        msgs = []
        for x in demos:
            msgs.append({"role": "user", "content": user_d(x["text"])})
            msgs.append({"role": "assistant", "content": "The answer is " + LETTERS[x["label"]]})
        msgs.append({"role": "user", "content": user_d(text)})
        return tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True, enable_thinking=False) + "The answer is"
    raise ValueError(cond)

CONDITIONS = (
    ["B0"]
    + [f"B4_{i}" for i in range(6)]
    + ["D0"]
    + [f"D4_chat_{i}" for i in range(6)]
    + [f"D4_inline_{i}" for i in range(6)]
    + [f"D8_chat_{i}" for i in range(3)]
)

def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", help="Run only one model slug (e.g. qwen3-0.6b, qwen3-1.7b, qwen3-4b)")
    args = ap.parse_args()
    data = json.loads(Path("/content/r33_inputs.json").read_text())
    test = data["test"]
    draws = data["draws"]
    out_dir = Path("/content/r33_out")
    out_dir.mkdir(parents=True, exist_ok=True)
    device = "cuda"
    models_to_run = [m for m in MODELS if not args.only or m[0] == args.only]
    print(f"[R33] GPU={torch.cuda.get_device_name(0)} n_test={len(test)} n_conds={len(CONDITIONS)} models={[m[0] for m in models_to_run]}", flush=True)

    summary_path = out_dir / "summary_quick.json"
    all_summaries = json.loads(summary_path.read_text()) if summary_path.exists() else {}
    for slug, repo_id, rev in models_to_run:
        t0 = time.monotonic()
        print(f"\n=== [R33] Loading {repo_id} (rev={rev}) ===", flush=True)
        kw = {"revision": rev} if rev else {}
        tok = AutoTokenizer.from_pretrained(repo_id, **kw)
        tok.padding_side = "left"
        if tok.pad_token_id is None:
            tok.pad_token_id = tok.eos_token_id
        model = AutoModelForCausalLM.from_pretrained(
            repo_id, dtype=torch.float16, attn_implementation="sdpa", device_map="auto", **kw
        ).eval()

        lids_B = [tok.encode(v, add_special_tokens=False)[0] for v in LETTERS]
        lids_D = [tok.encode(" " + v, add_special_tokens=False)[0] for v in LETTERS]
        assert all(len(tok.encode(v, add_special_tokens=False)) == 1 for v in LETTERS)
        assert all(len(tok.encode(" " + v, add_special_tokens=False)) == 1 for v in LETTERS)

        bs = 32 if "0.6" in slug else (20 if "1.7" in slug else 10)
        pred_path = out_dir / f"{slug}_predictions.jsonl"
        cond_summary = {}

        with pred_path.open("w") as f, torch.inference_mode():
            for ci, cond in enumerate(CONDITIONS):
                c0 = time.monotonic()
                lids = lids_B if cond.startswith("B") else lids_D
                prompts = [build_prompt(tok, cond, x["text"], draws) for x in test]
                preds = []
                truths = [x["label"] for x in test]
                for b0 in range(0, len(prompts), bs):
                    batch_p = prompts[b0:b0 + bs]
                    enc = tok(batch_p, return_tensors="pt", padding=True, add_special_tokens=False).to(device)
                    out = model(**enc, use_cache=False, logits_to_keep=1)
                    lg = out.logits[:, -1, lids].float().cpu().numpy()
                    for j, row_lg in enumerate(lg):
                        idx = b0 + j
                        pr = int(np.argmax(row_lg))
                        preds.append(pr)
                        f.write(json.dumps({
                            "model": slug, "item": idx, "dataset_index": test[idx]["dataset_index"],
                            "condition": cond, "truth": truths[idx], "prediction": pr,
                            "logits": [round(float(z), 4) for z in row_lg],
                        }) + "\n")
                preds_arr = np.array(preds)
                truth_arr = np.array(truths)
                acc = float((preds_arr == truth_arr).mean() * 100.0)
                shares = [round(float((preds_arr == k).mean() * 100.0), 2) for k in range(4)]
                cond_summary[cond] = {"accuracy_pp": round(acc, 2), "class_shares_pp": shares, "n": len(test)}
                print(f"  [{slug}] ({ci+1:2d}/{len(CONDITIONS)}) {cond:12s}: acc={acc:5.2f}% shares={shares} ({time.monotonic()-c0:.1f}s)", flush=True)

        # Quick aggregate printout
        b0_acc = cond_summary["B0"]["accuracy_pp"]
        b4_mean = float(np.mean([cond_summary[f"B4_{i}"]["accuracy_pp"] for i in range(6)]))
        d0_acc = cond_summary["D0"]["accuracy_pp"]
        d4_chat_mean = float(np.mean([cond_summary[f"D4_chat_{i}"]["accuracy_pp"] for i in range(6)]))
        d4_inline_mean = float(np.mean([cond_summary[f"D4_inline_{i}"]["accuracy_pp"] for i in range(6)]))
        d8_chat_mean = float(np.mean([cond_summary[f"D8_chat_{i}"]["accuracy_pp"] for i in range(3)]))
        all_summaries[slug] = {
            "repo_id": repo_id,
            "revision": rev,
            "elapsed_s": round(time.monotonic() - t0, 1),
            "B0": b0_acc,
            "B4_mean": round(b4_mean, 2),
            "D0": d0_acc,
            "D4_chat_mean": round(d4_chat_mean, 2),
            "D4_inline_mean": round(d4_inline_mean, 2),
            "D8_chat_mean": round(d8_chat_mean, 2),
            "conditions": cond_summary,
        }
        print(
            f"=== [{slug}] DONE in {time.monotonic()-t0:.1f}s | B0={b0_acc:.2f} B4={b4_mean:.2f} "
            f"| D0={d0_acc:.2f} D4_chat={d4_chat_mean:.2f} D4_inline={d4_inline_mean:.2f} D8_chat={d8_chat_mean:.2f} ===",
            flush=True,
        )
        del model
        torch.cuda.empty_cache()

    (out_dir / "summary_quick.json").write_text(json.dumps(all_summaries, indent=2))
    print("\n[R33] ALL 3 MODELS COMPLETE!", flush=True)

if __name__ == "__main__":
    main()
