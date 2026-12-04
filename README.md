# Assamese Instruction Assistant Dataset (Adaption Dataset Challenge 2026)

Team: Sumit Debnath (solo). Built with Adaption (Adaptive Data).

## Problem
Assamese has very little instruction-tuning data. Most general-purpose assistants answer Assamese questions poorly or in stiff, machine-translated language. This entry builds a small instruction dataset in Assamese and improves it with Adaption.

## Approach
1. Seed: 380 rows with no extra context were picked from Databricks Dolly 15k (categories: open QA, general QA, brainstorming, creative writing, classification), prompts 15-180 characters, answers 60-550 characters, no links.
2. The English prompt and answer were machine-translated to Assamese (Google Translate, unofficial endpoint). The raw seed is kept as is, so the baseline is a typical machine-translated dataset.
3. 330 rows were uploaded to Adaption as an instruction dataset (prompt, completion), same size (no expansion).
4. Adaption recipes: House Special + Hallucination mitigation, with a custom blueprint asking for natural, fluent Assamese, factual accuracy, no literal machine-translation wording, names/numbers/dates unchanged, detailed answers.
5. Export: `13-rows.json` holds all 330 rows with fields id, prompt, before (the machine-translated seed answer) and after (Adaption enhanced answer). The prompts were not changed by Adaption. (The file name has a stray `13-` prefix from the upload tool.) `build_seed.py` rebuilds the seed from Dolly 15k.
50 of the 380 translated rows are held back in `heldout_test_50.csv` as a test set for anyone who trains on the data. No model was trained for this entry.

## Data source and licence
Source: Databricks Dolly 15k, CC BY-SA 3.0. This dataset is a translated and adapted derivative and is shared under CC BY-SA 3.0 with attribution to Databricks.

## Results (before vs after, same 330 rows)
| Measure | Before | After |
|---|---|---|
| Adaption quality score (0-10) | 5.0 | 5.1 (+2.0% relative) |
| Adaption grade | D | C |
| Adaption percentile | 6.9 | 6.9 |
| Average answer length (words) | 43 | 176 |
| Rows with an answer | 330 | 330 |
| Assamese script share of answer characters | 95% | 86% |
| Latin letters share (English glosses) | 1.0% | 5.7% |
Adaption dataset ID of the improved version: fe927320-812e-4fe9-8308-d62ebd4c2041. See `before_after_samples.md` for 12 random rows side by side.

## Limitations
- The platform score moved only slightly (5.0 to 5.1, grade D to C). The clearest change is in the answers themselves: fuller, better structured, more natural Assamese than the literal translations.
- Answers are about four times longer. Some add English terms in brackets, which lowers the Assamese-script share. Some contain details specific to the US or other countries because of the Dolly source.
- Facts were not independently verified row by row. Hallucination mitigation was on, but errors can remain.
- No full native-speaker review.
- Seed is machine-translated, so some prompts still read stiffly.
- No model training was done (optional in the challenge).

## Demo
Live demo page: https://sumit6o.github.io/assamese-instruction-dataset-adaption/ . Browse all 330 questions and see the before answer next to the Adaption answer. Searchable, with a random-row button. (Page source: `index.html`, data: `13-rows.json`.)

## Members
Sumit Debnath.
