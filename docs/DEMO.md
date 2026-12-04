# Demonstrating CAIPO

Status: Demonstration guide for the delivery sprint ([ADR-0020](adr/0020-demonstrator-track.md)) · Last updated: 2026-12-04

A walk-through of 5 to 10 minutes for a professor or a reviewer, and an honest account of what is real, what is simulated, and what is future work.

## Before the demonstration

1. Set up the development environment once ([DEVELOPMENT.md](DEVELOPMENT.md), "First-time setup").
2. Start from an empty database, so that what is shown is exactly what the repository creates:

   ```sh
   docker compose up -d --wait
   uv run --env-file .env python manage.py migrate
   uv run --env-file .env python manage.py seed_demo --password "<choose one>"
   uv run --env-file .env python manage.py runserver
   ```

   Verified on 2026-11-02 on an empty database: `check`, `migrate`, and `seed_demo` together took under 3 seconds, and `/health/ready/` answered `ok`. **Rehearsed on 2026-11-04** from an empty database: `check`, `migrate`, and `seed_demo` in 6 seconds; `create_first_administrator` at a terminal, with a code from an authenticator; then every step of the table below in a browser, including a registration through the message in `data/outbox/` and an article that the Administrator published. Each gave what the table says.
   On a database seeded before 2026-11-15, running `seed_demo` again attaches the demonstration documents' synthetic texts (ADR-0025) and changes nothing else.
3. Open two browser windows: one signed in as `demo.reader@caipo.test`, one as `demo.researcher@caipo.test`. Keep a third, signed out, on `http://127.0.0.1:8000/`.
4. To show the research assistant, put a key of the model provider in `.env` first ([DEVELOPMENT.md](DEVELOPMENT.md), "The assistants"). Without one, the page says it is not configured, and the rest of the walk-through is unchanged.
5. To show the review of articles, also sign in as an Administrator with two-step verification: the one `create_first_administrator` created ([DEVELOPMENT.md](DEVELOPMENT.md)). `seed_demo` creates no Administrator, because one cannot exist without a second factor.

## The walk-through

| Minute | Show | Say |
|---|---|---|
| 0:00 | The public home page, signed out | CAIPO is a research platform for comparing AI policy and economic transformation in Turkmenistan and Uzbekistan. Its value is trust: every statement traceable, gaps visible, results reproducible. Anonymous visitors see no records. Anyone can create an account here: it reads the workspace and adds nothing, and only after its email address is verified. |
| 0:45 | Sign in as the Reader → **Overview** | The workspace at a glance. Core AI policies and contextual entries are counted separately. Layer C has no indicator for either study country, and the page says so rather than hiding it. |
| 1:30 | **Policies**, core tab, filter *Data class: Reference data* → *Strategy for the Development of Artificial Intelligence Technologies until 2030* | A real record, by metadata only: resolution RP-358 of 14.10.2024 from lex.uz, with its address and access date. Its status, *In force*, is derived from two formal events; the database has no status column. The assignment to the core corpus is provisional and gives its reason. No text of the law is held, because its rights are not decided. |
| 2:30 | **Contextual policy registry** tab → Turkmenistan's digital-economy programme | Broader material is kept apart and never counted as AI policy. Here the signing date is not recorded, because the source does not give it, so the status is honestly *No formal event recorded*. |
| 3:15 | Core tab, filter *Demonstration data* → *DEMO National Strategy for Artificial Intelligence* | The same software on synthetic data, so that every feature can be seen: AI-related provisions with their locators and quoted text. The violet label and the notice mark synthetic records on every page; the database refuses to attach them to a real country. |
| 4:15 | **Indicators** → layer B | Real World Bank values. The lines break where Turkmenistan has no value: internet use was last reported for 2016, and ICT service exports never are. The legend says how many years hold a value. Open *Show the values* for the table. The notice: these views do not show that any policy caused anything. Open one indicator: Uzbekistan's adoption of its AI strategy (2024) sits in a panel of its own above the values, on the same years, and nothing joins the two. |
| 5:00 | Layer C | No indicator recorded. The layer is reported, not dropped, and the wording is bounded: it says nothing exists *here*, not that nothing exists. |
| 5:30 | **Analysis** → *Structural change in Turkmenistan and Uzbekistan, 2010–2024* → **Check reproducibility** | A recorded, descriptive run: every input value with the release it came from, and SHA-256 fingerprints of inputs and result. Running it again on the data held now gives *Reproduced exactly*. A missing first or last value is never filled in; the row says why the change was not computed. |
| 6:30 | **Export CSV**, open it | The export carries its provenance as notes: data class, method and version, fingerprints, the release hash, and the non-causation notice. Cells are protected against spreadsheet formula injection. |
| 7:00 | **Searches** → *Formally adopted AI-focused instrument of Turkmenistan* | How absence is recorded: a search with its queries, scope, criteria, the sources examined, and a bounded outcome, *No qualifying source found*. It is not evidence that no such instrument exists. |
| 7:30 | Reader window → **Assistant** → *What share of the population of Uzbekistan used the Internet in 2024?* | An evidence-bound answer: each statement carries its label and opens its evidence, here the World Bank value with its release. The number was checked against the stored observation, and only statements that pass every check are shown. The flags say what is not known, including that no person has yet measured the checks in this language. Ask about something the evidence does not hold, and it says so instead of answering. |
| 8:15 | Researcher window → **Policies → Add a policy**: choose *Demonstration data* and *Turkmenistan* | The service refuses: demonstration records belong only to synthetic countries. Change the country to *DEMO Northland*: the policy is created, with its audit event. |
| 8:45 | **Analysis → Run an analysis**, demonstration data, layer C indicators | A new run, recorded with its fingerprints. |
| 9:00 | Reader window → **Articles → Write an article**; then the Administrator → **Article review** → open it → **Publish** | Anyone with an account can contribute an article under CC BY 4.0. Nothing is shown until a reviewer publishes it, and every article is labelled as its author's view, not evidence and not a finding of CAIPO. A decline goes back to the author with its reason. |
| 9:30 | Phone width, or dark mode | The design system: responsive, light and dark, fonts that cover Turkmen, Uzbek, and Russian. |
| 9:45 | Close with what is not there yet (below) | The research decisions are open, and the software keeps them visibly open. |

Questions it is worth being ready for:

- *How do you know a value was not altered?* Each release is identified by the SHA-256 of the files obtained, the files are checked against their manifest before being read, and observations are append-only at the database.
- *Can a researcher add an indicator?* Yes: **Indicators → Add an indicator**, with its provider, its layer, and the reason for the layer, which is provisional. Its values are never typed in: they come only from a provider's release file, imported with its SHA-256, and there is deliberately no upload page in the demonstrator ([ADR-0020](adr/0020-demonstrator-track.md) point 3).
- *Why so few real policies?* The reference records come from a bounded search, recorded as search runs. Building the full corpus is research work behind the gates (B9, B22).
- *Can it compare policy dates with indicator changes?* It shows them on the same years, side by side, on each indicator's page: the formal events of the core AI policies in one panel, the values in another, and nothing drawn between them. It computes nothing from the two, deliberately: the protocol allows such a comparison only as a correlation with a recorded design, which is not settled.
- *How far can the assistant be trusted?* Its references are structurally checked: it can cite only evidence issued for the question, and quotations and numbers are compared with what is stored. Whether a statement says what its evidence says is judged by a second model call, which is not a guarantee. The version in use passed every case of its English and Russian test sets on 2026-12-01 ([report](reports/evaluation-day55-demo-4.md)); no person has yet checked its answers, and a model's labels ([report](reports/labels-day61-model.md)) do not count as that. The assistant of the research platform, on real documents, is still future work (B14 to B16, B19, B24).

## What is real, what is simulated, what is future

### Real and working

- Two evidence-bound assistants ([ADR-0025](adr/0025-demonstrator-assistants.md)): a research assistant over the stored values and the demonstration texts, and a help assistant over the help pages, in English or Russian, with lexical retrieval, deterministic checks of references, quotations, numbers, links, and words of cause, a support check by a second model call, and a record of every interaction ([AI_ARCHITECTURE.md](AI_ARCHITECTURE.md)). They use a provider's free tier, with daily quotas.
- Contributed articles: written by a registered Reader, published or declined by a reviewer with a reason, labelled as the author's view, under CC BY 4.0 ([ADR-0022](adr/0022-contributed-articles.md)).
- Accounts with four roles and permission checks on every page and every write; sign-in with throttling; TOTP two-step verification required for Reviewers and Administrators; provisioning, registration on the site for the Reader role ([ADR-0021](adr/0021-registration-for-the-reader-role.md)), registration and sign-in with Google for Readers on a local installation ([ADR-0027](adr/0027-sign-in-with-google-for-readers.md)), email verification, password reset, and recovery of a lost second factor ([SECURITY.md](../SECURITY.md)). In development no email is sent: each message, with its link, is written to `data/outbox/`.
- The registry, and the general audit record of every change.
- Sources, documents (metadata), policies with formal events and AI-related provisions, indicators, dataset releases, observations, analysis runs, search runs, and their pages, forms, and exports ([DATA_MODEL.md](DATA_MODEL.md) §7a).
- Integrity enforced by PostgreSQL: data-class checks, append-only and delete-refusing triggers, the missing-value rule, the no-reference-text rule.
- About 5,800 automated tests, including end-to-end journeys on the seeded environment; strict type checking; import-layer contracts; CI on every pull request.

### Real data, used within its limits

- Metadata of Uzbekistan's resolution RP-358 of 14.10.2024 (lex.uz), and of Turkmenistan's resolution approving the digital-economy programme for 2026–2028 (a government news report of 2 February 2026).
- Eight World Bank indicators for Turkmenistan and Uzbekistan, 2010–2024, release of 2026-10-08, under CC BY 4.0.
- Two search runs that record the bounded searches behind these records.
- Limits: the set is a sample from a bounded search, not a verified seed list; core or contextual assignments and layer assignments are provisional working assignments; the original providers behind the World Bank's data (ITU, ILO, IMF, national offices) were not checked separately.

### Simulated

- Everything marked **Demo data**: the countries DEMO Northland and DEMO Southland, their sources, documents and the synthetic texts of eight of them, policies, provisions, indicators, observations, one search run, and one analysis run. They exist to show the software and say nothing about any real country.
- The two demonstration accounts, created by a development-only command that refuses to run unless `DEBUG` is on.

### Future work

- **Research decisions** that the gates wait for: the policy domain and its eligibility rules (B22), the study period (B8), the seed source list (B9), the indicator selection (B12), the codebook (B11), the rights policy (B7), the ethics review (B20).
- **Document ingestion**: guarded fetching, isolated parsing, extraction into segments, and passages as exact evidence (Phase 2; B4, B10, B21).
- **Research claims** with typed evidence and review (Phase 4; B13).
- **Retrieval and the AI assistant of the research platform**, over the real corpus, with an evaluation labelled by people (Phase 5). The demonstrator's assistants above are a reduced form of it, over demonstration and reference data only.
- **The public research site**, and **deployment** with backups and monitoring (Phase 6; B17, ADR-0008).

The full list, with every blocker and its status, is in [PROJECT_SPECIFICATION.md](PROJECT_SPECIFICATION.md) §10 and [EXECUTION_TRACKER.md](EXECUTION_TRACKER.md).
