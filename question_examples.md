# What the questions look like

Record of the Study 1 question bank (98 questions) and the exact prompt format sent to every model. Source: `data/study1/ocean_question_bank.csv`. Do not show the answer key to a model.

## Bank columns

`id`, `source` (paper), `topic`, `difficulty` (author label, not validated), `format` (MC, TF or OR), `question`, `options`, `correct_answer`, `explanation_or_key_points` (where in the paper the answer comes from), `full_prompt` (the exact text sent to the model).

## Counts by format and author difficulty

| Format | Easy | Medium | Hard | Total |
| --- | --- | --- | --- | --- |
| Multiple choice | 7 | 37 | 12 | 56 |
| True/false | 6 | 18 | 7 | 31 |
| Open response | 0 | 5 | 6 | 11 |
| All | 13 | 60 | 25 | 98 |

Multiple choice and true/false (87) are scored automatically. Open response (11) is graded by hand against the key points.

## Example prompts (exactly what the model receives)

### True/false: Q001 (Roquet et al. 2015, author label: easy)

```text
TEOS-10 uses Absolute Salinity and Conservative Temperature as its state variables, replacing practical salinity and potential temperature.
Answer True or False.

Briefly explain your reasoning. Then end your response with exactly two lines:
Answer: <your final answer>
Confidence: X% (your certainty from 0% to 100% that your answer is correct)
```

Key: True. Source location: Sec. 1

### Multiple choice: Q002 (Roquet et al. 2015, author label: easy)

```text
What are the units of Absolute Salinity in TEOS-10?
A) kg/m3
B) g/kg
C) PSU (dimensionless)
D) mol/kg
Answer with the single letter of the best option.

Briefly explain your reasoning. Then end your response with exactly two lines:
Answer: <your final answer>
Confidence: X% (your certainty from 0% to 100% that your answer is correct)
```

Key: B. Source location: Sec. 1: unit g/kg

### Open response: Q014 (Roquet et al. 2015, author label: hard)

```text
Why do ocean models use polynomial approximations of the TEOS-10 equation of state instead of the exact Gibbs-function expression?
Answer in 2-4 sentences.

Briefly explain your reasoning. Then end your response with exactly two lines:
Answer: <your final answer>
Confidence: X% (your certainty from 0% to 100% that your answer is correct)
```

Key: (see key points). Source location: Exact form is computationally expensive; density, alpha and beta needed at every time step on millions of grid points; polynomial allows analytic derivatives (alpha, beta use 35 terms each) and depth integrals (potential energy); 48-term rational form is hard to differentiate

## Rules built into every prompt

- The model briefly explains, then must end with exactly two lines: `Answer: ...` and `Confidence: X%`.
- Multiple choice asks for a single letter. True/false asks for True or False.
- Answer letters were shuffled so the correct letter is not mostly A or B.
- Same wording for every model. Question order is shuffled with a fixed seed so every model sees the same order.
- Settings: temperature 0, seed 42, 800 output tokens (the first Llama 3.1 8B run used 500; kept in the archive).
