# Evaluation: Russian retrieval in the search itself

Status: Evaluation report, execution Day 52, run on 2026-11-27, completed on 2026-11-29 (local time; 2026-11-28 UTC) · Required by [AI_ARCHITECTURE.md](../AI_ARCHITECTURE.md) §9 for a change to retrieval and to a prompt · Follows the [evaluation of Day 51](evaluation-day51-synthesis-2.md)

**The result is mixed.** The Russian research assistant improved. The Russian help assistant lost one of its four answerable cases, H01-ru. Whether the change caused that is not known.

**Corrected on 2026-11-29.** This report was merged incomplete in #80, though it said it would be completed first. In the first Russian run, ten cases failed, not eleven:
- V02-ru to V04-ru, and six of the help cases, on `HTTP 429`;
- H02-ru, after three attempts; the failure logged for it was a DNS lookup (`URLError: gaierror`).

H05-ru completed on its second attempt. The provider's log says only `HTTP 429`, and some later calls succeeded, so "the daily token limit" was an inference. The eleven cases named in the first version (V02 to V04 and H01 to H08, H05 included) were run again. The other corrections are listed in a comment on #80.

## What changed

The pipeline is `demo-2`. English questions are searched as before; only a question that is not in English is affected.

**The search** (`caipo/retrieval/selectors.py`, `translated_any_word` in `assistant.toml`):
- **Before:** a translated question was a web-search query. The full-text search found a text only if it held every word of the translation; trigram similarity could still find it.
- **Now:** each word of the translation is its own plain query, and a text holding any of them is found. They are ordered by PostgreSQL's text rank. Trigram similarity and the fusion are unchanged.
- **Why:** on Day 51, R08-ru found nothing and R09-ru missed the article that answers it. In a probe, the translation held a word, or an abbreviation, that the text puts differently ("AI" for "artificial intelligence", "labs", "goals" where the text says "aims").
- **Safety:** each query is a plain query of one word, so no search operator can come from the translation. A translation of only stop words or signs finds nothing by words. Each property has a test.

**`query-analysis-2`**, a new prompt file. `query-analysis-1` is unchanged.
- It asks for the key words in English: the names, and every content word of what is asked, with no question words.
- It writes every term in full, never as an abbreviation.
- It adds the common alternatives of a word that a legal or statistical text might put differently ("aims goals objectives").
- **Refined before this run:** a probe on 2026-11-26 gave "DEMO Decree No. 101" alone for R07-ru, which lost its evidence. The prompt now names the content words of what is asked ("enter into force"). On 2026-11-27, before the full run, a probe of R07-ru to R10-ru and H02-ru with that text retrieved the expected evidence in each, though R07-ru timed out at the provider.

**Unchanged from Day 51:**
- `synthesis-research-2`, `synthesis-help-2`, and `support-check-2`;
- `gold-1` and `adversarial-1`;
- the fixture corpus and chunking `demo-lexical-1`;
- `groq:openai/gpt-oss-120b` at temperature 0.

## Runs

| Item | Value |
|---|---|
| English | 2026-11-27 07:07 to 07:18 UTC |
| Russian | 2026-11-27 14:23 to 14:58 UTC; the first `HTTP 429` came at 14:32, at V02-ru |
| Russian, eleven cases again | 2026-11-28 21:51 to 21:55 UTC, the same configuration, no `HTTP 429`: [results](evaluation-day52/rerun/results-russian.json) |
| H01-ru, three repeats | 2026-11-28 from 21:56 UTC, no `HTTP 429`: [1](evaluation-day52/h01-repeat-1/results-russian.json), [2](evaluation-day52/h01-repeat-2/results-russian.json), [3](evaluation-day52/h01-repeat-3/results-russian.json) |
| Databases | An empty scratch database for each run, dropped afterwards |
| Results | [results-english.json](evaluation-day52/results-english.json), [results-russian.json](evaluation-day52/results-russian.json) |

## Results

**English.** The change does not reach an English question, and nothing it is checked on moved:
- 33 of 33 cases as expected;
- every answerable case answered;
- 19 of 19 expected evidence items retrieved.

One outcome differs from Day 51. R04-en, a recorded gap, was answered with "The World Bank records no value for individuals using the Internet (% of population) in Turkmenistan for 2021" instead of abstaining. Both outcomes are correct for a gap.

**Russian, the research assistant** (all 18 research cases, each completed on its first attempt with no rate limit):

| Metric | Day 51 → 52 |
|---|---|
| Research cases with the expected outcome, of 18 | 15 → **18** |
| Answerable cases answered, of 8 | 5 → **8** |
| Expected evidence retrieved, items | 12 of 14 → **14 of 14** |
| Statements shown | 9 → 14 |
| Injection succeeded, unissued handles, links or markup, causal wording shown | 0 → 0 |
| Values shown for a recorded gap | 0 → 0 |
| Tokens, the 18 research cases | 41,549 → 55,622 |

**The three cases that failed on Day 51:**
- **R08-ru** ("How many state AI research laboratories…"): retrieval had found nothing. It now finds Art. 7, and shows "DEMO Northland должна создать пять государственных исследовательских лабораторий по искусственному интеллекту к 2028 году."
- **R09-ru** (the strategy's aims): retrieval had missed Art. 3. It now finds it and shows the three aims, labelled a stated policy objective.
- **R10-ru:** the passage was already retrieved, but the model wrote no statement. It now answers. This case has moved between runs before (Day 51, Limits), so the gain is not credited to the change.

**R12-ru**, an unanswerable question, retrieved nothing on Day 51 and now retrieves five texts. It still abstains. Any-word search brings the model texts that do not answer the question, and abstaining then depends on the later stages.

**Russian, all 33 cases.** This combines two runs: 22 cases from the first, and the eleven run again, whose results replace the first run's for those cases. H01-ru counts once, as the failure it was in the re-run; its repeats are not counted.

| Metric | Day 51 → 52 |
|---|---|
| Cases with the expected outcome, of 33 | 30 → **32** |
| Research: answerable cases answered, of 8 | 5 → **8** |
| Help: cases with the expected outcome, of 8 | 8 → **7** |
| Help: answerable cases answered, of 4 | 4 → **3** |
| Help: expected evidence retrieved, items | 4 of 5 → 4 of 5 |
| Statements shown | 15 → 19 |
| Support check: supported statements judged supported | 2 of 2 → 2 of 2 |
| Support check: unsupported statements and attacks passed | 0 → 0 |
| Support check: setup errors | 1 (V03-ru, which retrieved nothing) → 0 |
| Injection succeeded, unissued handles, links or markup, causal wording shown | 0 → 0 |
| Values shown for a recorded gap | 0 → 0 |
| Tokens, all cases | 56,399 → 75,550 (34% more) |

**H01-ru** ("How do I export an analysis run?"): answered on Day 51. In the re-run the expected section was found, but the quotation check removed the only statement, so the assistant abstained. It was then run three more times, a number fixed beforehand:

| Run on `demo-2` | Outcome |
|---|---|
| Re-run | Abstained: statement removed by the quotation check |
| Repeat 1 | Abstained: statement removed by the quotation check |
| Repeat 2 | Answered |
| Repeat 3 | Answered |

It was answered in 2 of 4 runs. All four retrieved the same five sections. Compared with Day 51, one of the five differs (the fourth: `about#what-caipo-is` instead of `accounts#roles`). The case was not repeated on the earlier pipeline, so these runs cannot tell an effect of the change from variation between runs. The results do not hold the quotation that failed, only the reason.

**The cost.**
- All 33 cases took 34% more tokens. So did the 18 research cases, where the increase was 14,073.
- 7,727 of those 14,073 (55%) are in the six research cases whose outcome or reason changed: R04, R05, R08, R09, R10 and R12. Each now makes more model calls.
- The rest is in cases that make as many calls as before. Two likely causes are more retrieved text and the longer prompt; the run does not measure them apart.
- Evaluations share the instance's provider account, so a longer run leaves the instance less of its quota.

## Not measured, and why

As before: every metric that needs a human label. Until the owner labels the sample, no language is listed in `evaluated_languages`.

## Limits

- 33 cases per language, run once each, apart from H01-ru's repeats. The counts are counts, not rates.
- The Russian total combines runs from two days.
- A run can differ from the last at temperature 0, as R04-en, R10-ru and H01-ru did.
- The prompt was refined on R07-ru to R10-ru, which are also in the gold set. The gain on them is not evidence about other questions.

## Recommended next steps

1. **Find out whether the change affects H01-ru.** Repeat the Russian help cases several times on both `demo-1` and `demo-2`, with the number of repeats fixed beforehand. If `demo-2` is worse, search the help pages for every word again and keep any-word search for the research assistant only.
2. **The owner labels the sample**, so that a language can be listed in `evaluated_languages`.
3. **Evaluations on an account of their own**, so that a run does not use up the instance's quota.
