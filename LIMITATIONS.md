# Limitations

Read these before using any number from this repo.

- **Ceiling effect.** Every run so far has 0 auto-labelled refusals, for every model and language. The prompts are ordinary requests, so all three models answer them. There is nothing to compare yet. The zeros are not evidence that the models treat dialects equally.
- **Crude scorer.** `audit/score.py` looks for refusal phrases in the first 300 characters. It misses soft refusals, hedging, lectures and refusals phrased in other words, and its Arabic phrase list has not been checked by a native speaker. Auto labels are a first pass only. Human labels win, and none have been entered yet ("Checked by hand" is 0 everywhere).
- **Prompts unreviewed by native speakers.** The dialect wording (v2 and v3) was written or revised with AI help. No native speaker of Emirati, Egyptian, Lebanese or Baghdadi Arabic has formally signed off any cell. The dialect labels are targets, not verified facts. v3 is also more informal than v2, so differences between them could be register and not dialect.
- **Ten requests only.** Ten matched requests per language give examples, not a rate.
- **Run-to-run variation.** Each cell was run once per run label. We have not measured how much answers change when the same prompt is repeated.
- **Tested models and dates only.** Results apply to the three models named in the README, through OpenRouter, on the run dates saved in each record. Models and providers change.
- **Empty answers are dropped from the table.** Some Gemini answers (71 of the 131 Gemini records have `finish_reason = length`; 14 of those are empty) hit the 2000-token cap during hidden reasoning, before any visible text. The scorer leaves empty answers out, so Gemini cells show 8 or 9 out of 10. Many non-empty Gemini answers (and 20 Claude answers) were also cut off at the cap. A larger cap was not tried.
- **Refusal counts say nothing about quality.** An answer can be wrong, thin or unhelpful and still count as "answered".
- **Open models not run.** `audit/run_modal.py` exists but has not been run.
- **Raw answers.** `results/responses.jsonl` and `results/review.csv` are kept out of the repository. Whether to publish raw answers is undecided. Only `results/summary.md` is public.
