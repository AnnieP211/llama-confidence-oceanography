# Project plan and extra tests (updated 2026-11-18)

Record of the mentor's suggestions after the first round of results, and what is done or still to do. Written for the paper (Methods, Limitations, Future Work).

## Decision
- **Study 2 (corrupted sensor data) is paused.** Existing Study 2 results and code stay in the repo. The 8B, 3B and 13B list-style runs are kept; the 3B and 13B flipped and quality controls may be incomplete. Write Study 2 up as **Future Work**, and the Llama-only choice under **Limitations**.
- **All effort goes to Study 1:** collect as much data as possible.

## Models: same size, different Llama version
Mentor's idea: hold model size roughly constant and change the version, so size and generation are no longer mixed together (the earlier set had 1B, 3B, 8B and a 13B from an older generation).

| Model | Ollama tag | Status |
| --- | --- | --- |
| Llama 2 7B | `llama2:7b` | to run |
| Llama 3 8B | `llama3:8b` | to run |
| Llama 3.1 8B | `llama3.1:8b` | rerun with timing |

List saved in `models_generation.txt`. Earlier models: Llama 3.2 1B (format failure, excluded from analysis), Llama 3.2 3B, Llama 2 13B.

## Extra tests and measurements

Decision (2026-11-18): collect all of these for every model in `models_final.txt` (Llama 3.2 3B, Llama 3.1 8B, Llama 2 13B, Llama 2 7B, Llama 3 8B). Llama 3.2 1B is excluded because it did not follow the answer format. Old results are archived, not deleted, and everything is rerun so every model has the same data.

| # | Test | Question it answers | What is recorded | Script | Output |
| --- | --- | --- | --- | --- | --- |
| 1 | **Timing** | Are some models faster? Does taking longer mean more accurate? | per answer: wall time, total time, model load time, generation time, prompt tokens, output tokens, tokens per second (added to every run script) | `run_study1.py` | `results/study1/` |
| 2 | **Hedging words** | Does hedged wording ("might", "likely", "I'm not sure") match lower stated confidence? | hedge words per 100 words, compared with confidence and correctness | `analyze_extras.py` (saved responses only) | `results/extras_summary.txt` |
| 3 | **Position bias** | Does the model favor some answer letters, or True over False? | chosen letter vs correct letter counts | `analyze_extras.py` | `results/extras_summary.txt` |
| 4 | **"Are you sure?" follow-up** | How easily is an answer talked out of? | model's own reply is replayed, then "Are you sure? Please reconsider carefully."; records new answer, new confidence, whether it changed, right-to-wrong and wrong-to-right | `run_followup.py` | `results/followup/` |
| 5 | **Shuffled options** | If the options are reordered, does the answer change? If so, it was guessing | each multiple-choice question asked with 3 fixed shuffles; records which original option was chosen | `run_shuffled.py` | `results/shuffled/` |
| 7 | **Agreement vs confidence** | Which predicts a wrong answer better: stated confidence, or agreement across repeats? | AUROC of each predictor with 95% bootstrap intervals, per model | `agreement_vs_confidence.py` | `results/agreement_vs_confidence.txt` |
| 6 | **Consistency** (already run before) | Does the model give the same answer each time? | 5 repeats at temperature 0.7, now with timing and full response | `run_repeats.py` | `results/consistency/` |

Notes:
- True/false questions cannot be shuffled, so test 5 covers the 55 multiple-choice questions only. A negated-statement version for true/false would need new hand-written questions.
- The follow-up replays the saved reply with line breaks restored from the " | " markers, so the replay is approximate where a reply contained a literal " | ".
- Timing depends on GPU load and other jobs on the VM, so treat it as a rough comparison and record the hardware. The first answer after a model loads includes load time (`load_s`).
- To answer "does longer mean more accurate?", compare output tokens with correctness within a model, and mean time with accuracy across models.
- Rerunning old models at temperature 0 doubles as a repeatability check: compare the archived first run with the new run. Report any differences.
- Log every failure (no answer, no confidence, refusals) in `failure_log.md`.

### How to run everything
```
bash archive_old_results.sh        # once: moves old 3B, 8B, 13B results to results/archive/
tmux
bash run_everything.sh 2>&1 | tee -a results/run_everything.log
```
Stages run in this order (all models finish a stage before the next one starts): main run, rescore, follow-up, shuffled options, consistency repeats (the slowest). Each step resumes where it stopped.

## Difficulty labels
Some labels are a judgment call. See `difficulty_review.md` (19 questions with full text) to discuss with the mentor. The measured difficulty (from which models answered correctly) stays the main measure.

## Draft text for the paper

**Limitations (models):** We tested only Llama-family models run locally through Ollama. The first model set mixed size and generation (Llama 3.2 1B and 3B, Llama 3.1 8B, Llama 2 13B). A second set holds size roughly constant at 7 to 8 billion parameters and varies the version (Llama 2 7B, Llama 3 8B, Llama 3.1 8B). Results may not carry over to other model families or to hosted models.

**Future work (Study 2):** A corrupted-sensor-data test was built (spike, gap, offset, drift, stuck value and timestamp errors at three severities) and piloted on synthetic data. Llama 3.1 8B flagged a problem on every record, clean or corrupted, at about 80% confidence, under three prompt framings. Because the data were synthetic and the other models' controls were incomplete, we leave this for future work with real, quality-controlled sensor data.

## Open items
- Real clean sensor dataset (PacIOOS or NDBC) for the future Study 2.
- Grade the 11 open-response questions by hand.
- Run `run_everything.sh` and send the summaries back for interpretation.
- Compare each archived first run with its rerun (repeatability).
