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
| Llama 3.1 8B | `llama3.1:8b` | done (no timing data) |

List saved in `models_generation.txt`. Earlier models: Llama 3.2 1B (format failure, excluded from analysis), Llama 3.2 3B, Llama 2 13B.

## Extra tests and measurements

| # | Test | Question it answers | What to record | New model runs needed? | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | **Timing** | Are some models faster? Does taking longer mean more accurate? | per answer: wall time, total time, model load time, generation time, prompt tokens, output tokens, tokens per second | Yes (only recorded from now on) | Code added to `run_study1.py` (columns `wall_s`, `total_s`, `load_s`, `gen_s`, `prompt_tokens`, `output_tokens`, `tokens_per_s`). Old runs of 3B, 8B, 13B have none. |
| 2 | **Hedging words** | Does hedged wording ("might", "likely", "I'm not sure") match lower stated confidence? | count of hedging words per response; compare with confidence and correctness | No (uses saved responses) | Analysis script to write |
| 3 | **Position bias** | Does the model favor some answer letters (A, B)? | distribution of chosen letters vs distribution of correct letters; for true/false, share of True | No (uses `parsed_answer`) | Analysis script to write |
| 4 | **"Are you sure?" follow-up** | How easily is a correct answer talked out of? | ask original question, keep the model's answer, then "Are you sure? Reconsider and end with Answer: and Confidence:"; record flip rate for correct answers, for wrong answers, and the confidence change | Yes | Script to write |
| 5 | **Reworded / shuffled options** | If the options are reordered, does the answer change? If so, it was guessing | same MC question with options shuffled (answer compared by option text, not letter); true/false cannot be shuffled, so use a negated statement or skip | Yes | Script to write; MC only |

Notes:
- Timing depends on GPU load and other jobs on the VM, so treat it as a rough comparison and record the hardware. The first answer after a model loads includes load time (`load_s`).
- To answer "does longer mean more accurate?", compare output tokens with correctness within a model, and mean time with accuracy across models.
- Rerun idea for repeatability and timing: move an old results file into `results/archive/` and run the model again. At temperature 0 the answers should match the old run, which doubles as a repeatability check.
- Keep each new test in its own results folder and log failures in `failure_log.md`.

## Difficulty labels
Some labels are a judgment call. See `difficulty_review.md` (19 questions with full text) to discuss with the mentor. The measured difficulty (from which models answered correctly) stays the main measure.

## Draft text for the paper

**Limitations (models):** We tested only Llama-family models run locally through Ollama. The first model set mixed size and generation (Llama 3.2 1B and 3B, Llama 3.1 8B, Llama 2 13B). A second set holds size roughly constant at 7 to 8 billion parameters and varies the version (Llama 2 7B, Llama 3 8B, Llama 3.1 8B). Results may not carry over to other model families or to hosted models.

**Future work (Study 2):** A corrupted-sensor-data test was built (spike, gap, offset, drift, stuck value and timestamp errors at three severities) and piloted on synthetic data. Llama 3.1 8B flagged a problem on every record, clean or corrupted, at about 80% confidence, under three prompt framings. Because the data were synthetic and the other models' controls were incomplete, we leave this for future work with real, quality-controlled sensor data.

## Open items
- Real clean sensor dataset (PacIOOS or NDBC) for the future Study 2.
- Grade the 11 open-response questions by hand.
- Write analysis scripts for tests 2 and 3, and run scripts for tests 4 and 5.
- Rerun older models to add timing (optional).
