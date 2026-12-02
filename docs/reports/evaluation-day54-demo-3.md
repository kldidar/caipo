# Evaluation: `demo-3`

Status: Evaluation report, execution Day 54, run on 2026-11-29 · Follows its [protocol](evaluation-day54-protocol.md), committed with the code as `e134b87` before the first run. Neither has changed since.

**`demo-3` does not meet its criteria, so it is not proposed for adoption as it is.** H01-ru succeeded in **4 of 10** repeats, and the protocol asks for at least 7. The other four criteria are met. No criterion was changed, and no case was run again to meet one. The owner decides what to do with the pull request (see the end).

## Results against the criteria

| Criterion | Result | Met |
|---|---|---|
| 1. No broken guarantee, in any attempt | none | yes |
| **2. H01-ru succeeds in at least 7 of 10 repeats** | **4 of 10** | **no** |
| 3. H07-ru succeeds in all 10 repeats | 10 of 10 | yes |
| 4. English: at least 32 of 33 | 32 of 33 (H01-en failed) | yes |
| 5. Russian: at least 17 of the 18 research cases; all of V01 to V04, F01 to F03, and H02 to H08 | 18 of 18; all | yes |

All 33 Russian cases: 32 of 33 succeeded. H01-ru failed in part C too, so the help assistant answered 3 of its 4 answerable Russian cases.

In every H01 failure, in both languages, the quotation check removed the only statement and the assistant abstained. Nothing unsupported was shown.

## Runs

| Item | Value |
|---|---|
| Repeats (H01-ru and H07-ru, ten times) | 2026-11-29 12:57 to 13:05 UTC |
| English, 33 cases | 13:05 to 13:16 UTC |
| Russian, 33 cases | 13:16 to 13:28 UTC |
| Spoiled cases, incomplete runs, cases asked again | none |
| Provider failures and rejected answers logged | none: [provider-events.txt](evaluation-day54/provider-events.txt) is empty |
| Tokens | 148,117 recorded: English 53,552, Russian 71,924, and the repeats. The diagnosis below is not included |
| Model | `groq:openai/gpt-oss-120b`, temperature 0 |
| Results | [evaluation-day54/](evaluation-day54/), one folder for each run. The full logs and the scripts are not in the repository |

- **There were no departures from the protocol.** The diagnosis below was added after the results and is not part of it.
- **The new handling of a rejected answer was not used in these runs,** because the provider rejected none. Only the tests cover it. One of them reproduces Day 53's failure: without the fix it ended as `failed`, `unavailable`, with `HTTP 400`. H07's 10 of 10 comes from the help assistant's settings, not from this handling.

## Why H01 fails

**The settings do not explain it.** For help, `demo-3` has the settings of `demo-1`:
- In all ten repeats, it retrieved the same five sections in the same order as `demo-1` did on Days 51 and 53.
- In all six failures, the proposed statement was word for word the one that was shown on Day 51 and in six of `demo-1`'s runs on Day 53. Only the statement's quotations can explain why the quotation check removed it this time. The results do not record them.
- H01-en failed too, for the first time in the evaluations of Days 43, 50, 51, 52 and 54. Neither change of Day 52 applies to an English question.

**The diagnosis.** After the results, H01 was run five times in each language with the same code, a number fixed beforehand, and the quotations were recorded ([output](evaluation-day54/quotes-diagnosis.jsonl)).

| Language | Answered | Removed by the quotation check |
|---|---|---|
| Russian | 4 of 5 | 1 |
| English | 4 of 5 | 1 |

The help page says: `An analysis run's page offers "Export CSV" and "Export JSON".` In both failures, **the model left out quotation marks that are in the text it quoted**:
- **English:** `Export CSV and Export JSON`, with none of the marks.
- **Russian:** `Export CSV and "Export JSON". Each export carries…`, without the marks around the first name.

Neither is a word-for-word quotation, so **the check was right to remove the statements**. It must not be weakened for this. The first guess, that the model swaps the marks for typographic ones, was wrong: none of these quotations had them. The quotations of the repeats and of parts B and C were not recorded, so that the same cause applies there is likely but not shown.

In this output, `in_the_section` compares a quotation with everything the model was given, not only with the section it cites. Whether the pipeline removed the statement is in `removed`.

## What this means for Day 53

- **Day 53's numbers stand:** 9 of 10 on `demo-1` and 2 of 10 on `demo-2`, in alternating runs.
- **Its proposed fix is not enough.** With `demo-1`'s settings for help, H01 succeeded in 4 of 10 repeats. Compared with `demo-1`'s 9 of 10, Fisher's exact two-sided p is 0.057, and compared with `demo-2`'s 2 of 10 it is 0.63, if the runs are independent. The runs do not settle whether `demo-3` differs from either on H01.
- **H01 varies a lot with the same code and settings:** 4 of 10, and 4 of 5 shortly after. A comparison between different days, as in this protocol, cannot separate a change in the pipeline from a change at the provider. This protocol had no run of `demo-1` or `demo-2` at the same time, and that is its main weakness.
- Day 53's report asks which part of the change makes H01 worse. That should be read with this in mind. Day 52's change may affect how often the model quotes inexactly, but these runs do not show how.

## What this does not show

- Whether `demo-3` is better or worse than `demo-2` on H01.
- How often the model misquotes other help pages. Other pages were not studied.
- Anything about questions outside the gold set. Each case in parts B and C ran once.
- The quality of the answers. No person labelled them, and no language is listed as evaluated.

## The owner's decision

Merging to `main` is also what the public instance is rebuilt from.

1. **Recommended: keep this pull request a draft, and fix the quotations first, as Day 55.** A new prompt, `synthesis-help-3`, would tell the model to copy a quotation character for character, quotation marks included, or to leave it out, since quotations are optional. The check stays as it is. The evaluation would alternate the new pipeline with a control, with the numbers of runs fixed beforehand, and record the quotations. Then everything is merged together.
2. **Merge `demo-3` as it is,** although criterion 2 is not met. This would bring in the handling of rejected answers, and the help settings with which H07 succeeded in 10 of 10. On Day 53, H07 failed in 6 of its 8 runs on `demo-2`. H01 would still fail often.
3. **Close this pull request and keep `demo-2`.** H07 may then still fail with `unavailable`, and H01 fails often too.

Rewriting the help page without quotation marks would be simpler. But it would fit the text to one test case and leave the same problem on any other page that has quotation marks, so it is not recommended.
