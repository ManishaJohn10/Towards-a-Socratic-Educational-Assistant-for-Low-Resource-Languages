# Malayalam Socratic dataset generator

Generates 1,000-1,500 Socratic science conversations (Classes 8-10, physics / chemistry / biology) in the same JSON schema as `science_conversations_30.json`, then filters and exports them for Stage 2 fine-tuning.

## Setup
```bash
pip install anthropic          # or: pip install openai  (for Gemini / vLLM / any OpenAI-compatible endpoint)
export ANTHROPIC_API_KEY=...   # never commit this
```

## Run (in this order)

```bash
# 0. offline plumbing test (no API, fake text)
python generate.py --provider mock --n 50 --out out/mock.jsonl

# 1. PILOT: 30 conversations, then READ them (or give them to your Malayalam reviewer)
python generate.py --model <best-model-you-have> --n 30 --route mix --out out/pilot.jsonl
python validate.py --inp out/pilot.jsonl --accepted out/pilot_ok.jsonl --rejected out/pilot_bad.jsonl --judge --model <model>

# 2. FULL RUN: ~2,200 raw -> ~1,500 after filtering. Resumable: re-run the same command if it stops.
python generate.py --model <model> --n 2200 --route mix --ml-frac 0.3 --concurrency 8 --out out/raw.jsonl
python validate.py --inp out/raw.jsonl --accepted out/accepted.jsonl --rejected out/rejected.jsonl --judge --model <model>

# 3. HUMAN REVIEW (see below), then export
python export.py --inp out/accepted.jsonl --outdir data \
    --system-prompt-file your_malayalam_socratic_prompt.txt \
    --mix-file stage1_sample.jsonl --mix-ratio 0.15
```

## What each script does
| File | Purpose |
|---|---|
| `topics.py` | 45 topics x 3 sub-concepts = 135 seeds, each with a common student misconception. Add more rows to add diversity. |
| `prompts.py` | Tutor rules, 7 student personas (with weights), 2 gold examples (EN + ML), translation prompt + glossary, judge prompt. **Edit here to change behaviour.** |
| `generate.py` | Builds N jobs (seed x persona x problem style), calls the LLM, writes JSONL. Routes: `en`, `ml` (direct Malayalam), `en2ml` (English -> LLM translation), `mix` (default: 30% direct Malayalam, 70% translated). |
| `validate.py` | Hard rules, near-duplicate removal, optional LLM judge. Prints reject reasons and a persona mix. |
| `export.py` | Splits **by sub-concept** (test = unseen sub-concepts), converts to chat `messages`, mixes in Stage 1 data. |

## Filters (all rejections)
- Not exactly one `?` in a non-closing tutor turn (your 30 samples: 18 turns had two)
- Tutor turn > 45 words (English) / 35 words (Malayalam) (your 30 samples: 15 of 205 were longer)
- Stock closing asking for "another problem" (your 30 samples: 14 of 30)
- Wrong structure: must start with student, alternate, end with tutor `Closing`; valid states
- Malayalam script ratio too low (English words left in); near-duplicate conversations
- Judge: answer revealed early, science error, not Socratic. Soft flags (low Malayalam naturalness, persona not followed, key answer text appears in a hint) go to human review instead of rejecting.

Running the filters on your original 30 samples: **9 of 30 pass**. That is why the generator enforces these rules in the prompt as well.

## Student personas (shares of the dataset)
35% misconception then corrects | 20% stuck | 15% shallow-correct | 10% persistent misconception | 10% "just tell me the answer" | 5% off-topic | 5% correct immediately (short).

## Human review (do not skip)
1. A native speaker who knows the science reads **all of the first 100** accepted conversations. Note recurring problems and put them into `prompts.py` (rules / glossary), then regenerate.
2. After that, review a random 10-15% plus everything with `flags`.
3. Check: science correct? natural Malayalam? tutor never gives the answer early?

## Important notes
- **The `mock` provider only tests the plumbing.** It produces fake text. All real data comes from a real model.
- Generation is written for `--provider anthropic` and `openai`; both are untested here because no API key was available in my workspace. Run the 30-conversation pilot first and fix anything surprising before the full run.
- `reasoning` and `solution` are written in English even for Malayalam conversations (cheaper, and the 4B model doesn't need them). `export.py` trains only on the student/tutor text.
- The Malayalam gold example was written by an AI and has not been reviewed by a native speaker. Have your reviewer correct it before the full run, since every conversation imitates it.
- Malayalam text uses many tokens, so direct-Malayalam generation costs noticeably more output than English. Check usage on the pilot before scaling.
- To use IndicTrans2 instead of an LLM for translation, replace the `en2ml` block in `generate.py::run_job`; keep the glossary check.
