#!/usr/bin/env python3
"""Filter raw conversations: hard rules -> near-duplicate removal -> optional LLM judge.

  python validate.py --inp out/raw.jsonl --accepted out/accepted.jsonl --rejected out/rejected.jsonl
  python validate.py --inp out/raw.jsonl --accepted out/accepted.jsonl --rejected out/rejected.jsonl \
        --judge --provider anthropic --model <model>

Also works on your original 30-sample file (a JSON list): use --lang en.
Output records get "flags": soft warnings for human review (not rejections).
"""
import argparse
import asyncio
import collections
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

ML = re.compile(r"[ഀ-ൿ]")
LATIN = re.compile(r"[A-Za-z]")
STATES = {"Diagnosis", "Support", "Synthesis", "Closing"}
STOCK_CLOSING = re.compile(r"another (one|problem|question)|അടുത്ത (ചോദ്യം|പ്രശ്നം)|മറ്റൊന്ന് (ചെയ്യാം|ശ്രമിക്കാം)", re.I)


def script_ratio(s):
    m, l = len(ML.findall(s)), len(LATIN.findall(s))
    return m / (m + l) if (m + l) else 1.0


def norm_conv(rec):
    """Accept the original format (speaker/text/response) as-is; returns list of turns."""
    return rec["conversation"]


def check_rules(rec, lang, max_words):
    rej, flags = [], []
    conv = norm_conv(rec)
    if not conv or conv[0].get("speaker") != "student":
        rej.append("must start with student")
    for i, t in enumerate(conv):
        if t.get("turn") != i + 1:
            rej.append("turn numbering"); break
    for i, t in enumerate(conv):
        exp = "student" if i % 2 == 0 else "tutor"
        if t.get("speaker") != exp:
            rej.append("speaker alternation"); break
    tut = [t for t in conv if t.get("speaker") == "tutor"]
    if not (2 <= len(tut) <= 10):
        rej.append(f"tutor turns={len(tut)}")
    if not tut or tut[-1].get("state") != "Closing" or conv[-1].get("speaker") != "tutor":
        rej.append("must end with tutor Closing")
    for t in tut[:-1]:
        if t.get("state") == "Closing":
            rej.append("Closing before end")
    if tut and tut[0].get("state") != "Diagnosis" and len(tut) > 1:
        flags.append("first tutor state not Diagnosis")
    for t in tut:
        if t.get("state") not in STATES:
            rej.append(f"bad state {t.get('state')}"); break

    key = (rec.get("key_answer") or "").strip().lower()
    for t in tut:
        r = t.get("response", "")
        w = len(r.split())
        q = r.count("?")
        st = t.get("state")
        if not r.strip():
            rej.append("empty tutor turn"); continue
        if st != "Closing":
            if q != 1:
                rej.append(f"tutor turn {t['turn']} has {q} '?'")
            if w > max_words:
                rej.append(f"tutor turn {t['turn']} {w}>{max_words} words")
            if len(key) >= 4 and key in r.lower() and st in ("Diagnosis", "Support"):
                flags.append(f"key answer text appears in turn {t['turn']} (possible leak)")
        else:
            if w > max_words * 1.6:
                rej.append("closing too long")
            if STOCK_CLOSING.search(r):
                rej.append("stock closing (asks for another problem)")
        if lang == "ml":
            if script_ratio(r) < 0.8 and w >= 4:
                rej.append(f"tutor turn {t['turn']} low Malayalam ratio {script_ratio(r):.2f}")
    if lang == "ml":
        for t in conv:
            if t.get("speaker") == "student" and script_ratio(t.get("text", "")) < 0.6:
                rej.append(f"student turn {t['turn']} low Malayalam ratio"); break
        if script_ratio(rec.get("problem", "")) < 0.7:
            rej.append("problem not Malayalam")
    stu_words = sum(len(t.get("text", "").split()) for t in conv if t.get("speaker") == "student")
    if stu_words < 8:
        rej.append("student turns too short")
    return rej, flags


def shingles(s, k=4):
    s = re.sub(r"\s+", " ", s)
    return {s[i:i + k] for i in range(max(1, len(s) - k + 1))}


def dedup(recs, thr=0.6):
    """Drop near-duplicates by char-shingle Jaccard on problem + first student turn."""
    kept, sigs, dropped = [], [], []
    for r in recs:
        sig = shingles(r.get("problem", "") + " " + r["conversation"][0].get("text", ""))
        dup = False
        for s2 in sigs:
            if len(sig & s2) / max(1, len(sig | s2)) >= thr:
                dup = True; break
        if dup:
            dropped.append(r)
        else:
            kept.append(r); sigs.append(sig)
    return kept, dropped


async def judge_all(recs, args):
    from llm import LLM
    import prompts as P
    llm = LLM(args.provider, args.model)
    sem = asyncio.Semaphore(args.concurrency)

    async def one(r):
        async with sem:
            tr = "\n".join(
                f"[{t['turn']}] STUDENT: {t['text']}" if t["speaker"] == "student"
                else f"[{t['turn']}] TUTOR ({t['state']}): {t['response']}" for t in r["conversation"])
            user = (f"PROBLEM: {r['problem']}\nHIDDEN SOLUTION: {r.get('solution', '')}\n"
                    f"KEY ANSWER: {r.get('key_answer', '')}\nPERSONA: {r.get('persona', '')}\n\nCONVERSATION:\n{tr}")
            try:
                r["judge"] = await llm.complete_json(P.JUDGE_SYSTEM, user, temperature=0.0)
            except Exception as e:
                r["judge"] = {"error": str(e)[:200]}
    await asyncio.gather(*(one(r) for r in recs))


def judge_verdict(j, min_ml):
    if "error" in j:
        return [], ["judge failed - review manually"]
    rej, flags = [], []
    if j.get("answer_revealed_early"):
        rej.append("judge: answer revealed early")
    if j.get("science_error"):
        rej.append("judge: science error - " + j.get("science_error_note", ""))
    if j.get("socratic_quality", 5) <= 2:
        rej.append("judge: not Socratic")
    if j.get("malayalam_naturalness", 5) < min_ml:
        flags.append(f"judge: Malayalam naturalness {j.get('malayalam_naturalness')} (human check)")
    if not j.get("persona_followed", True):
        flags.append("judge: persona not followed")
    return rej, flags


def load(path):
    txt = open(path, encoding="utf-8").read().strip()
    if txt.startswith("["):
        return json.loads(txt)
    return [json.loads(l) for l in txt.splitlines() if l.strip()]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--inp", required=True)
    ap.add_argument("--accepted", required=True)
    ap.add_argument("--rejected", required=True)
    ap.add_argument("--lang", default=None, help="force en|ml (default: from record, else ml)")
    ap.add_argument("--max-words-en", type=int, default=45)
    ap.add_argument("--max-words-ml", type=int, default=35)
    ap.add_argument("--judge", action="store_true")
    ap.add_argument("--provider", default="anthropic")
    ap.add_argument("--model", default="claude-sonnet-5-5")
    ap.add_argument("--concurrency", type=int, default=6)
    ap.add_argument("--min-ml-naturalness", type=int, default=4)
    args = ap.parse_args()

    recs = [r for r in load(args.inp) if "conversation" in r]
    passed, rejected = [], []
    reasons = collections.Counter()
    for r in recs:
        lang = args.lang or r.get("language", "ml")
        rej, flags = check_rules(r, lang, args.max_words_ml if lang == "ml" else args.max_words_en)
        r["flags"] = flags
        if rej:
            r["reject_reasons"] = rej
            rejected.append(r)
            for x in rej:
                reasons[re.sub(r"\d+", "N", x)] += 1
        else:
            passed.append(r)
    passed, dups = dedup(passed)
    for r in dups:
        r["reject_reasons"] = ["near-duplicate"]; reasons["near-duplicate"] += 1
    rejected += dups

    if args.judge and passed:
        asyncio.run(judge_all(passed, args))
        keep = []
        for r in passed:
            rej, fl = judge_verdict(r["judge"], args.min_ml_naturalness)
            r["flags"] += fl
            if rej:
                r["reject_reasons"] = rej; rejected.append(r)
                for x in rej:
                    reasons[x.split(" - ")[0]] += 1
            else:
                keep.append(r)
        passed = keep

    for path, data in ((args.accepted, passed), (args.rejected, rejected)):
        os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            for r in data:
                f.write(json.dumps(r, ensure_ascii=False) + "\n")

    n = len(recs)
    print(f"input {n} | accepted {len(passed)} | rejected {len(rejected)}")
    print("top reject reasons:")
    for k, v in reasons.most_common(12):
        print(f"  {v:4d}  {k}")
    closings = collections.Counter(
        [r["conversation"][-1].get("response", "")[:40] for r in passed])
    if passed:
        print(f"distinct closings (first 40 chars): {len(closings)} of {len(passed)}")
    flagged = sum(1 for r in passed if r["flags"])
    print(f"accepted with soft flags (send to human review first): {flagged}")
    per = collections.Counter(r.get("persona", "?") for r in passed)
    print("persona mix:", dict(per))


if __name__ == "__main__":
    main()
