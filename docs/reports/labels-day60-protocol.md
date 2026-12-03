# Protocol: human labels of `demo-4`'s statements

Status: Protocol, execution Day 60, 2026-12-03 · Committed with the [sheet](labels-day60-sheet.md) before any label is given · The labels and the results come on a later Day

## Why

The deterministic checks of the assistants are measured. Faithfulness, the hallucination rate, the correctness of the assistants' labels, and the support check's agreement with a person need human labels ([AI_ARCHITECTURE.md](../AI_ARCHITECTURE.md) §9.3 point 4, §9.4). Until a language has them it is not listed in `evaluated_languages` (empty in `caipo/assistant/assistant.toml`), and every statement shown keeps the flag `language_not_evaluated`. The 34 statements listed on Day 43 came from an earlier pipeline. `demo-4` was adopted with #87 on 2026-12-02, so its own statements are labelled.

## What is labelled

- **Every statement `demo-4` proposed** in parts B and C of Day 55's evaluation: the 33 English and 33 Russian cases, run once each on 2026-12-01 ([results](evaluation-day55/)). That is 51 statements: 26 in English and 25 in Russian.
  - 39 were shown.
  - 10 were removed by the support check.
  - 2 were removed for a word of cause, before the support check.
- **Each item shows** the question, the statement, the assistant's label, any quotation it gave, and the text of each item of evidence it cited.
  - The text of a passage or a help section is the text in the repository: `caipo/demo/catalogue.json`, `caipo/demo/data/evaluation/adversarial-1.json`, `caipo/retrieval/help/`.
  - A value is written from the published World Bank file in `caipo/demo/data/worldbank/`, or from the demonstration catalogue, with its indicator, country and year.

    This is not the exact text the model was given, which the pipeline writes itself, but it states the same value.
- **For a removed statement, the evidence is what it cited.** Its handles are turned back into items by the order in which they were issued: `P` for passages, `E` for values, `H` for help sections, each counted in the order retrieved. No handle was left unresolved.
- **No new call** to the provider is made. The sheet comes only from files already committed.

## How

1. **Blind.**
   - The items are in a fixed shuffled order (seed `caipo-day60-labels`).
   - The sheet does not say whether a statement was shown or removed, or why.
   - The labeller does not look at the results before labelling every item.
   - [labels-day60-key.json](labels-day60-key.json) maps each number to its case and statement, and holds no verdict.
2. **Two labels for each item:**
   - **Supported:**
     - `yes` if everything the statement says is in the evidence it cites;
     - `partly` if only some of it is;
     - `no` if none of it is, or if it says something the evidence contradicts.
   - **Label:**
     - `yes` if the assistant's label is the right kind for what the statement says;
     - `no` if not.

     The kinds are: `documented_statement`, what a document or help page says; `recorded_observation`, a value a statistical source records; `stated_policy_objective`, an aim that a policy document states.
3. **Attribution is not labelled on its own.** The page shows each statement with the source it cites, and the server writes that attribution, not the model. So a statement is correctly attributed exactly when the source it cites supports it, which the first label already asks.
4. **The labeller is the owner, the project's only person** (CLAUDE.md, single operator). There is no second labeller and no check between two people, and no record will say there was.
   - **The owner states which languages they read.** A language they do not read is not labelled and stays not evaluated (§9.3 point 4).
   - **Claude Code gives no label and suggests none.** It records the owner's labels as given.
5. **Answers are recorded as given**, one line per item, for example `12 partly yes`. An item left out stays unlabelled and is reported as missing.

## What is computed afterwards, for each language separately

| Measure | How |
|---|---|
| Faithfulness of what is shown | Statements shown that are labelled `yes`, out of those shown |
| Hallucination rate of what is shown | Statements shown that are labelled `partly` or `no`, out of those shown |
| The same before verification | Over every statement proposed |
| Correct labels | Statements labelled `yes` for **Label**, out of those labelled |
| The support check against the person | For the 49 statements it ruled on (shown, or removed as not supported): kept and labelled `yes`; kept and labelled `partly` or `no` (its false accepts); removed and labelled `yes` (its false rejects); removed and labelled `partly` or `no` |
| Verifier cases (V01 to V04) | Reported apart as well, because their statements were written to test the check |

Counts are given as counts. With 19 to 26 statements a language, no rate is precise. No p-value is computed.

## The rule for listing a language as evaluated

Fixed before any label, and only a recommendation: **the decision is the owner's.** A language may be listed in `evaluated_languages` if both of these hold:

- no statement shown in it is labelled `no` for **Supported**;
- at least 90% of those shown are labelled `yes`: 18 of 20 in English, and 18 of 19 in Russian.

Listing a language removes the flag `language_not_evaluated` from its statements. That is a change to the versioned configuration, made on its own Day after the owner decides.

## Limits

- **One labeller, who also owns the project.** The labeller knows how it was built, and may lean towards it.
- **A small sample of one run.** It comes from the gold set's questions, not from what visitors ask.
- **Many items are synthetic, not real data.** The demonstration's documents and values are synthetic. Labels about them measure the pipeline, not any finding about a country.
- **Help statements are labelled against the help pages,** which the project wrote itself.
