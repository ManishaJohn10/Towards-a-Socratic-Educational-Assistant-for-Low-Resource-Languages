#!/usr/bin/env python3
"""Generate Socratic science conversations.

Routes
  en     English only
  ml     direct Malayalam generation (Route B)
  en2ml  English generation, then LLM translation to Malayalam (Route A)
  mix    per-job split: --ml-frac direct Malayalam, rest en2ml   (recommended)

Examples
  python generate.py --provider mock --n 20 --route mix --out out/raw.jsonl          # offline plumbing test
  python generate.py --provider anthropic --model <model> --n 30 --route mix --out out/pilot.jsonl   # pilot
  python generate.py --provider anthropic --model <model> --n 2200 --route mix --concurrency 8 --out out/raw.jsonl

The script is RESUMABLE: re-run the same command and finished ids are skipped.
"""
import argparse
import asyncio
import json
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from llm import LLM  # noqa: E402
import prompts as P  # noqa: E402
from topics import seeds  # noqa: E402


def build_jobs(n, route, ml_frac, rng_seed):
    rng = random.Random(rng_seed)
    sd = seeds()
    names = list(P.PERSONAS)
    weights = [P.PERSONAS[k][0] for k in names]
    # quota-based persona list so the distribution matches the weights exactly
    total = sum(weights)
    plist = []
    for k, w in zip(names, weights):
        plist += [k] * round(n * w / total)
    while len(plist) < n:
        plist.append(rng.choices(names, weights)[0])
    plist = plist[:n]
    rng.shuffle(plist)
    order = list(range(len(sd)))
    jobs = []
    for i in range(n):
        if i % len(sd) == 0:
            rng.shuffle(order)
        s = sd[order[i % len(sd)]]
        r = route
        if route == "mix":
            r = "ml" if rng.random() < ml_frac else "en2ml"
        jobs.append({
            **s,
            "id": f"SOC-{i + 1:05d}",
            "route": r,
            "persona": plist[i],
            "twist": rng.choice(P.PROBLEM_TWISTS),
            "variety": f"{rng.randint(1000, 9999)}-{rng.choice(['alpha', 'river', 'lamp', 'banana', 'train', 'monsoon', 'kite', 'well'])}",
            "n_tutor_min": rng.choice([4, 5]),
            "n_tutor_max": rng.choice([6, 7]),
        })
    return jobs


async def run_job(llm, job, args):
    gen_route = "ml" if job["route"] == "ml" else "en"
    max_words = args.max_words_ml if gen_route == "ml" else args.max_words_en
    system, user = P.build_generation_prompt(job, gen_route, max_words)
    d = await llm.complete_json(system, user)
    rec = {
        "id": job["id"], "seed_id": job["seed_id"], "domain": job["domain"], "topic": job["topic"],
        "class_level": job["class_level"], "sub_concept": job["sub_concept"],
        "persona": job["persona"], "route": job["route"],
        "language": "ml" if job["route"] in ("ml", "en2ml") else "en",
        "problem": d["problem"], "solution": d.get("solution", ""), "key_answer": d.get("key_answer", ""),
        "conversation": d["conversation"],
    }
    if job["route"] == "en2ml":
        rec["source_en"] = {"problem": d["problem"], "conversation": d["conversation"]}
        tsys = P.TRANSLATE_SYSTEM.format(glossary=P.GLOSSARY)
        tuser = json.dumps({"problem": d["problem"], "solution": d.get("solution", ""),
                            "key_answer": d.get("key_answer", ""), "conversation": d["conversation"]},
                           ensure_ascii=False)
        td = await llm.complete_json(tsys, tuser, temperature=0.3)
        rec["problem"], rec["conversation"] = td["problem"], td["conversation"]
    return rec


async def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--provider", default="anthropic", choices=["anthropic", "openai", "mock"])
    ap.add_argument("--model", default="claude-sonnet-5-5")
    ap.add_argument("--base-url", default=None, help="for OpenAI-compatible endpoints")
    ap.add_argument("--n", type=int, default=30)
    ap.add_argument("--route", default="mix", choices=["en", "ml", "en2ml", "mix"])
    ap.add_argument("--ml-frac", type=float, default=0.3, help="share of direct-Malayalam jobs when --route mix")
    ap.add_argument("--concurrency", type=int, default=6)
    ap.add_argument("--max-words-en", type=int, default=45)
    ap.add_argument("--max-words-ml", type=int, default=35)
    ap.add_argument("--rng-seed", type=int, default=7)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    done = set()
    if os.path.exists(args.out):
        with open(args.out, encoding="utf-8") as f:
            done = {json.loads(l)["id"] for l in f if l.strip()}
    jobs = [j for j in build_jobs(args.n, args.route, args.ml_frac, args.rng_seed) if j["id"] not in done]
    print(f"{len(done)} already done, {len(jobs)} to generate", flush=True)

    llm = LLM(args.provider, args.model, base_url=args.base_url)
    sem, lock = asyncio.Semaphore(args.concurrency), asyncio.Lock()
    err_path = args.out + ".errors"
    counter = {"ok": 0, "err": 0}

    async def worker(job):
        async with sem:
            try:
                rec = await run_job(llm, job, args)
                line = json.dumps(rec, ensure_ascii=False)
                path, key = args.out, "ok"
            except Exception as e:
                line = json.dumps({"id": job["id"], "error": str(e)[:300]}, ensure_ascii=False)
                path, key = err_path, "err"
            async with lock:
                with open(path, "a", encoding="utf-8") as f:
                    f.write(line + "\n")
                counter[key] += 1
                if (counter["ok"] + counter["err"]) % 10 == 0:
                    print(f"  ok={counter['ok']} err={counter['err']}", flush=True)

    await asyncio.gather(*(worker(j) for j in jobs))
    print(f"finished: ok={counter['ok']} err={counter['err']} -> {args.out}")


if __name__ == "__main__":
    asyncio.run(main())
