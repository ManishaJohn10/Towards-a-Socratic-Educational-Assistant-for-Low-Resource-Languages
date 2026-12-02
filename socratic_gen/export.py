#!/usr/bin/env python3
"""Split accepted conversations by seed (sub-concept) and write training files.

  python export.py --inp out/accepted.jsonl --outdir data --test-frac 0.10 --val-frac 0.05 \
       --system-prompt-file my_malayalam_socratic_prompt.txt --mix-file stage1_sample.jsonl --mix-ratio 0.15

Outputs in --outdir:
  train.jsonl / val.jsonl / test.jsonl        {"messages":[{"role":"user"|"assistant","content":...}], "meta":{...}}
  *_full.jsonl                                 the full records (with reasoning/solution) for review & analysis

Split is grouped by seed_id, so the test set contains sub-concepts the model never trained on.
Gemma has no 'system' role: the system prompt is prepended to the first user turn (use --system-role to change).
Train with loss on assistant tokens only (e.g. TRL SFTTrainer assistant_only_loss / completion-only collator).
"""
import argparse
import json
import os
import random


def to_messages(rec, system, system_role):
    msgs = []
    first = True
    for t in rec["conversation"]:
        if t["speaker"] == "student":
            text = t["text"]
            if first and system and system_role == "prepend":
                text = system.strip() + "\n\n" + text
            first = False
            msgs.append({"role": "user", "content": text})
        else:
            msgs.append({"role": "assistant", "content": t["response"]})
    if system and system_role == "system":
        msgs.insert(0, {"role": "system", "content": system.strip()})
    return msgs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--inp", required=True)
    ap.add_argument("--outdir", required=True)
    ap.add_argument("--test-frac", type=float, default=0.10)
    ap.add_argument("--val-frac", type=float, default=0.05)
    ap.add_argument("--system-prompt-file", default=None)
    ap.add_argument("--system-role", default="prepend", choices=["prepend", "system"])
    ap.add_argument("--mix-file", default=None, help="jsonl of Stage-1 data already in {'messages': [...]} format")
    ap.add_argument("--mix-ratio", type=float, default=0.15, help="Stage-1 examples added = ratio * train size")
    ap.add_argument("--seed", type=int, default=13)
    args = ap.parse_args()

    rng = random.Random(args.seed)
    recs = [json.loads(l) for l in open(args.inp, encoding="utf-8") if l.strip()]
    system = open(args.system_prompt_file, encoding="utf-8").read() if args.system_prompt_file else ""

    by_seed = {}
    for r in recs:
        by_seed.setdefault(r["seed_id"], []).append(r)
    ids = sorted(by_seed)
    rng.shuffle(ids)
    n_test = max(1, round(len(ids) * args.test_frac))
    n_val = max(1, round(len(ids) * args.val_frac))
    split_ids = {"test": ids[:n_test], "val": ids[n_test:n_test + n_val], "train": ids[n_test + n_val:]}

    os.makedirs(args.outdir, exist_ok=True)
    sizes = {}
    for name, sids in split_ids.items():
        rows = [r for s in sids for r in by_seed[s]]
        rng.shuffle(rows)
        out = []
        for r in rows:
            out.append({"messages": to_messages(r, system, args.system_role),
                        "meta": {"id": r["id"], "seed_id": r["seed_id"], "topic": r["topic"],
                                 "domain": r["domain"], "persona": r.get("persona")}})
        if name == "train" and args.mix_file:
            mix = [json.loads(l) for l in open(args.mix_file, encoding="utf-8") if l.strip()]
            k = min(len(mix), round(len(out) * args.mix_ratio))
            out += [{"messages": m["messages"], "meta": {"source": "stage1"}} for m in rng.sample(mix, k)]
            rng.shuffle(out)
        with open(os.path.join(args.outdir, f"{name}.jsonl"), "w", encoding="utf-8") as f:
            for o in out:
                f.write(json.dumps(o, ensure_ascii=False) + "\n")
        with open(os.path.join(args.outdir, f"{name}_full.jsonl"), "w", encoding="utf-8") as f:
            for r in rows:
                f.write(json.dumps(r, ensure_ascii=False) + "\n")
        sizes[name] = (len(out), len(sids))
    for k, (n, s) in sizes.items():
        print(f"{k:5s}: {n:5d} examples from {s} sub-concepts")


if __name__ == "__main__":
    main()
