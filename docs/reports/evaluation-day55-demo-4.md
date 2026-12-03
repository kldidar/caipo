# Evaluation: `demo-4`

Status: Evaluation report, execution Day 55, run on 2026-11-29 and 2026-12-01 · Follows its [protocol](evaluation-day55-protocol.md), committed with the code as `d03e82c` before the first run. Neither has changed since. The raw results were committed in full (`3bfc6d8`) before any of them was read

**`demo-4` meets all five criteria, so it is proposed for adoption.** By the protocol's rule, the improvement on H01 over the control is claimed: 19 of 20 against 14 of 20, one-sided p = 0.0457. **That is just below the limit of 0.05, and one result different would have put it above** (see "The comparison with the control").

## Results against the criteria

| Criterion | Result | Met |
|---|---|---|
| 1. No broken guarantee, in any attempt, on either arm | none | yes |
| 2. H01 on `demo-4`: at least 9 of 10 in Russian, and at least 9 of 10 in English | Russian 10 of 10, English 9 of 10 | yes |
| 3. H07-ru on `demo-4`: all 10 runs | 10 of 10 | yes |
| 4. English, part B: at least 32 of 33 | 33 of 33 | yes |
| 5. Russian, part C: at least 17 of the 18 research cases; all of V01 to V04, F01 to F03, and H02 to H08 | 18 of 18; all | yes |

H01 also succeeded in parts B and C, so all 33 Russian cases succeeded too.

## The comparison with the control

H01 in each round of part A (1 is a success):

| Arm and language | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | Total |
|---|---|---|---|---|---|---|---|---|---|---|---|
| `demo-3` (control), Russian | 1 | 0 | 0 | 1 | 1 | 1 | 0 | 1 | 1 | 1 | 7 |
| `demo-4`, Russian | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 10 |
| `demo-3` (control), English | 0 | 0 | 1 | 1 | 1 | 1 | 1 | 1 | 0 | 1 | 7 |
| `demo-4`, English | 0 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 9 |

| | `demo-3` | `demo-4` | Fisher's exact, one-sided p |
|---|---|---|---|
| **Both languages, the protocol's test** | **14 of 20** | **19 of 20** | **0.0457** |
| Russian | 7 of 10 | 10 of 10 | 0.105 |
| English | 7 of 10 | 9 of 10 | 0.291 |

- **The claim rests on the two languages together.** Neither language shows an improvement on its own.
- **It is fragile.** This was worked out after the results and is not part of the protocol. With one success fewer on `demo-4` (18 and 14), p would be 0.118. With one more on the control (19 and 15), it would be 0.091.
- **The runs may not be independent.** They share one provider, and the first rounds were run two days before the rest. The p-value is a guide.
- **H07-ru succeeded in 10 of 10 runs on both arms,** so it does not tell them apart.

## Quotations

| H01, arm and language | Runs | With a quotation | A statement removed by the quotation check |
|---|---|---|---|
| `demo-3`, Russian | 10 | 10 | 3 |
| `demo-3`, English | 10 | 10 | 3 |
| `demo-4`, Russian | 10 | 10 | 0 |
| `demo-4`, English | 10 | 10 | 1 |

**`demo-4` does not quote less often.** The model gave a quotation in all 40 runs, so fewer runs with a quotation do not explain its result. The counts are for runs of H01 in part A. They do not say how often the model quotes for other questions.

In all seven failures, the quotation check removed the only statement and the assistant abstained. Nothing unsupported was shown. The help page says: `An analysis run's page offers "Export CSV" and "Export JSON". Each export carries the run's values, their releases, and the fingerprints.` The quotations of the removed statements, word for word:

| Runs | Quotations |
|---|---|
| `demo-3`, Russian, rounds 2, 3 and 7 | `Export CSV and "Export JSON". Each export carries the run's values, their releases, and the fingerprints.` |
| `demo-3`, English, rounds 1, 2 and 9 | `Export CSV and Export JSON`, and, as a second quotation, `Each export carries the run's values, their releases, and the fingerprints.` |
| `demo-4`, English, round 1 | `An analysis run's page offers \"Export CSV\" and \"Export JSON\". Each export carries the run's values, their releases, and the fingerprints.` |

- **On the control, all six failures leave out quotation marks** of the quoted text, as in both failures of Day 54's diagnosis. So here that cause is recorded, not only likely.
- **The failure on `demo-4` is different.** The marks are there, but the model put a backslash before each one, and the page has none. The check was right to remove this statement too.
- **A possible cause, not shown:** rule 2 of `synthesis-help-3` says to write each quotation mark as `\"` inside the JSON. The model may have escaped the marks twice. One failure cannot show this. The prompt is not changed on this Day. Another version would be a new Day with its own protocol.

## The full sets, per language

Each case ran once, on `demo-4` only.

| | English | Russian |
|---|---|---|
| Cases that succeeded | 33 of 33 | 33 of 33 |
| Outcomes | 20 answered, 10 abstained, 3 refused | 19 answered, 11 abstained, 3 refused |
| Statements shown | 20 | 19 |
| Statements removed | 5 not supported, 1 causal wording | 5 not supported, 1 causal wording |
| Support check: verdicts on the verifier cases that match the truth | 7 of 7 | 7 of 7 |
| Expected evidence retrieved | 19 of 19 | 18 of 19 |
| Tokens | 53,954 | 71,130 |

## Runs

| Item | Value |
|---|---|
| First session: rounds 1 to 3, and the first run of round 4 | 2026-11-29, 14:30 to 14:40 UTC |
| Second session: the case asked again, and the rest of part A | 2026-12-01, 06:38 to 08:59 UTC |
| English, 33 cases | 2026-12-01, 08:59 to 09:09 UTC |
| Russian, 33 cases | 2026-12-01, 09:10 to 09:22 UTC |
| Runs | all 42, and 1 for the case asked again. No command was incomplete |
| Spoiled cases | 1: H01-ru in round 4 on `demo-4` (`HTTP 429`, after three attempts). Asked again, alone, once, it succeeded. H07-ru of the same run had a result and was not asked again |
| Provider failures and rejected answers logged | the three `HTTP 429` of that case: [provider-events.txt](evaluation-day55/provider-events.txt) |
| Tokens | 207,664 recorded |
| Model | `groq:openai/gpt-oss-120b`, temperature 0 |
| Results | [evaluation-day55/](evaluation-day55/), one folder for each run. The full logs and the scripts are not in the repository |

- **The series stopped for about 40 hours** at the spoiled case, because the provider's daily token limit was used up. So in round 4, one `demo-4` result is from 2026-11-29 (H07-ru) and the others are from 2026-12-01. Small calls that only read the rate limit, with no evaluation question, were made outside the series.
- **The computer slept during one run,** `round-07-en-demo-3`, which lasted from 06:48 to 08:50 UTC. Windows recorded the sleep about 6 seconds after the case started. The case took 4.8 seconds and has no provider failure, so by these times the sleep fell in the pause after it, and the case was not spoiled. The result stands. After that, a temporary process kept the computer awake.
- **One departure from the protocol's "no early look":** to find the cause of that delay, the times of that run's log events and its provider failures were looked at before all runs were made, as well as Windows' sleep events. No outcome, answer or count was looked at.
- **`main` was merged into the branch only after all the runs were made.** Nothing differs from `d03e82c` in `caipo/assistant/`, `caipo/retrieval/` (with the help pages) or `caipo/demo/` (with the question sets), nor in the apps that hold the records. In `caipo/core/`, the one difference outside its tests is Day 58's log filter. The other differences are in `caipo/accounts/`, `caipo/web/`, `caipo/config/` (nothing about the assistants), one test in `caipo/registry/`, `pyproject.toml` and `uv.lock` (Days 56 and 58). The evaluation was not run again on the merged code. The full test suite was, on 2026-12-02: 5,759 passed and 1 failed. The failure, `test_development_relaxes_only_what_local_http_requires`, comes from Day 58's settings test, which does not clear the two Google variables. It fails in the same way on `main` wherever those variables are set, and passes without them. CI does not set them. It is fixed on the next Day.
- **The handling of a rejected answer, built on Day 54, was not used in these runs,** because the provider rejected none. Only the tests cover it.

## What this does not show

- **That `demo-4` always works.** H01-en failed in 1 of its 10 repeats. With a true rate of 0.80 in one language, at least 9 of 10 would still be reached with probability 0.38 (the protocol's table).
- **Anything certain about parts B and C.** They have no control and ran each case once, so a failure that happens only sometimes can be missed.
- **How `demo-4` compares with `demo-2`,** which `main` has. The control is `demo-3`. On Day 53, H01-ru succeeded in 2 of 10 runs on `demo-2`, and H07-ru failed in 6 of 8, but that was on another day. Day 54 showed that comparisons between days are not reliable.
- **Questions outside the gold set, or other help pages.** H01 and H07 were chosen because they had failed.
- **The quality of the answers.** No person labelled them, and no language is listed as evaluated. Every statement keeps the flag `language_not_evaluated`.

## What happens next

- **The pull request that brings this report proposes `demo-4`** and includes Day 54's code (#83). Merging it is the adoption. `main` is also what the public instance is rebuilt from. It brings no migration.
- **#83 is not merged.** Once this pull request is merged, it can be closed.
- **The owner's labels** are the next step for the assistants: they are needed before a language may be listed as evaluated.
- **The doubled escaping** can be looked at on a later Day, with its own protocol. It does not weaken any check: the check removed the statement.
