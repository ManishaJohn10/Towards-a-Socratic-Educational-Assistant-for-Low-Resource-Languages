# Towards a Socratic Educational Assistant for Low-Resource Languages
 
B.Tech project, Department of Computer Science and Engineering, National Institute of Technology Calicut (2026-27).
 
**Authors:** Vaishnavi Vengayil Madathil (B230603CS), Manisha John Varghese (B230053CS), Sivaprabha (B230569CS)
**Guide:** Dr. Anu Mary Chacko
 
## About
 
Most AI tutors work in English, run on cloud servers and tend to give answers directly. This project fine-tunes **Gemma 3 4B** with QLoRA into an **offline Malayalam Socratic science tutor** for Classes 8 to 10, one that guides students with questions instead of stating answers.
 
The work is split into three separately tested steps:
 
| Step | What | Status |
|---|---|---|
| 1 | Teach Malayalam: QLoRA on 80,000 Malayalam instruction pairs (model M1, checkpoint 19,000) | Done and benchmarked |
| 2 | Teach the Socratic style: fine-tune M1 on a purpose-built Malayalam Socratic dataset (model M2) | Dataset pipeline built and piloted (26 conversations); **training not yet done** |
| 3 | Built-in teaching prompt with modifiers, then compress the model for low-end devices | Prompting feature built; compression pending |
 
**No Stage 2 results exist yet.** The central claim, that the model can be taught to ask guiding questions in Malayalam, is not yet tested.
 
## Key results so far (Stage 1)
 
On 45 Malayalam science questions (Classes 8 to 10):
 
| Model | Malayalam script ratio | Avg. length (chars) |
|---|---|---|
| **Ours (Stage 1)** | **0.994** | 214 |
| Base Gemma-3-4B | 0.617 | 628 |
| Navarasa 2.0 (2B) | 0.984 | 231 |
| Sarvam-1 (2B) | 0.982 | 590 |
 
On 45 prompts the automatic metrics cannot separate our model from the Indic baselines. A manual reading of five physics answers found clean, on-topic Malayalam that was not always correct. See the project report for the full discussion and limitations.
 
## Repository contents
 
| Path | Purpose |
|---|---|
| `Mal_Tutor.ipynb` | Stage 1 QLoRA training (steps 0 to 19,000), checkpointing and resuming |
| `Malayalam_Stage1_Benchmark.ipynb` | Four-model benchmark on 45 questions; automatic metrics and figures |
| `Prompting_Feature_Demo.ipynb` | Base prompt, six modifiers, free text, multi-turn `Tutor` class, measured modifier test |
| `socratic_gen/` | Socratic dataset generator: topic bank, prompts, generator, validator, exporter, LLM wrapper |
| `data/` | The 26-conversation Malayalam pilot (`socratic_pilot_26.json`) |
| `out/` | Pilot outputs from the validator (accepted and rejected conversations) |
 
### Socratic dataset pipeline (`socratic_gen/`)
 
45 topics and 135 sub-concepts (Classes 8 to 10), seven student behaviours with fixed target shares, tutor rules (one question per turn, at most 35 Malayalam words, never give the answer early), automatic filters, an optional AI judge and human review. See `socratic_gen/README.md` for the full command sequence.
 
The 26-conversation pilot used the topic bank, prompts and validator. `generate.py` and `export.py` are written for the full run but **have not yet been run on real data**.
 
## Environment
 
All experiments ran on the free Google Colab tier.
 
| Component | Version |
|---|---|
| GPU | Tesla T4 (14.6 GB) |
| Unsloth | 2026.10.8 |
| Transformers | 5.17.0 |
| TRL | 1.15.0 |
| Base model | `unsloth/gemma-3-4b-it` (4-bit) |
| Dataset | `vrashitsura/malayalam_dataset` (80,000 train / 20,000 test) |
 
Gemma 3 does not run in float16 on the T4, so training and inference use float32.
 
## How to reproduce
 
**Stage 1 training** (`Mal_Tutor.ipynb`)
1. Open the notebook in Google Colab with a T4 GPU and mount Google Drive.
2. Install `unsloth`, `trl`, `datasets`, `peft`.
3. Attach LoRA (r=16, alpha=16, dropout 0, seed 3407) to the attention and MLP projections.
4. Train with batch 2 x 4 accumulation, AdamW 8-bit, learning rate 2e-4 (2e-5 from step 9,000), saving a checkpoint every 500 to 1,000 steps.
5. To resume, check that `trainer_state.json` reports the expected step and that the optimiser and scheduler files exist, then call `trainer.train(resume_from_checkpoint=...)`.
**Benchmark** (`Malayalam_Stage1_Benchmark.ipynb`)
Set `ADAPTER_PATH` to your checkpoint 19,000 folder and run the cells in order. Every model gets the same questions and decoding: greedy search, repetition penalty 1.1, 200 new tokens.
 
**Prompting demo** (`Prompting_Feature_Demo.ipynb`)
Set `ADAPTER_PATH` to checkpoint 19,000 and run the cells in order.
 
**Socratic pipeline** (`socratic_gen/`)
```bash
pip install anthropic            # or: pip install openai
export ANTHROPIC_API_KEY=...     # never commit API keys
cd socratic_gen
python generate.py --provider mock --n 50 --out out/mock.jsonl     # plumbing test, fake text
python validate.py --inp ../data/socratic_pilot_26.json \
    --accepted out/pilot_ok.jsonl --rejected out/pilot_bad.jsonl
```
 
Paths in the notebooks point to the authors' Google Drive folders. Edit `ADAPTER_PATH` and the output paths before running.
 
## Model checkpoint
 
Stage 1 adapter (checkpoint 19,000): *link to be added*
 
## Notes and limitations
 
- The benchmark rests on 45 questions and a five-answer manual reading.
- The 26 pilot conversations were written by prompting Claude directly, and the team review of them was done by the authors, so it is not independent.
- The AI judge is weaker in Malayalam and is used only as a first filter.
- Before training on model-generated data, the terms of use of the generating model must be checked.
- Gemma 3, Navarasa 2.0 and Sarvam-1 follow their own model licences. The Stage 1 dataset follows its Hugging Face dataset card.
- Never commit API keys or Hugging Face tokens.
## Planned work (Semester Eight)
 
Scale the dataset to 1,000 to 1,500 conversations with independent review, train M2 from checkpoint 19,000, re-run the benchmark and a Malayalam PIQA-style reasoning test on base, M1 and M2, complete the measured prompting test, and compress the model for low-memory devices.
 
## References
 
Gemma 3 (Gemma Team, 2025); LoRA (Hu et al., 2022); QLoRA (Dettmers et al., 2023); Unsloth; Navarasa 2.0; Sarvam-1. Full list in the project report.
 
