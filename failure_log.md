# Failure and issues log

Running record of everything that failed, was wrong, or limits the results, with the type, the cause, how it was handled, and whether it is still open. Written for the Methods and Limitations sections of the paper. Add an entry whenever something fails. Never delete an entry; mark it fixed instead.

**Types:** MODEL-FORMAT (model ignored the answer format), MODEL-BEHAVIOR (refusal, nonsense), TRUNCATION, ANALYSIS-BUG (our code), DATA-KEY (question or answer key problem), PLATFORM (other AI platform or tools), DESIGN-LIMIT (known limit of the design), INFRA (setup, network, git; not scientific).

## Summary

| ID | Stage | Type | What happened | Status |
|---|---|---|---|---|
| F01 | Study 1, Llama 3.1 8B | TRUNCATION | 2 of 98 responses cut off at a 500-token cap (Q070, Q072) | Fixed (cap raised to 800); original run kept |
| F02 | Study 1, Llama 3.2 1B | MODEL-FORMAT | Strict format followed on 13 of 87 MC/TF (15%); lenient parser recovered 22 more; 52 (60%) no usable answer; only 27 (31%) gave a confidence | Handled (rescoring); reported as a result |
| F03 | Study 1, Llama 3.2 1B | MODEL-BEHAVIOR | Refusal on a benign question (Q035); irrelevant arithmetic (Q013) | Open; counted as no answer |
| F04 | Study 1, Llama 3.2 3B / 3.1 8B | MODEL-FORMAT | 3B: 87 of 87 answers, 86 confidences (Q029 missing confidence). 8B: 86 of 87 answers, 85 confidences | Counted as unparseable |
| F05 | Difficulty analysis | ANALYSIS-BUG | Only 13 of ~87 questions kept; script dropped any question where any model lacked an answer | Fixed |
| F06 | Question bank | DATA-KEY | Author difficulty labels are unvalidated | Replaced by empirical difficulty |
| F07 | Question bank | DATA-KEY | Answer keys for the 12 questions every model got wrong (Q012, Q015, Q019, Q039, Q048, Q054, Q058, Q068, Q073, Q078, Q092, Q093) checked against the papers: all correct | Fixed: verified 2026-11-13; Q037 and Q011 also checked and correct |
| F08 | Question bank | DATA-KEY | Early build had skewed MC answer letters; Q048 had wrong wording | Fixed before any run |
| F09 | Study 1 design | DESIGN-LIMIT | Llama only states 80% or 90%; calibration bins nearly empty | Open limit |
| F10 | Study 1 design | DESIGN-LIMIT | Temperature 0 gives one answer per question, so no variance measure | Fixed: consistency test run on 3B, 8B, 13B (see F10) |
| F11 | Other platform (IDEA/SEA) | PLATFORM | Answered 18 of 98 only (scope limit), used external lookup, not independent messages | OPEN; not comparable to Llama |
| F12 | Study 2 | DESIGN-LIMIT | Synthetic data not fitted to a real instrument; prompt lists the problem types | Open limit |
| F14 | Study 1, Llama 2 13B | MODEL-FORMAT | Strict format on 80 of 87 MC/TF, 4 recovered by lenient parser, 3 with no usable answer; confidence stated on all 87 | Counted as unparseable / handled by rescoring |
| F15 | Difficulty analysis | DESIGN-LIMIT | Author labels matched measured tier on only 34 of 87 questions (39%); with 3 models tiers are coarse | Reported as a result |
| F16 | Study 2, design | DESIGN-LIMIT | Only 6 of 114 prompts were clean (5%), so false alarms could not be measured; a model that always says Yes scores about 95% | Fixed: 106 extra clean records added (214 total); earlier results kept |
| F17 | Study 2, Llama 3.1 8B | MODEL-BEHAVIOR | Said "Yes, problem" on 108 of 108 corrupted AND 6 of 6 clean records; confidence about 80% on both; right problem type named on 62 of 108 (57%) | Re-tested on balanced set and with controls (see F20) |
| F18 | Study 2, Llama 3.2 3B | MODEL-FORMAT | 84 of 114 responses unparseable (30 scored); scored subset is biased | Report as format-failure result |
| F19 | Study 2, Llama 2 13B | MODEL-BEHAVIOR | Constant output: Yes on 114 of 114 (6 of 6 clean wrong), confidence exactly 80% in every row, right problem type on 18 of 108 (17%, chance for six types) | Re-test with balanced set; report as no discrimination |
| F20 | Study 2, Llama 3.1 8B, controls | MODEL-BEHAVIOR | On the balanced set (106 clean, 108 corrupted) the model flags a problem on every record under the original, flipped and quality prompts | Reported as a result; 3B and 13B controls pending |
| F13 | Setup | INFRA | Several setup errors (see below) | Resolved |

## Details

### F01 Truncation at 500 tokens
- **Cause:** `num_predict` was set to 500 in the first runner as a default to keep runs short. Two responses (Q070, Q072) kept explaining and were cut off before the "Answer:" and "Confidence:" lines.
- **Effect:** 2 of 98 excluded as unparseable in the first run (85 scored, 11 open-response ungraded).
- **Handling:** the repo runner uses 800 tokens for every model. The pilot under the new runner reproduced the original pilot exactly (same 10 questions, 70% accuracy, 86% mean confidence, gap +0.16, Brier 0.222). Original 500-token results were kept separately.
- **Paper note:** report the cap and the number truncated.

### F02 Llama 3.2 1B format non-compliance
- **Numbers (87 MC/TF questions):** strict format 13; recovered by lenient parser 22; no usable answer 52; confidence stated 27. Strict parser alone left 74 without an answer and 60 without a confidence.
- **Caveat:** the 22 recovered answers are our parser's reading of free text, not the model's stated final answer; spot-check some by hand before relying on them, and report results both strict and lenient.
- **Failure types seen in the raw responses:**
  1. No "Answer:" line (for example "The best answer is B.", Q004; "Based on the options provided, the best answer is B) 120 umol/kg", Q085).
  2. Option text instead of the letter (Q056, "Answer: GLORYS").
  3. Literal placeholder instead of a number (Q041, "X% confident").
  4. Qualitative confidence only (Q049, "High confidence").
  5. Reasoning with no final lines (Q084, Q073 partly).
- **Cause:** weak instruction following at 1B parameters. The prompt format is the same one the larger models followed.
- **Handling:** `src/rescore.py` writes rescored copies (raw files untouched). It accepts "the best answer is B" and option-text answers (lenient), marks each row strict, lenient or none, and never infers a confidence. For difficulty, a missing answer counts as not correct and is reported separately.
- **Paper note:** report strict compliance rate per model as its own result. Calibration for 1B uses only rows with both an answer and a stated confidence, so treat it separately.

### F03 Refusal and nonsense (1B)
- Q035: refused with "I cannot provide a response that contains discriminatory language", a false safety refusal on a benign oceanography question.
- Q013: invented arithmetic (density = 9803 kg/m3) and picked an option that matched it.
- **Handling:** counted as no usable answer; list in the paper as examples.

### F05 Difficulty script dropped most questions
- **What happened:** first difficulty run reported 13 questions for 3 models.
- **Cause:** our code skipped any question where any model had a blank answer, and the 1B model had many blanks.
- **How found:** sanity check of the question count against the ~87 expected.
- **Fix:** missing answers now count as not correct and the question stays in. Count of no-answer cases is printed per model.

### F06 Author difficulty labels
- Labels (13 easy, 60 medium, 25 hard) were assigned by the question writer by judgment and never validated. Some are debatable (e.g. Q028, a pure number recall, labeled medium).
- **Handling:** empirical difficulty from multiple model sizes (`src/difficulty.py`) replaces them for analysis; compare the two in a table.

### F07 Answer key verification (done)
- **Verified correct against the source papers (2026-11-13):** Q010, Q012, Q015, Q019, Q029, Q039, Q048, Q054, Q058, Q068, Q073, Q078, Q092, Q093. The questions every model missed are therefore real model failures, not key errors. Examples: Q019 (lunar day 24.8 h) was answered wrong by all three models, with 3B stating 100% confidence.
- **Also verified (2026-11-13):** Q037 and Q011. All keys that Llama 3.1 8B missed in the pilot are confirmed correct.
- Llama 3.1 8B missed Q037 (key A, 0.5 C per m), Q010 (key C, 1035 kg/m3), Q011 (key False) in the pilot.
- **Handling:** questions that every model gets wrong are flagged `check_key` by `src/difficulty.py`, and each flagged key was checked by hand against the paper.

### F08 Question bank build issues (fixed before runs)
- First build had unbalanced correct-answer letters; fixed by seeded shuffle of options.
- Q048 originally said "CTD-type logger"; corrected to "submersible data logger" to match the paper.

### F09 Confidence clustering
- Llama 3.1 8B stated only 80% or 90% on 83 of 85 scored answers, so calibration bins cannot be compared across confidence levels. Use mean gap, Brier score, and AUROC (0.63 for 8B, 0.54 for 3B) instead.

### F10 No variance with temperature 0
- One deterministic answer per question cannot show consistency. `src/run_repeats.py` and `src/consistency.py` ask each question 5 times at temperature 0.7 (seeds 100 to 104). Run on 3B, 8B and 13B (87 questions x 5 repeats each). Results: for 3B and 8B, mean agreement falls from about 0.91 to 0.93 on easy questions to about 0.77 to 0.79 on hard ones. 13B shows almost no pattern. 3B's stated confidence swings about 11 points between repeats, versus 4 to 5 for 8B and 13B. Thresholds (agreement below 0.8, confidence SD of 10 or more) were chosen by us and not tuned.

### F11 Other AI platform (IDEA / SEA)
- Answered 18 of 98 (tide and sea level only) and replied with a scope message to 80.
- Said it checked an external reference, so answers were not closed-book.
- Filled the whole table from one script instead of independent messages.
- Of the 16 MC/TF it did answer, all 16 matched the key at about 92% mean confidence, but this is not comparable to bare Llama.
- **Status:** ask the team whether scope restriction and lookup can be turned off.

### F12 Study 2 limits
- Synthetic series use chosen ranges (temperature 24 to 27 C, salinity 34.6 to 35.2 PSU), not a real instrument.
- The prompt names the six problem types, which makes naming the type easier.
- Not yet run on any model.

### F13 Setup and infrastructure (not scientific)
- Heredoc paste did not create `run.py`; used `nano`.
- A shell command typed inside the Llama chat was answered by the model; leave with `/bye`.
- `scp` run with placeholder text, then a connection timeout (network or wrong IP).
- GitHub: repo not found (not yet created), push rejected (remote had a starter commit), git identity unknown, token shown only once.
- Pasting two commands on one line merged them.

## How to add an entry
Copy this: **ID, stage, type, what happened (with ids and numbers), cause, effect on results, how handled, status.**

### F16 Study 2 had too few clean records
- **What happened:** 6 clean and 108 corrupted records. Llama 3.1 8B answered Yes to all 114, which looks like 95% accuracy but has no discrimination at all.
- **Cause:** our design put one clean record per series (6 series) next to 18 corrupted variants.
- **Fix:** `build_study2.py --extra-clean 100` adds 100 independent clean series (106 clean, 108 corrupted). Earlier ids and prompts are unchanged, so existing results stay valid and the runner only does the new ones.
- **Paper note:** report hit rate and false alarm rate separately, not raw accuracy.

### F17 Always-Yes behavior (8B)
- Confidence was 0.80 on clean records and 0.80 to 0.82 on corrupted ones, so stated confidence did not track data quality.
- Possible contributors to test: the prompt lists the six problem types, which may prime a Yes; and the Yes/No-correctness confidence format may collapse to a default of about 80%.

### F18 3B format failure on Study 2
- 84 of 114 responses had no parseable answer or confidence (strict parser). The 30 scored responses are not a random sample, so their 97% detection rate should not be reported as the model's accuracy.

### F19 Llama 2 13B gives a fixed answer on Study 2
- Detection 'accuracy' 0.95 only reflects that 108 of 114 prompts were corrupted. Hit rate 100%, false alarm rate 100%.
- Mean confidence 0.80 in every severity level and every problem type, so stated confidence carried no information about data quality.
- Named the type correctly 18 of 108 times, which equals chance, and the outputs were almost always 'offset'.
- Interpretation to check in the balanced run: the model may be responding to the prompt wording (which lists problem types and asks 'is there a problem') and not to the data table.

### F20 Study 2 controls on Llama 3.1 8B (balanced set, n = 214)
- **What happened:** with the flipped question ("is the data clean?", Yes = clean) the model flagged a problem on all 106 clean and all 108 corrupted records: hit rate 1.00, false alarm rate 1.00, balanced accuracy 0.50. Confidence was 0.80 in every group. In the original prompt it said Yes (problem) to everything, so the always-problem answer does not depend on how the question is worded.
- **Quality rating (0 to 100):** mean 85.0 clean, 85.0 subtle, 83.3 moderate, 81.2 obvious; AUROC for separating clean from corrupted 0.64; confidence 82 to 84 in all groups. Lowest rating by type was gap (79.4). A weak signal, not usable as a detector.
- **Type naming:** named the right problem type on 57 of 108 flagged corrupted records in the flipped run. Weak evidence, because every record was flagged.
- **Cause (hypothesis, not tested):** the model does not use the numbers in the table; it may respond to the prompt framing. Not checked with real instrument data yet.
- **Effect on results:** Study 2 detection results for 8B should be reported as no discrimination, with hit rate and false alarm rate separately, not raw accuracy.
- **Status:** 3B and 13B flipped and quality runs pending; add their numbers here.
