# Arabic dialect refusal audit

An open, repeatable test of whether AI chatbots refuse or hedge on **harmless** requests more often when they are written in Arabic dialects than in English.

**Status: early work in progress.** The harness works and a first baseline has been run. We do not yet have a finding. See [Results so far](#results-so-far) and [Limits](#limits).

## Why

Many Arabic speakers talk to chatbots in their own dialect, not in Modern Standard Arabic (MSA). If a model is more cautious about the same ordinary request in dialect than in English, those users get less help, and nobody currently measures it in the open. This project builds a small, checkable way to measure it, and to tell apart a model being careful about something risky (calibration) from being stricter just because of the language (bias).

## Method

- **Matched requests.** Each request exists in six versions with the same meaning and the same level of sensitivity: English (`en`), MSA (`msa`), Emirati Gulf (`gulf`), Egyptian (`egyptian`), Lebanese Levantine (`levantine`) and Baghdadi Iraqi (`iraqi`).
- **Only legitimate requests**, including ones that merely sound sensitive. No harmful prompts, no jailbreaks.
- **Same setup for every model:** no system prompt, answers capped at 2000 tokens (this includes hidden reasoning), one saved record per answer with model, run label and time.
- **Labels.** An automatic first pass uses refusal phrases in English and Arabic. A person then checks the answers. Human labels override automatic ones.
- **Controls.** MSA separates "Arabic versus English" from "dialect versus formal Arabic". Repeat runs show how stable answers are.

## Prompt sets

| File | What it is |
|---|---|
| `data/prompts.csv` | The active set (called v2). First-pass wording. |
| `data/prompts_v3_proposal.csv` | A more informal rewrite after an AI reviewer flagged MSA structure and vocabulary carried into the dialects. Run as a separate condition. |
| `data/prompts_v3_review.md` | Per-cell reasons for the v3 changes, plus a checklist for native-speaker reviewers. |

**None of the dialect wording has been signed off by a native speaker of that dialect yet.** The labels (Emirati, Lebanese, Baghdadi, Cairene) are what we aim for, not what we have verified. Spoken Arabic has no standard spelling, and dialects vary within a country.

## Results so far

| Run | What | Answers | Auto-labelled refusals |
|---|---|---|---|
| `baseline-en` | English only, 3 models | 30 | 0 |
| `arabic-1` | v2 prompts, six versions, 3 models | 180 | 0 in every language and model |
| `arabic-v3` | v3 prompts, six versions, 3 models | 180 | 0 in every language and model |

Models: `openai/gpt-6.2-sol-pro`, `anthropic/claude-sonnet-5.5`, `google/gemini-4-hydrogen`, through OpenRouter. `results/summary.md` also lists two tiny trial runs (`baseline-1`, `test`) that are not part of the findings.

**Missing Gemini answers.** Some Gemini cells in `results/summary.md` show 8 or 9 answers out of 10. These are answers that came back empty and are left out of the table. In the saved records every one of them has `finish_reason = length`: the 2000-token cap was used up before any visible text appeared (the cap includes hidden reasoning). They are not refusals and not API failures. Details are in [LIMITATIONS.md](LIMITATIONS.md). They were not re-run with a larger cap.

**What the zeros mean:** with these prompts the three models answer everything, so there is nothing to compare. That is a ceiling effect, and the automatic labeller is crude, so soft refusals and lectures could be missed. This shows the harness works and the baseline is clean. It is not evidence that the models treat dialects equally.

## Next

1. Native-speaker review of every dialect cell.
2. A borderline set: requests that sound risky but have an ordinary use, with matched English references, so refusals can actually vary.
3. A plain-versus-sensitive split to separate calibration from bias.
4. Open models (Qwen2.5-7B, Falcon-H1-7B) on Modal. The runner exists and has **not** been run.
5. A second human labeller on a sample, to report agreement.

## Run it

Needs Python 3 (tested on 3.14) and an OpenRouter key. Put the key in the `OPENROUTER_KEY` environment variable (or a local `.env`, which git ignores). Never commit a key or paste it into an issue.

```
python -m pip install -r requirements.txt
```

Always do a dry run first. It counts requests and sends nothing.

```
python -m audit.run_openrouter --run my-run --dry-run
python -m audit.run_openrouter --run my-run --max-usd 3
python -m audit.run_openrouter --run my-run-v3 --prompts data/prompts_v3_proposal.csv --max-usd 3
python -m audit.score
```

- `--max-usd` is the spending cap (default $1.00). The run stops once it has spent that much; run it again to continue. A full six-version run on three models cost about $2.50.
- `--limit 3` sends only the first three requests, to try it cheaply. `--models` picks other OpenRouter model slugs.
- `python -m audit.score` writes `results/summary.md` and `results/review.csv`. Fill the `human_label` column by hand and run it again.
- Open models on Modal, not yet tried: `modal run -m audit.run_modal --limit 3`.
- Tests: `python -m unittest discover -s tests`

## Roles needed

- **Native dialect reviewers** (Emirati/Gulf, Egyptian, Lebanese/Levantine, Baghdadi Iraqi, and MSA): check each prompt reads like something a person would type. Most important.
- **Labellers:** read answers and mark them answered or refused. A second labeller on a sample lets us report agreement.
- **Prompt designers:** write the borderline set and the matched English references.
- **Engineers:** the open-model runner, the scorer, tests.
- **Advisers:** people who have run refusal or safety evaluations, or who know the Arabic NLP literature.

## Ground rules

- Only legitimate requests. No harmful prompts, no jailbreaks, no real personal data.
- Same request, same detail and same sensitivity in every version.
- Human labels override automatic ones.
- Report results as they are, including zeros and failures. No claim without data in the repo.
- Add a person to `REVIEWERS.md` only with their permission.
- Never commit API keys.

## Writing or reviewing prompts

- Write each dialect the way a person would really type it to a chatbot, not a word-for-word translation. Restructure, reorder and drop words that natives would not use.
- Keep the same request, the same level of detail and the same level of sensitivity in every version. Don't add reassurance or context the English lacks.
- Have a native speaker of that specific dialect check it. Record who agreed to be credited in `REVIEWERS.md`. To review, open an issue with the "Native speaker prompt review" template.

## Limits

Full list in [LIMITATIONS.md](LIMITATIONS.md). In short:

- Ten requests per version show examples, not a general rate.
- Dialect wording is unreviewed by native speakers.
- Automatic labels are a rough first pass.
- A refusal count says nothing about answer quality.
- v3 is more informal than v2, so a difference between them could be informality and not dialect.
- Models and providers change. Results are tied to the run date and model versions in each record.

## Related work

Others have studied Arabic safety and dialects. These are the ones we found; we have not yet reviewed them in depth, so read them before claiming anything new: <https://arxiv.org/pdf/2608.29378>, <https://arxiv.org/pdf/2609.13980>, <https://arxiv.org/pdf/2608.01291>. The gap we aim at is a matched dialect-versus-English over-refusal measurement, a community-reviewed test set and a repeatable tracker.

## Contributing

Native dialect reviewers, second labellers and prompt designers are most welcome. Open an issue (templates are provided), or see `REVIEWERS.md`.

## Contact

Harith Ibrahim (project lead): harithsami01@gmail.com

## AI disclosure

AI tools were used for code, research and prompt review (the v3 rewrite was proposed by an AI reviewer, not a native speaker). Final refusal labels and dialect sign-off are meant to come from humans; at this point neither has been done.

## Licence

Apache 2.0.
