# Do LLMs know when not to trust themselves or ocean data?

SCIPE research project (UH Manoa). Two studies on how well LLM stated confidence matches reality.

- **Study 1 (calibration):** 98 oceanography questions (multiple choice, true/false, open response) written only from six source papers. Each model gives an answer plus a confidence %. We compare confidence with accuracy.
- **Study 2 (data quality):** ocean sensor records (temperature, salinity) that are either clean or deliberately corrupted (spike, gap, offset, drift, stuck value, timestamp error, each at subtle, moderate and obvious severity). Does the model notice, and does confidence drop when data is bad?
- **Empirical difficulty:** instead of trusting our own easy/medium/hard labels, we run several model sizes and measure which questions small models get right (easy) and which none do (hard).

Sources: Roquet et al. 2015; Pawlowicz et al. 2002; Gray & Kingsford 2003; Mulet et al. 2012; Wunsch 2024; Stramma et al. 2008.

## Repository layout
```
data/study1/ocean_question_bank.csv           questions + answer key (do NOT show the key to a model)
data/study1/ocean_questions_for_ai_no_answers.csv   id + full_prompt only, for other AI platforms
data/study2/study2_prompts.csv, study2_key.csv      Study 2 prompts and key
src/            all code (Python 3, standard library only)
results/        outputs, one CSV + one .meta.json per model per study
models.txt      models to test, smallest to largest
run_all.sh      runs Study 1 for every model, then computes difficulty
```

## Reproduce Study 1
Requirements: Linux machine with an NVIDIA GPU, [Ollama](https://ollama.com), Python 3.9+. No pip packages needed.
```bash
git clone <this repo> && cd ocean-llm-calibration
ollama --version                    # record this; also saved automatically in each .meta.json
tmux                                # so a dropped SSH connection does not stop the run
bash run_all.sh                     # pulls each model in models.txt, runs all questions, summarizes
```
Single model:
```bash
python3 src/run_study1.py --model llama3.1:8b --limit 10   # pilot
python3 src/run_study1.py --model llama3.1:8b              # full run (resumes if interrupted)
python3 src/summarize.py results/study1/llama3.1_8b.csv
```

## Reproduce Study 2
```bash
python3 src/build_study2.py          # regenerate synthetic prompts (seed 11)
python3 src/build_study2.py --real my_clean_data.csv --time-col time --temp-col temp --sal-col sal   # add real data
python3 src/run_study2.py --model llama3.1:8b
python3 src/run_study2.py --model llama3.1:8b --summary
```
Synthetic data are generated from chosen ranges (surface temperature 24-27 C, salinity 34.6-35.2 PSU, daily cycle plus noise); they are not fitted to a real instrument.

## Empirical difficulty
```bash
python3 src/difficulty.py            # writes results/difficulty.csv
```
Per question: how many models answered correctly and the smallest model that did. Tiers: easy = smallest model right and at least 80% of models right; hard = at most one model right and the smallest wrong; medium = otherwise. Questions **every** model gets wrong are flagged `check_key`: they may be very hard or the answer key may be wrong, so verify them against the papers by hand.

## What makes runs repeatable
- Fixed settings for every model: temperature 0, seed 42, max 800 output tokens (`src/common.py`).
- Fixed question order (random shuffle with seed 1), same prompts word for word.
- Each run writes `.meta.json` with model name and details, Ollama version, settings, SHA-256 of the input files, git commit, and start time.
- Runs resume safely; results append one row per question with the full raw response.
- Caveat: GPU floating point can still cause tiny differences between hardware or Ollama versions, so keep the versions in the metadata.

## Scoring rules
- Multiple choice and true/false are scored automatically. Open-response answers are graded by hand against the key points in the bank.
- A response without a parseable `Answer:` and `Confidence: X%` line is counted as unparseable and reported, not guessed.
- Author difficulty labels (`difficulty_author`) were assigned by the question writer and are not validated.

## Known limitations
- 98 questions is small. Per-topic results are noisy.
- Chance level is 50% for true/false and 25% for multiple choice.
- Do not commit VM usernames, IP addresses or passwords.
