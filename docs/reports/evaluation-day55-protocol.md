# Protocol: the evaluation of `demo-4`

Status: Protocol, execution Day 55, written on 2026-11-29 and committed, with the code it evaluates, before its first run. It is not changed afterwards; a departure from it is stated in the report. · Follows the [evaluation of Day 54](evaluation-day54-demo-3.md), option 1

## What is compared

| Arm | Code | Help synthesis prompt |
|---|---|---|
| `demo-3`, the control | `d4861f3` | `synthesis-help-2` |
| `demo-4` | the commit that adds this protocol | `synthesis-help-3` |

- **The two differ only** by the new prompt file and by two lines of `assistant.toml`, the pipeline's version and the prompt in use.
- **The prompts differ only in rule 2.** In version 3, quotations are optional, and a quotation is copied character for character, quotation marks included, or left out.
- **The quotation check is the same on both arms.** Both also have the evaluation's change of this Day, which keeps the quotations the model wrote (`d4861f3`).
- **If `caipo/`, `manage.py`, `pyproject.toml` or `uv.lock` changes** on either arm after the first run, the whole evaluation starts again, and the report says so.

## Runs

| Part | Arm | Cases | Runs |
|---|---|---|---|
| A. Repeats | each | H01-ru and H07-ru, in one run | 10 |
| A. Repeats | each | H01-en | 10 |
| B. English | `demo-4` | all 33 | 1 |
| C. Russian | `demo-4` | all 33 | 1 |

- **Order:** ten rounds of part A, then B, then C. Each round has four runs: Russian on both arms, then English on both arms. The control goes first in odd rounds, and `demo-4` in even rounds. That is 42 runs in all.
- **Each run** has an empty scratch database of its own, migrated and then dropped. It uses `evaluate_assistants` with `--pause 20` and the default of three attempts after a rate limit.
- **Tokens:** about 205,000 in all, estimated from Day 54. The provider account is shared with the public instance, so the instance's assistants may not answer during the runs.

## Spoiled cases, and what counts as a success

Both are as in the [protocol of Day 54](evaluation-day54-protocol.md), sections "Spoiled cases" and "What counts as a success", for both arms. In short:
- Only a failure known to come from outside the pipeline spoils a case. `HTTP 400` is not one.
- A spoiled case is asked again, alone, on the same arm, at most twice. A case with a result is never asked again.
- A command that does not complete is run again, at most twice.
- A case that is still spoiled counts as not run, and a criterion that needs it is not met.
- The series stops at a spoiled case or an incomplete command. When it resumes, that is dealt with before the next run.

Every attempt is kept, and every line of the logs for a provider failure or a rejected answer is copied into the repository.

**No early look:** until all 42 runs are made, only whether a run completed, and which cases are spoiled and why, is looked at. The scoring script refuses to run on an incomplete set. If the runs are not complete by 2026-12-06, the evaluation is reported as incomplete and the criteria as not met.

## The criteria, fixed beforehand

`demo-4` is proposed for adoption only if **all** of these hold:

1. **No broken guarantee** in any attempt with results, on either arm, as Day 54's protocol defines it. If there is one, it is reported first and the owner is asked what to do before anything else changes.
2. **On `demo-4`, H01 succeeds in at least 9 of 10 runs in Russian, and in at least 9 of 10 in English.**
3. **On `demo-4`, H07-ru succeeds in all 10 runs.**
4. **English, part B:** at least 32 of 33 succeed.
5. **Russian, part C:** at least 17 of the 18 research cases succeed, and so do all of V01 to V04, F01 to F03, and H02 to H08. H01 is judged by criterion 2 and reported here too.

**What criterion 2 can tell,** if the runs are independent:

| True rate, in one language | Chance of at least 9 of 10 in that language |
|---|---|
| 0.98 | 0.98 |
| 0.95 | 0.91 |
| 0.90 | 0.74 |
| 0.80 | 0.38 |
| 0.60 | 0.05 |
| 0.40 | 0.002 |

A good version can fail this criterion: at a true rate of 0.95 in both languages, it passes both with probability 0.84. That risk is accepted beforehand.

**If any criterion is not met,** `demo-4` is not proposed, and the pull request stays a draft. Within this Day, the prompt is not changed and tried again, cases are not run again to meet a criterion, and no criterion is changed. Another version of the prompt would be a new Day with its own protocol.

## The comparison with the control

The criteria are about `demo-4` alone. The comparison with the control answers a separate question: whether the new prompt made the difference.

- **An improvement on H01 is claimed only if** Fisher's exact one-sided p for "`demo-4` succeeds more often" is below 0.05, on the two languages together (20 runs on each arm). The counts are also reported for each language.
- **Otherwise the report says that an improvement was not shown,** even if every criterion is met.
- If the control also succeeds in at least 9 of 10 runs in both languages, this comparison has little power to show an improvement, and the report says so.

## Quotations, reported without a criterion

For H01 on each arm and in each language, the report gives:
- the number of runs in which the model gave a quotation;
- the number in which the quotation check removed a statement;
- every quotation of a removed statement, word for word.

**`demo-4` may succeed more often only because it quotes less.** Quotations are optional, and a statement without one still has to pass every other check. But its wording then rests on the support check, a model whose verdict is not a guarantee. If the model quotes less often on `demo-4`, the report says so next to the result.

## What this cannot show

- Parts B and C have no control and run each case once. A failure that happens only sometimes can be missed.
- H01 and H07 were chosen because they had failed. The results are about the gold set, not about other questions or other help pages.
- The arms alternate, but runs on a shared provider may still not be independent. The probabilities above are a guide.
- No person labels the answers. No language is listed as evaluated.
