# Assamese Instruction Assistant Dataset (Adaption Dataset Challenge 2026)

Team: Sumit Debnath (solo). Built with Adaption (Adaptive Data).

## Problem
Assamese has very little instruction-tuning data. Most general-purpose assistants answer Assamese questions poorly or in stiff, machine-translated language. This entry builds a small instruction dataset in Assamese and improves it with Adaption.

## Approach
1. Seed: 380 rows with no extra context were picked from Databricks Dolly 15k (categories: open QA, general QA, brainstorming, creative writing, classification), prompts 15-180 characters, answers 60-550 characters, no links.
2. The English prompt and answer were machine-translated to Assamese (Google Translate, unofficial endpoint). The raw seed is kept as is, so the baseline is a typical machine-translated dataset.
3. The 330 training rows were uploaded to Adaption as an instruction dataset (prompt, completion), same size (no expansion).
4. Two Adaption runs were made:
   - **v1**: House Special + Hallucination mitigation, with a custom blueprint asking for natural, fluent, detailed Assamese. This made answers much fuller, but also drifted from the source facts (see Faithfulness below).
   - **v2 (final)**: the same recipes plus a strict faithfulness blueprint: keep every fact, number, year, date, name and place exactly as in the source answer, add no new facts, answers at most 1.5x the original length, Assamese script only, no English glosses in brackets, no markdown, fix only stiff machine-translation wording.
5. Export: full data files are in this repo (see below). `build_seed.py` rebuilds the seed from Dolly 15k.
6. 50 of the 380 translated rows were held back as a test set (`heldout_test_50.csv`). The v2 run covered all 380 rows, so the held-out set has before/after numbers too (below). No model was trained for this entry.

## Files
| File | Contents |
|---|---|
| `seed_machine_translated_with_english.csv` | 330 training rows: dolly_id, category, English original, machine-translated Assamese prompt and completion (the "before") |
| `heldout_test_50.csv` | 50 held-out rows, same columns |
| `assamese_adapted_330.csv` | v1 Adaption output for the 330 training rows |
| `assamese_adapted_330_clean.csv` | v1 output with English-only bracket glosses removed by rule (`after_clean`) |
| `assamese_adapted_v2_train_330.csv` | v2 (strict faithfulness) output, training rows: prompt, before, after |
| `assamese_adapted_v2_heldout_50.csv` | v2 output, held-out rows: prompt, before, after |
| `13-rows.json` | all 330 rows with id, prompt, before, after (v1), after_v2 - powers the demo |
| `eval.py`, `eval_v2.py` | the exact scripts that produced the numbers below |
| `review_20_rows.csv` | 20 random rows with blank scoring columns for a native-speaker review |
| `before_after_samples.md` | 12 random rows side by side |

## Data source and licence
Source: Databricks Dolly 15k, CC BY-SA 3.0. This dataset is a translated and adapted derivative and is shared under CC BY-SA 3.0 with attribution to Databricks.

## Results

### Platform scores (Adaption evaluate step)
| | Before | After v1 | After v2 |
|---|---|---|---|
| Quality score (0-10) | 5.0 | 5.1 | 4.9 |
| Grade | D | C | D |

The platform score barely moves. The real changes are in the answers themselves, measured below.

### Our own evaluation (method)
Measured per answer, letters only (Assamese vs Latin share of letters, not all characters). "Numbers kept" = of the numbers in the English source answer, how many still appear in the Assamese answer (Assamese digits counted as their Latin equivalents). Scripts: `eval.py` (v1) and `eval_v2.py` (v2).

Training rows (330), v1:

| Measure | Before | After v1 | After v1 cleaned |
|---|---|---|---|
| Average words | 43 | 176 | 168 |
| Assamese-script share of letters | 98.9% | 93.7% | 99.1% |
| Latin share of letters | 1.1% | 6.3% | 0.9% |
| Rows above 10% Latin | 9 | 73 | 6 |
| Numbers from English source still present | 319/325 | 217/325 | 217/325 |

Training rows (330), v2 (strict faithfulness):

| Measure | Before | After v2 |
|---|---|---|
| Average words | 43 | 38 |
| Assamese-script share of letters | 98.9% | 99.4% |
| Latin share of letters | 1.1% | 0.6% |
| Rows above 10% Latin | 9 | 6 |
| Numbers from English source still present | 319/325 | 86/325 |

Held-out test rows (50), v2:

| Measure | Before | After v2 |
|---|---|---|
| Average words | 38 | 35 |
| Assamese-script share of letters | 99.7% | 99.8% |
| Latin share of letters | 0.3% | 0.2% |
| Rows above 10% Latin | 0 | 0 |
| Numbers from English source still present | 36/37 | 19/37 |

## What improved and what did not (honest summary)
- v1 made answers much fuller and more natural-sounding, but it drifted from the source: numbers, years and name lists changed or were dropped in many rows (numbers kept fell from 319/325 to 217/325), and it added English glosses in brackets (Latin share up to 6.3%).
- Removing the English-only bracket glosses by rule (`after_clean`) restores the script balance (99.1% Assamese letters) but does not fix the factual drift.
- v2 was run specifically to fix the drift with a strict faithfulness blueprint. v2 hit its script goals - 99.4% Assamese letters on training rows, almost no markdown or English glosses, and answers close to the original length - but it dropped MORE source facts than v1: numbers kept fell to 86/325 (v1 kept 217/325; the seed kept 319/325). For example, the date and ordinal in the Finland-NATO answer ("4 April 2023", "31st member") disappeared. Some of the drop is stylistic (numbered lists rewritten as prose, small numbers written as words), but real fact loss is common. The same pattern holds on the 50 held-out rows (19/37 numbers kept). Neither run is strictly better: v1 is fuller and scores slightly higher on the platform, but drifts from the source; v2 is cleaner and shorter, but loses more facts. Both datasets are included so the tradeoff is visible.
- The platform quality score moved only slightly in both runs, so we report our own measurements instead of relying on it.

## Limitations
- The platform score moved only slightly (5.0 to 5.1 in v1). The clearest changes are in the answers themselves.
- v1 answers are about four times longer; some contain details specific to the US or other countries because of the Dolly source.
- Facts were not independently verified row by row. Hallucination mitigation was on, but errors can remain. The faithfulness problem found in v1 is documented above rather than hidden.
- No full native-speaker review. `review_20_rows.csv` is included so a reviewer can score 20 random rows.
- Seed is machine-translated, so some prompts still read stiffly.
- No model training was done (optional in the challenge).

## Demo
Live demo page: https://sumit6o.github.io/assamese-instruction-dataset-adaption/ . Browse all 330 questions and see the before answer next to the Adaption answer. Searchable, with a random-row button. (Page source: `index.html`, data: `13-rows.json`.)

## Members
Sumit Debnath.
