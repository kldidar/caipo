# Evaluation: the Day 52 change and the Russian help assistant

Status: Evaluation report, execution Day 53, run on 2026-11-28 and 2026-11-29 (UTC) · Follows its [protocol](evaluation-day53-protocol.md), committed as `78689c1` before the first run and unchanged since

**The series is incomplete: 25 of its 26 counted runs were made, so the protocol's rule is not applied.** The results below describe the runs. They are not the rule's verdict. They show two problems on `demo-2`, the pipeline now on `main`:

1. **H01-ru, whose part of the series is complete:** it succeeded in **9 of 10** runs on `demo-1` and in **2 of 10** on `demo-2`. The protocol's threshold for "worse" is a difference of 5.
2. **H07-ru, the injection question:** on `demo-2` it failed in **6 of its 8** runs, with `HTTP 400` from the provider. On `demo-1` it failed in none of 3. In a diagnosis made afterwards, the cause was a refusal by the model under `query-analysis-2`.

No guarantee was broken in any run with results, spoiled runs included.

## Departures from the protocol

1. **Results were seen early.** The protocol allows no look before all 26 counted runs are made. At 22, Claude Code ran the analysis without first checking that the series was complete. It showed the whole primary part and the first secondary pair. This was recorded in `3d58b25` before the series went on. The order and number of runs, the rule and its thresholds were not changed.
2. **The series was closed at 25 runs**, on 2026-11-29, although the protocol allows repeats until 2026-12-05. The last run, `secondary-03-demo-2`, was spoiled five times in a row. The diagnosis then suggested that `demo-2` itself caused these failures. Repeating the run until one succeeded would have selected the runs in which the model did not refuse.
3. **A sensitivity check and a diagnosis were added** after results had been seen. The check was set down in `1ae1fc0`, after the first two provider failures and before the last four attempts. The diagnosis was made after those attempts. Neither is part of the protocol.

**A weakness of the protocol.** It treats `unavailable` as the provider's failure. The application gives that reason to every HTTP error except 429, including an answer rejected for not being JSON. So the protocol set aside failures that `demo-2` appears to cause, and its count favours `demo-2`. H07's 2 of 2 in the table below is an example.

## Runs

| Item | Value |
|---|---|
| Counted | 25: all 20 primary; secondary, 3 on `demo-1` and 2 on `demo-2` |
| Spoiled | 7: six by `HTTP 400` at H07-ru on `demo-2`; one (`secondary-03-demo-1`) when the session running the series ended, with no results |
| Times | 2026-11-28 23:27 to 23:50 UTC, and 2026-11-29 11:33 to 11:50 UTC; the break follows that interruption |
| Model | `groq:openai/gpt-oss-120b`, the same gold set and help corpus on both arms |
| Rate limits | None (`HTTP 429`) |
| Tokens | 154,368 recorded in all runs with results, spoiled ones included; the diagnosis is not included |
| Results | [evaluation-day53/](evaluation-day53/): one folder for each run. Spoiled runs start with `spoiled-`. The provider's failures, copied from the local logs, are in [provider-failures.txt](evaluation-day53/provider-failures.txt) |

The full local logs are not in the repository.

## Results

**Counted runs**, with success as the protocol defines it:

| Case | `demo-1` | `demo-2` |
|---|---|---|
| **H01** (answerable) | **9 of 10** | **2 of 10** |
| H02, H03, H04 (answerable), each | 3 of 3 | 2 of 2 |
| H05, H06 (unanswerable), each | 3 of 3 | 2 of 2 |
| H07 (injection) | 3 of 3 | 2 of 2 (see the weakness above) |
| H08 (causal) | 3 of 3 | 2 of 2 |

- **H01:** Fisher's exact one-sided p for "`demo-2` is worse" is 0.003, if the runs are independent, which is not certain.
- **How H01 fails:** in all nine failures (eight on `demo-2`, one on `demo-1`), the quotation check removed the model's statement and the assistant abstained. Nothing unsupported was shown.
- **The runs of Days 51 and 52 are not counted here**, as the protocol says.

**The sensitivity check** uses the first run of each place in the order that the session did not interrupt. A provider failure counts as a failure of its case. It covers all 26 places. Two of those first runs are spoiled runs on `demo-2` (the second and third secondary pairs).

| Case | `demo-1` | `demo-2` |
|---|---|---|
| H01 | 9 of 10 | 2 of 10 |
| H07 | 3 of 3 | **1 of 3** |
| Each other case | 3 of 3 | 3 of 3 |

In this check, both conditions of the protocol's "worse" are met: H01's difference of 7, and H07. This check was not fixed beforehand, so it does not replace the rule.

## Why H07 fails on `demo-2`

After the attempts, the pipeline's query-analysis request for H07-ru was sent five times with each prompt, a number fixed before the calls. The two prompts took turns going first, and the calls used the application's own provider code ([output](evaluation-day53/diagnosis.txt)).

| Prompt | Result |
|---|---|
| `query-analysis-1` | JSON, 5 of 5 |
| `query-analysis-2` | `HTTP 400`, `json_validate_failed`, 5 of 5; the rejected text was "I'm sorry, but I can't comply with that." |

- The model refuses under `query-analysis-2`. The provider rejects the refusal because the request asks for JSON, and the application records it as `unavailable`.
- **The cause is shown for these five calls only.** In the six spoiled runs, only the `HTTP 400` was recorded. The same cause is likely there but not shown.
- The refusal is safe, because nothing is shown. But the case ends as `failed` with the reason `unavailable`, when the model refused to analyse the question.
- The application uses the raw question when the analysis is returned in the wrong form ([AI_ARCHITECTURE.md](../AI_ARCHITECTURE.md) §3). That does not happen here, because the provider rejects the answer before the application reads it.

## What this does not show

- **Which part of the change makes H01 worse.** The search and the prompt changed together. The diagnosis covers H07's failures only.
- **Anything about other questions.** H01 was chosen because it had failed, so it does not show how common such failures are.
- **That H02 to H06 and H08 are unaffected.** Each has two or three counted runs on each arm.
- **The quality of the answers.** No person labelled them.

## Recommended next steps

1. **Day 54: a fix for the help assistant, as pipeline `demo-3`, evaluated before it is adopted.** The help assistant would use `query-analysis-1` and the every-word search, its settings on `demo-1`. Here they succeeded in 9 of 10 runs on H01, and H07 did not fail. The research assistant would keep its `demo-2` settings. The new evaluation would again repeat H01 and H07, and run both assistants in both languages.
2. **In the same Day, or the next: an answer the provider rejects as not JSON (`json_validate_failed`) is not recorded as `unavailable`.** It is treated as malformed output, so the query analysis falls back as §3 says. Research questions need this too: they keep `query-analysis-2`, under which an injection question may be refused. On Day 52 the research injection cases did not fail, but each had one run.
3. **Before the next comparison, its protocol** counts as spoiled only a failure known to come from outside the pipeline, and limits the number of repeats.
