# Execution Tracker

Status: Progress record, updated with every execution Day · Last updated: 2026-11-23

This file records progress: what is done, what is waiting, and what comes next. **It decides nothing.** Requirements, phases, gates, blocker status, research rules, and architecture decisions are set by [PROJECT_SPECIFICATION.md](PROJECT_SPECIFICATION.md), the Accepted ADRs, [RESEARCH_PROTOCOL.md](RESEARCH_PROTOCOL.md), and the other documents listed in [CLAUDE.md](../CLAUDE.md). Where this file disagrees with them, they govern and this file is corrected. The rules for working with it are in [CLAUDE.md](../CLAUDE.md), "Execution workflow". It is the only progress tracker.

Statuses: **DONE** (completed and verified), **PARTIAL**, **IN PROGRESS**, **AWAITING OWNER MERGE**, **BLOCKED** (waiting for a named prerequisite or decision), **NOT STARTED** (nothing prevents it), **DEFERRED** (postponed on purpose), **REMOVED** (crossed out, with the reason).

## 0. Delivery sprint (2026-10-30 to 2026-11-06)

On 2026-10-30 the project owner changed how CAIPO is completed (two mandates of that date):

- **Who.** The project owner is the sole owner, operator, and researcher. There is no second reader, no reviewer other than the owner, and no technical team. Engineering, documentation, and bounded source discovery are delegated to Claude Code. The owner's only routine step is to review and merge pull requests; Claude Code never merges.
- **Goal.** A complete, working, polished CAIPO demonstrator for a university professor: a functional Django backend and a distinctive, premium, accessible interface, with seeded data, transparent provenance, and professional documentation.
- **Deadline.** **2026-11-06, 23:59 Asia/Tashkent.**
- **How.** [ADR-0020](adr/0020-demonstrator-track.md) (accepted when the owner merges Day 2) sets the demonstrator track: reduced forms of `sources`, `policies`, `indicators`, and `research` built ahead of the research gates, every record classed `demonstration` (synthetic, synthetic countries only) or `reference` (real public metadata and openly licensed values), metadata only for legal texts, provisional classifications labelled as such. No gate changes status and no blocker closes.

Sprint days are calendar milestones. Execution Days (§5) keep their own sequential numbers.

| Sprint day | Date | Milestone | Execution Days |
|---|---|---|---|
| 1 | Fri 2026-10-30 | Mandate and plan recorded; design system and application shell | 2, 3 (DONE) |
| 2, 3 | Sat 2026-10-31, Sun 2026-11-01 | No execution Day ran: the work waited for the merges of #29 and #30, made on 2026-11-01 | — |
| 4 | Mon 2026-11-02 | Sources and policies, backend and pages together: core corpus and contextual registry, provenance, seed data | 4 |
| 5 | Tue 2026-11-03 | Indicators in three layers, country comparison, charts, coverage | 5 |
| 6 | Wed 2026-11-04 | Research workspace: reproducible analysis runs, search runs, exports | 6 |
| 7 | Thu 2026-11-05 | Polish, accessibility, responsive layout, journey tests, defects | 7 |
| — | Fri 2026-11-06 | Clean-setup verification, README with screenshots, demonstration script, final limitations | 8 |

**Re-plan of 2026-11-02.** Two calendar days passed without a merge, so the plan was compressed: the backend and the pages of sources and policies are one Day (former Days 4 and 5), and every later Day moves up by one. The delivery Day runs on the deadline day itself, so it has no buffer; each Day's pull request may be stacked on the one before it.

**Close-out of 2026-11-04.** Fourteen execution Days were delivered and merged before the deadline, each with the four required checks passing on its merge commit; the last, `ec02751`, ran `4972 passed`. Every item of the owner's acceptance list is met (§12), and the whole walk-through of [DEMO.md](DEMO.md) was rehearsed in a browser from an empty database (Day 14). Day 15 closes the sprint's records. What remains is the post-sprint queue (§5) and the owner's decisions (§10); none of them blocks the demonstration. No gate changed status and no blocker closed: the research decisions that Phase 2 waits for are as open as on 2026-10-30.

**Addition of 2026-11-03.** After trying the demonstrator, the owner asked for two things it did not have: registration on the site, with read-only access at once, and articles that registered people send for the owner's review before publication. Day 11 builds registration ([ADR-0021](adr/0021-registration-for-the-reader-role.md)); Day 12 builds contributed articles ([ADR-0022](adr/0022-contributed-articles.md)), under the licence the owner chose the same day, CC BY 4.0 (Q-15).

Fri 2026-11-06 is the buffer for review, CI, and merges. A Day whose pull request is not merged by its sprint day does not stop the next one: during the sprint, the next Day's branch may be based on the open pull request (ADR-0020 point 17).

## 1. Verified repository state

Verified on 2026-11-26, after the owner's merge of #78.

| Item | Value | How verified |
|---|---|---|
| `origin/main` | `2d7d103`, the merge of #84 (Day 56), after `98768ba` (#82, Day 53), `f8809ed` (#81, Day 52's evaluation completed), `b51489b` (#80, Day 52's first part), `a907547` (#79, Day 51), `c2f5927` (#78, Day 50), `160476d` (#77, the record of Days 47 to 49), `e0e60c0` (#76, Days 47 to 49), `a1791b7` (#75, Day 47's first part), `de018bb` (#74, Day 46), `2fd66ce` (#73, Days 44 and 45), `54be41d` (#72, Day 43), `2bbf6cd` (#71, Day 42), `647f174` (#70, Day 41), `17dc847` (#69, Day 40), `f4c32fd` (#68, Day 39), `1357e42` (#67, Day 38), `fdd711c` (#66, Day 37), `1cd970f` (#65, Day 36), `d8c8bf5` (#64, Day 35), `0e75354` (#63, Day 34), `6313cbc` (#62, Day 33), `7762ef8` (#61, Day 32), `744abaa` (#60, Day 31), `04c8cb1` (#59, Day 30), `a67ca89` (#58, Day 29), `6802027` (#57, Day 28), `932980e` (#56, Day 27), `03fcd50` (#55, Day 26), `91c75f9` (#54, Day 25), `630c4ab` (#53, Day 24), `bda7f80` (#52, Day 23), `d00774b` (#51, Day 22), `3a95b93` (#50, Day 21), `331be04` (#49, Day 20), `855faca` (#48, Day 19), `8466dd0` (#47, Day 18), `e3ba938` (#45, Day 17), `26c0839` (#44, Day 16), `bf9c441` (#43, Day 15), `ec02751` (#42, Day 14), `6806c72` (#41, Day 13), `efd4c6b` (#40, Day 12), `be8fb08` (#39, Day 11), `bcb9806` (#38, Day 10), `c66e2d4` (#37, Day 9), `2f42d68` (#36, Days 5 to 8), `9e5e9ea` (#31, Day 4), `5ba91c8` (#30, Day 3), and `7904e36` (#29, Day 2) | `git fetch`; `gh pr view 36` |
| CI on the merges | `7904e36`: run 41352450005, all four checks passed, `4494 passed in 522.91s`. `5ba91c8`: run 41353530141, all four checks passed, `4511 passed in 642.12s`. `9e5e9ea`: run 41405637271, all four checks passed, `4674 passed in 631.67s`. `2f42d68`: run 41409027896, all four checks passed, `4787 passed in 682.99s`. `c66e2d4`: run 41413845532, all four checks passed, `4787 passed in 677.49s`, test job 712 s of its new 1,500 s. `bcb9806`: run 41426022585, all four checks passed, `4807 passed in 684.88s`, test job 721 s. `be8fb08`: run 41669533592, all four checks passed, `4876 passed in 692.82s`. `efd4c6b`: run 41672940236, all four checks passed, `4961 passed in 655.30s`. `6806c72`: run 41772648126, all four checks passed, `4966 passed in 704.52s`. `ec02751`: run 41777689388, all four checks passed, `4972 passed in 745.79s`. `bf9c441`: run 41795974119, all four checks passed, `4972 passed in 714.04s`. `26c0839`: run 41972775585, all four checks passed, `4972 passed in 575.94s`. `e3ba938`: run 41984739241, all four checks passed, `4972 passed in 707.04s`. `8466dd0`: run 41988443568, all four checks passed, `4972 passed in 706.69s`. `855faca`: run 41991928669, all four checks passed, `4972 passed in 580.53s`. `331be04`: run 42036369267, all four checks passed, `4972 passed in 656.30s`. `3a95b93`: run 42041869066, all four checks passed, `5065 passed in 559.74s`. `d00774b`: run 42114738914, all four checks passed, `5086 passed in 739.01s`. `bda7f80`: run 42522827588, all four checks passed, `5086 passed in 741.64s`. The first scheduled weekly dependency audit ran on `bda7f80` on 2026-11-09 and passed (run 42629353857). `630c4ab`: run 43018301564, all four checks passed, `5086 passed in 634.78s`. `91c75f9`: run 43020266659, all four checks passed, `5117 passed in 620.11s`. `03fcd50`: run 43021941715, all four checks passed, `5156 passed in 737.09s`. `932980e`: run 43031428978, all four checks passed, `5156 passed in 754.77s`. `6802027`: run 43051667938, all four checks passed, `5156 passed in 639.32s`. `a67ca89`: run 43427778744, all four checks passed, `5156 passed in 659.16s`. `04c8cb1`: run 43430570098, all four checks passed, `5159 passed in 617.40s`. `744abaa`: run 43461141150, all four checks passed, `5159 passed in 749.31s`. `7762ef8`: run 43478590483, all four checks passed, `5163 passed in 625.45s`. `6313cbc`: run 43482931611, all four checks passed, `5163 passed in 726.17s`. `0e75354`: run 43705907086, all four checks passed, `5163 passed in 586.44s`. `d8c8bf5`: run 43877518982, all four checks passed. `1cd970f`: run 43916130243, all four checks passed, `5187 passed in 593.16s`. `fdd711c`: run 43924774894, all four checks passed, `5215 passed in 621.38s`. `1357e42`: run 44169336988, all four checks passed, `5267 passed in 727.38s`. `f4c32fd`: run 44177512758, all four checks passed, `5362 passed in 655.99s`. `17dc847`: run 44698169611, all four checks passed, `5391 passed in 655.28s`. `647f174`: run 44764803726, all four checks passed, `5407 passed in 625.39s`. `2bbf6cd`: run 44799217029, all four checks passed, `5423 passed in 657.23s`. `54be41d`: run 45063048911, all four checks passed, `5455 passed in 761.22s`. `2fd66ce`: run 45166053542, all four checks passed, `5465 passed in 615.80s`. `de018bb`: run 45171354931, all four checks passed, `5501 passed in 587.27s`. `a1791b7`: run 45233997576, all four checks passed, `5515 passed in 669.50s`. `e0e60c0`: run 45573782365, all four checks passed, `5517 passed in 764.13s`. `160476d`: run 45578561271, all four checks passed, `5517 passed in 658.53s`. `c2f5927`: run 45781838844, all four checks passed, `5521 passed in 668.74s`. `a907547`: run 45863896350, all four checks passed, `5521 passed in 772.76s`. `b51489b`: run 46025615411, all four checks passed, `5527 passed in 759.69s`. `f8809ed`: run 46201448819, all four checks passed, `5527 passed in 649.30s`. `98768ba`: run 46263607936, all four checks passed, `5527 passed in 754.99s`. `2d7d103`: run 46294726194, all four checks passed, `5534 passed in 790.98s` | `gh run view`; job logs |
| Pull requests | 82 merged, and one closed without merging: #46, opened from the spike's branch `spike/c1-job-isolation`, whose code is never merged (ADR-0011). #1 to #31, #36 to #45, and #47 to #82 and #84 were merged into `main`. **#32 to #35 were merged into the branches they were stacked on** (`feat/sources-policies`, `feat/indicators`, `feat/research-workspace`, `feat/polish-quality`), not into `main`, on 2026-11-02 between 07:20 and 07:23 UTC; no CI ran on them, because CI runs only for pull requests into `main`. #36 brought Days 5 to 8 to `main`, merged as `2f42d68`. #40 was built on #39 and opened against `main`; its squash merge restored two tracker rows that Day 12 had deleted and Day 11 had added, which Day 13 deletes again (§11). #50 was opened against `main` carrying #49's commit; after #49's merge it was brought up to date with `main` by a merge commit (`5feb953`), and its squash merge `3a95b93` is identical to that head (`git diff 5feb953 3a95b93` is empty), as #49's merge `331be04` is to its head `82c0260`. #51's merge `d00774b` is identical to its head `8435246`; its first CI run failed Code quality on an import contract, fixed in that head (Day 22). #52's merge `bda7f80` is identical to its head `084c68e`. #53, #54, and #55 were merged identical to their heads (`59d39b2`, `23f0c5a`, `13c5cde`); #55 was built on #54 and brought up to date with `main` before its merge. #56 was opened by the owner from the pushed branch (the agent's attempt failed on a network timeout) and merged identical to its head `bed10e5`. #57 was merged identical to its head `60b940c`. #58 was merged identical to its head `4dbd352`. #59 was brought up to date with `main` by the owner and merged identical to that head `49e0f21`. #60 was merged identical to its head `1c20f01`. #61 and #62 were brought up to date with `main` by the owner and merged identical to those heads (`181605a`, `12c9000`). #63 was merged identical to its head `66f1e02`; #64 to #72 identical to theirs (`15ffb4f`, `854caca`, `d39b982`, `d53d0be`, `d653f8d`, `f865d91`, `b902d57`, `3b4d8eb`, `87a8936`, `cd78da1`); #74 was brought up to date with `main` after #73's merge, and its merge `de018bb` is identical to that head `9d28343`. #75 was merged identical to its head `0f51919`, #76 to its head `cf6ae69`, #77 to its head `00720bd`, #78 to its head `0c7086a`, #79 to its head `e33e826`, and #80 to its head `bbf44c9`. #80 was merged before Day 52's evaluation was complete, and its description wrongly said the full diff had been read; a comment there corrects it, and the merged diff was read on 2026-11-29, except the two results JSON files, which were checked with a script. #81 was merged identical to its head `df46236`, #82 to its head `bd56ec9`, and #84 to its head `4b2972e`. Open: #83 (Day 54, a draft) and the one that changes this file (Day 57) | `gh pr list`; merge bases |
| Protection of `main` | Ruleset "Protect main": pull request required, the four checks required with strict status checks, no bypass | GitHub API, 2026-10-30 |
| Phase and gate | Phase 1. Gate READY for Phase 1, NOT READY for Phase 2 and later. Unchanged by ADR-0020 | [PROJECT_SPECIFICATION.md](PROJECT_SPECIFICATION.md) §10 (authoritative) |
| CI time headroom | The test job took 480 s to 738 s in the 25 successful runs from 2026-10-24 to 2026-11-02; runs of the same 4,494 tests ranged from 480 s to 699 s. Its limit was 900 s; Day 9 raises it to 1,500 s with the owner's approval (§9) | Job start and end times of those runs (`gh run view`) |

## 2. Historical completed work

Work done before execution Days existed has **no Day numbers**.

| Work | Evidence | Outcome |
|---|---|---|
| Foundation documents, development environment, ADR ratification, Django foundation, CI, identity, authentication core, TOTP | 9 direct commits to `main`, `9ea0e61` to `bd7b50a`, 2026-10-01 to 10-03 ([CONTRIBUTING.md](../CONTRIBUTING.md), "History of direct commits to `main`") | Base of Phase 1 |
| Account lifecycle, password reset | #1 to #3 | ADR-0015, ADR-0016 built |
| Recovery from a lost second factor | #4 to #10 | ADR-0017, all six increments built |
| Audit foundation, registry | #11 to #15 | ADR-0018 Increment 1; ADR-0019 Increments 2 and 3 built |
| Diagnostic of 2026-10-20 and its fixes | #16 to #21 | M1 to M4, L1 to L9, I7 fixed or resolved; I1 to I6 open ([report](reports/caipo-full-diagnostic-2026-10-20.md) §20.3) |
| Product Excellence Blueprint | #22, #23 | A proposal; its decisions P-1 to P-14 are open, except as §9 records |
| B22 working model, provisional pilot defaults, pilot clarifications | #24 to #26 | Recorded in the protocol; B22 and O-1 to O-11 stay open |
| Full audit and master roadmap | Prepared on 2026-10-28; accepted by the project owner on 2026-10-30 | Package A1 |
| H1, documentation corrections | #27, merged as `aa51d21` | Package H1 |
| A2, research governance decision pack | Prepared on 2026-10-30 in a terminal session | Its questions are §10. Q-1 and Q-6 answered on 2026-10-30 (§9) |

**Moved from CLAUDE.md on 2026-11-06 (Day 23), as written there.** ADR-0019 Increment 2 was started by the project owner on 2026-10-12, and Increment 3 on 2026-10-20. "At the start of Increment 3 the project owner decided four points: the succession lock of ADR-0018 point 23 also serializes changes of an institution's valid-to date and creations that name a successor, and marking a name locks its institution's row; a name's text is at most 500 characters; the kind of a name is held by a database check as well as by the service; and the Increment 2 tests that described Increment 2 itself are extended, except the one that said the registry package mentions no institution, which is retired."

**Evidence held outside this repository.** These exist only in Claude Code session transcripts on the owner's machine, and are to be placed in the store that package A4 designates: the B8 options brief (2026-10-27), the source-feasibility memos (2026-10-27 and 10-28), and the full audit (2026-10-28). The 2026-10-28 memo also records a process incident: full legal texts were downloaded against the metadata-only rule and then deleted, and the findings that relied on them are marked unverified. None of this evidence is a research finding of the study, and none of it is used as a reference record under ADR-0020 without being found again and verified.

## 3. Overall progress

Counted from the packages in §4. No percentage is estimated.

| Measure | Count |
|---|---|
| Master-roadmap packages | 56 (57 listed, of which G1 is REMOVED) |
| Sprint packages (S1 to S8) | 8 |
| DONE | 29: S1 to S8, and 21 of the master roadmap (A1, A3, A4, A5, B4 as a working basis, C1, C2, C4, D0, D6, E1, E3, F2 and F4 in their demonstrator forms, G2, G3, H1, H2, H3, H4, H6) |
| AWAITING OWNER MERGE | 0 |
| Master-roadmap packages IN PROGRESS | 3 (A2, B1, B12) |
| Sprint packages NOT STARTED or BLOCKED on another sprint package | 0 |
| Master-roadmap packages PARTIAL | 6 (A6, E2, E4, F1, G4, J1; §4.2 and §12 say what is missing) |
| Master-roadmap packages BLOCKED | 23 |
| DEFERRED | 3 (G6, G7, I1) |
| Owner decisions pending | 0 in §10; the research path waits on the owner's own work (§11) |

Recounted on 2026-11-05 from the tables in §4 (Day 21): the counts above had not followed the packages that Days 16 to 20 moved. The 56 master-roadmap packages are 11 DONE, 3 AWAITING OWNER MERGE, 3 IN PROGRESS, 5 PARTIAL, 31 BLOCKED, and 3 DEFERRED. After the merges of #49 and #50 (Day 22): 14 DONE, 1 AWAITING OWNER MERGE (F1), 3 IN PROGRESS, 5 PARTIAL, 1 NOT STARTED (I1, no longer blocked by C2), 29 BLOCKED, and 3 DEFERRED. With Day 23's pull request open: 14 DONE, 3 AWAITING OWNER MERGE (H2 to H4), 3 IN PROGRESS, 6 PARTIAL (F1 added), 1 NOT STARTED, 26 BLOCKED, and 3 DEFERRED. After the merge of #52 and with Day 24's pull request open: 17 DONE, 3 IN PROGRESS, 6 PARTIAL, 26 BLOCKED, and 4 DEFERRED (I1 added by Q-17). After the merges of #53 to #55 (Day 27): 21 DONE, 3 IN PROGRESS, 6 PARTIAL, 23 BLOCKED, and 3 DEFERRED.

## 4. Roadmap and sprint classification

### 4.1 Sprint packages

The owner's mandates of 2026-10-30 add these packages. Each is built under [ADR-0020](adr/0020-demonstrator-track.md), except S2, which is Phase 1 interface work on existing pages.

| ID | Package | Class | Status | Day |
|---|---|---|---|---|
| S1 | Record the mandate, the sprint plan, ADR-0020, and the single-operator facts | MUST | **DONE** (#29, `7904e36`) | 2 |
| S2 | Design system and application shell: tokens, typography, navigation, signed-in home, every existing page restyled; accessibility target (G4, provisional) | MUST | **DONE** (#30, `5ba91c8`) | 3 |
| S3 | Sources and policies backend: Source, Document (metadata only), Policy, AI-related provisions, formal events, corpus assignment; permissions, services, selectors, audit; seed command | MUST | **DONE** (#31, `9e5e9ea`) | 4 |
| S4 | Policy research pages: core corpus and contextual registry kept apart, lists, filters, detail, provenance, forms; bounded discovery of reference metadata for the two study countries | MUST | **DONE** (#31, `9e5e9ea`; merged into Day 4) | 4 |
| S5 | Indicators: three layers, series, releases, observations; openly licensed provider snapshot; comparison with server-rendered charts; coverage and missingness per layer and country | MUST | **DONE** (#32 into its stack branch; on `main` by #36, `2f42d68`) | 5 |
| S6 | Research workspace: reproducible descriptive analysis runs with fingerprints, search runs, CSV and JSON exports with methodology notes | MUST | **DONE** (#33 into its stack branch; on `main` by #36, `2f42d68`) | 6 |
| S7 | Polish and quality: responsive layout, accessibility checks, empty, error, and loading states, journey tests, defects | MUST | **DONE** (#34 into its stack branch; on `main` by #36, `2f42d68`) | 7 |
| S8 | Professor-ready delivery: clean-setup check, README with screenshots, architecture overview, 5 to 10 minute demonstration script, implemented / simulated / future list | MUST | **DONE** (#35 into its stack branch; on `main` by #36, `2f42d68`; [DEMO.md](DEMO.md)) | 8 |

### 4.2 Master roadmap

The master roadmap of 2026-10-28 with every package's status and its sprint class: **MUST** (needed by the deadline), **SHOULD** (fits after the core journeys work), **POST** (after the deadline: research-grade work behind the gates, production hardening, optional work). A POST class removes no requirement: each package keeps its status and prerequisites. **Executor**: *Day*, a Claude Code execution Day; *Owner*, the project owner, who is also the researcher (§9); *External*, a person outside the project.

#### A. Owner decisions and prerequisites

| ID | Package | Class | Status | Waits for | Executor |
|---|---|---|---|---|---|
| A1 | Accept the audit baseline | — | **DONE** | — | Owner |
| A2 | Research governance decisions | POST | IN PROGRESS: Q-1 to Q-8 answered (§9); Day 18 records Q-2, Q-3, Q-5, and Q-8 in the protocol | The remaining OPEN points of the protocol (O-1 to O-11), decided as the pilot proceeds | Owner, then Day |
| A3 | Blueprint §9.2 decisions (at least P-1, P-11, P-13, P-14) | SHOULD | **DONE**: P-13 (2026-10-30), and P-1, P-11, P-14 decided by the owner on 2026-11-11 (§9) | — | Owner |
| A4 | Store for research working records outside this repository | POST | **DONE**: the private repository `kldidar/caipo-research`, created by the owner on 2026-11-05; version 0 of the terminology lists is in it | — | Owner |
| A5 | Phase 1 exit, or its residual items | SHOULD | **DONE** (#49, `331be04`): the owner declared the exit met on 2026-11-05 (Q-11); its residual item, D0, is done | — | Owner, then Day |
| A6 | Housekeeping: old backups (I6), merged branches, local `main`, leftover worktrees, Dependabot | POST | PARTIAL: on 2026-11-11, with the owner's word item by item (Q-14), 26 merged worktrees, 32 local branches, 11 older backups (the latest full one kept after a restore test), and 6 scratch databases were removed. Deleting the merged branches on GitHub was refused by the agent's permission check; the owner can run the command given on 2026-11-11. The owner's local `main` is behind `origin/main` | The owner: remote branches, `git pull` | Owner |

#### B. Research and policy-source methodology

All research work; the owner does it as the researcher. None is needed for the demonstrator, which labels its classifications provisional (ADR-0020 point 8).

| ID | Package | Class | Status | Waits for | Executor |
|---|---|---|---|---|---|
| B1 | Languages, scripts, readers, pilot terminology lists (O-5) | POST | IN PROGRESS: languages, scripts, readers, and the re-check interval decided (§9); version 0 of five lists (Day 19). The owner's first check of the Turkmen, Russian, and English lists, all six entries `agree`, recorded on 2026-11-11 from the owner's answers (`kldidar/caipo-research` `53f1c56`). Blind re-check sheets prepared on 2026-11-13 (`1f20212`); the re-check is due on 2026-11-18 or later. A reader of Uzbek is sought | The owner's re-check from 2026-11-18; a reader of Uzbek | Owner |
| B2 | Run and report the §3.8 pilot | POST | BLOCKED | B1 | Owner |
| B3 | Decide O-1 to O-3 and O-5 to O-10; O-4 after B20 | POST | BLOCKED | B2, A2 | Owner |
| B4 | B8 period design | POST | **DONE** as a working basis, 2010 to 2024 (#47, `8466dd0`); B8 stays open for the research questions (O-11) and O-6 | — | Owner |
| B5 | O-11: revise RQ1 to RQ4 | POST | BLOCKED | B3, B4 | Owner |
| B6 | Close B22 under its confirmed gate | POST | BLOCKED | B1 to B5, B20 (F-15), O-10 | Owner, then Day |
| B7 | B9: inclusion criteria and verified seed list | POST | BLOCKED | B6 | Owner |
| B8 | B10: scanned-share sample and OCR decision | POST | BLOCKED | A recorded right to keep sample files (Q-8) | Owner, Day |
| B9 | B7: rights policy, project-data licence, removal procedure | POST | BLOCKED | A competent rights reviewer (Q-8) | External, Owner |
| B10 | B12: indicator selection and layer assignment | POST | BLOCKED | B6, B9 | Owner |
| B11 | B11 codebook, B23 decision, English prohibited-wording list | POST | BLOCKED | B6. Q-1 is answered: the owner writes the list | Owner |
| B12 | B13 team and B20 ethics review | POST | DEFERRED for B20: the owner withdrew the enquiry to an institution on 2026-11-15 (§9); B20 stays open and blocks Phase 4. B13: the team is one person (§9); the self-review rule still needs confirming | The owner's later choice of a reviewer | Owner, External |

#### C. Data model and ingestion readiness

| ID | Package | Class | Status | Waits for | Executor |
|---|---|---|---|---|---|
| C1 | Shared B4/B21 spike (job system and worker isolation) | POST | **DONE** (#44, `26c0839`): [report](reports/spike-c1-job-system-and-isolation.md) | — | Day |
| C2 | Decide ADR-0004 and ADR-0011 | POST | **DONE** (#45, `e3ba938`): both accepted by the owner on 2026-11-05 (Q-16) | — | Day, Owner |
| C3 | DATA_MODEL, specification, AI_ARCHITECTURE amendments for F-1 to F-16 | POST | BLOCKED | B3, B6 | Day |
| C4 | ADR for the source of a registry name or date, and a preferred name (I3) | POST | **DONE** for the source (#55, `03fcd50`, ADR-0023, accepted on 2026-11-11). A preferred name is not decided; it would need an ADR of its own | — | Day, Owner |
| C5 | Phase 2 gate marked READY | POST | BLOCKED | B6, B7, B8, B9, C2, C3 | Owner, Day |

#### D. Backend implementation

| ID | Package | Class | Status | Waits for | Executor |
|---|---|---|---|---|---|
| D0 | Account-administration pages (disable, enable, grant and revoke roles) | SHOULD | **DONE** (#50, `3a95b93`) | — | Day |
| D1 | Phase 2, research-grade: sources, documents, ingestion, fetch guard, parsing, review, rights | POST. A metadata-only demonstrator form is S3 | BLOCKED | C5 | Day |
| D2 | Phase 3, research-grade: policies and indicators | POST. Demonstrator forms are S3, S5 | BLOCKED | D1; B11, B12, B23 | Day |
| D3 | Phase 4, research-grade: claims, evidence, reviews, SearchRun, AnalysisRun | POST. Demonstrator forms of SearchRun and AnalysisRun are S6; claims are not built | BLOCKED | D2; B13, B20 | Day |
| D4 | Phase 5: retrieval, search, assistant, evaluation | POST | BLOCKED | D3; B14, B15, B16, B19, B24; ADR-0003, ADR-0006 | Day |
| D5 | Phase 6, research-grade: comparisons and export | POST. Demonstrator forms are S5, S6 | BLOCKED | D4; B17, B7 | Day |
| D6 | Reader of the audit record (I4) | SHOULD | **DONE** (#54, `91c75f9`): `/administration/audit/`, read-only, for a verified Administrator (`AUDIT_READ`), as ADR-0018 foresaw | — | Day |

#### E. Interface and user journeys

| ID | Package | Class | Status | Waits for | Executor |
|---|---|---|---|---|---|
| E1 | Design foundation on the existing pages (P-13) | MUST, as S2 | **DONE** (#30) | — | Day |
| E2 | Browser checks of the existing pages (diagnostic §12, items 1 to 7) | MUST, within S7 | PARTIAL: on 2026-11-11 (Day 28) every page reachable by link was crawled as an anonymous visitor, a Reader, a Researcher, and a verified Administrator (162 pages), at 1280, 768, and 390 CSS px, in light and dark: no axe-core violation and no horizontal scroll of a page. Charts now keep a readable width on a phone and scroll sideways in their frame. The checks that need an authenticator in hand are not done | Checks that need the owner's authenticator are the owner's | Day, Owner |
| E3 | Interface text style guide (P-14) | POST | **DONE** (#54, `91c75f9`): [INTERFACE_TEXT.md](INTERFACE_TEXT.md), with a test of its rules on cause and on absence; the prohibited-wording list (B11) stays the owner's and is added to that test when it exists | — | Day |
| E4 | Journeys J1 to J9, workspace and public pages | MUST for the workspace journeys of S3 to S6; POST for the public site | PARTIAL: the workspace journeys are built and tested end to end (`test_journeys.py`); the public site is not | The public site needs P-2 and B7 | Day |

#### F. Analysis and reproducibility

| ID | Package | Class | Status | Waits for | Executor |
|---|---|---|---|---|---|
| F1 | FR-42 shared time axis, with the non-causation notice and the wording check | SHOULD, within S6 if time allows | PARTIAL (#51, `d00774b`): FR-42 (a) to (c) are met on each indicator's page. (d), the prohibited-wording check, waits for the English list the owner writes (B11); a narrower guard on the panel's own words is tested meanwhile | (d): B11 | Day |
| F2 | AnalysisRun with observation counts | MUST, as S6 (demonstrator form) | **DONE** in the demonstrator form (#33, #36) | — | Day |
| F3 | Corpus manifest, data snapshot, rebuild test (FR-61, NFR-05) | POST | BLOCKED | D1, B7 | Day |
| F4 | Coverage per country and layer on every comparison | MUST, as S5 | **DONE** in the demonstrator form (#32, #36) | — | Day |

#### G. Security, testing, accessibility, performance

| ID | Package | Class | Status | Waits for | Executor |
|---|---|---|---|---|---|
| G1 | Coverage measurement, or correct CONTRIBUTING | — | **REMOVED**: H1 corrected CONTRIBUTING | — | — |
| G2 | Scheduled dependency audit, or Dependabot alerts | POST | **DONE** (#49, `331be04`): a weekly run of the existing audit, approved on 2026-11-05 (Q-13); its first scheduled run, on 2026-11-09, passed (run 42629353857) | — | Day |
| G3 | CI time headroom | SHOULD: the sprint adds tests | **DONE** (#37, `c66e2d4`): test job limit 900 s → 1,500 s, by a stated rule. Sharding not needed yet | — | Day |
| G4 | Accessibility target and checks (P-1) | MUST, within S2 and S7 | PARTIAL: WCAG 2.2 AA is the decided target (P-1, 2026-11-11). Automated checks on every page (Day 28: 162 pages, three widths, both themes, WCAG 2.0 to 2.2 A and AA and best practice), contrast, reflow at 320 CSS px, and the accessibility tree are checked (§9); no person other than the owner has used the pages with a screen reader | — | Day |
| G5 | Phase 2 security tests (fetch guard, parser limits) | POST | BLOCKED | D1 | Day |
| G6 | First performance measurements (NFR-07) | POST | DEFERRED | Real data | Day |
| G7 | Optional: database check for L5; `pre-commit` | POST | DEFERRED | An owner decision, if ever wanted | Day |

#### H. Documentation

| ID | Package | Class | Status | Waits for | Executor |
|---|---|---|---|---|---|
| H1 | Documentation corrections | — | **DONE** (#27, `aa51d21`) | — | Day |
| H2 | One source for status (K9) | POST | **DONE** (#52, `bda7f80`): this file is the only progress record; CLAUDE.md, the specification, ARCHITECTURE.md, and README.md point to it, and the ADR index is the only list of ADR statuses | — | Day |
| H3 | Freeze the diagnostic report; decide where I1 to I6 are tracked | POST | **DONE** (#52, `bda7f80`): frozen as of 2026-11-06; I1, I2, I5 under I2, I3 under C4, I4 under D6, I6 under A6 | — | Day |
| H4 | Recorded self-review in every pull request (K7) | SHOULD | **DONE** (#52, `bda7f80`): `.github/pull_request_template.md` holds the self-review and the local checks, each with its own result | — | Day |
| H5 | Blueprint revision: §10 order, core and contextual journeys, layers A to C | POST. The demonstrator pages keep core and contextual material and the three layers apart (ADR-0020) | BLOCKED | A2 | Day |
| H6 | The execution tracker and the CLAUDE.md workflow rules | — | **DONE** (#28, `ac32fc8`; CI as in §1) | — | Day |

#### I. Deployment and release

All POST: the demonstrator runs locally (ADR-0020 point 3).

| ID | Package | Class | Status | Waits for | Executor |
|---|---|---|---|---|---|
| I1 | B17 and ADR-0008 | POST | DEFERRED by the owner on 2026-11-11 (Q-17): CAIPO stays local for now. The [comparison](reports/deployment-options-2026-11.md) and ADR-0008's concrete proposal (Day 24) are ready for when the owner revisits it; prices are to be checked again then On 2026-11-14 the owner asked for a free public instance of the demonstrator only: [ADR-0024](adr/0024-public-demonstration-instance.md), Proposed, Day 34. ADR-0008 stays Proposed for the research platform | The owner's decision to deploy | Owner, Day |
| I2 | Production hardening (diagnostic I1, I2, I5) | POST | BLOCKED | I1 | Day |
| I3 | Release images, image scan, tags | POST | BLOCKED | I1 | Day |
| I4 | Backups with a restore test, monitoring, runbooks, rollback | POST | BLOCKED | I1 | Day |
| I5 | PostgreSQL collation and locale decided | POST | BLOCKED | I1; before any research data is kept from D1 | Owner, Day |

#### J. Acceptance

| ID | Package | Class | Status | Waits for | Executor |
|---|---|---|---|---|---|
| J1 | Acceptance audit at each completion milestone | MUST for the demonstrator (within S8, against the owner's final acceptance list); POST for the research milestones | PARTIAL: the demonstrator is checked against the owner's acceptance list in §12, again on 2026-11-11 for its accessibility and layout (Day 28) | — | Day |

**Critical path of the sprint.** S1 → S3 → S4; S1 → S5; S3 and S5 → S6 → S7 → S8. S2 runs in parallel from the start. **Critical path of the research build** (unchanged, after the sprint): A2 → B1 → B2 → B3 → (B4 → B5) → B6 → C3 → C5 → D1, with B20 before B6 (F-15) and C1 → C2 before C5.

## 5. Execution Days

A Day is one unit of work by Claude Code, with one coherent deliverable and written acceptance criteria. The counter started with Day 1 on 2026-10-30. A Day's number is fixed when it starts.

### Days started

| Day | Objective | Packages | Started | Status | Pull request |
|---|---|---|---|---|---|
| 1 | Reconcile the project state; establish this tracker and the workflow rules | H6 | 2026-10-30 | **DONE**: merged as `ac32fc8`; CI run 41084731032 passed all four checks; `4494 passed` | #28 |
| 2 | Record the delivery mandate, the sprint plan, and ADR-0020 | S1 | 2026-10-30 | **DONE**: merged as `7904e36`; CI run 41352450005 passed all four checks; `4494 passed` | #29 |
| 3 | Design system, application shell, home page | S2, E1 | 2026-10-30 | **DONE**: merged as `5ba91c8`; CI run 41353530141 passed all four checks; `4511 passed` | #30 |
| 4 | Sources and policies: backend, pages, seed data | S3, S4 | 2026-11-02 | **DONE**: merged as `9e5e9ea`; CI run 41405637271 passed all four checks; `4674 passed` | #31 |
| 5 | Indicators in three layers, comparison, coverage | S5, F4 | 2026-11-02 | **DONE**: merged into `feat/sources-policies` by #32, brought to `main` by #36 as `2f42d68`; CI run 41409027896 passed all four checks; `4787 passed` | #32 |
| 6 | Analysis runs, search runs, exports | S6, F2 | 2026-11-02 | **DONE**: merged into `feat/indicators` by #33, brought to `main` by #36 as `2f42d68`; CI run 41409027896 passed all four checks; `4787 passed` | #33 |
| 7 | Polish, accessibility, journey tests | S7, E2, G4 | 2026-11-02 | **DONE**: merged into `feat/research-workspace` by #34, brought to `main` by #36 as `2f42d68`; CI run 41409027896 passed all four checks; `4787 passed` | #34 |
| 8 | Professor-ready delivery: README with screenshots, demonstration guide, clean-setup check | S8, J1 (demonstrator) | 2026-11-02 | **DONE**: merged into `feat/polish-quality` by #35, brought to `main` by #36 as `2f42d68`; CI run 41409027896 passed all four checks; `4787 passed` | #35 |
| 9 | CI headroom, sprint records, acceptance check | G3, J1 | 2026-11-02 | **DONE**: merged as `c66e2d4`; CI run 41413845532 passed all four checks; `4787 passed` | #37 |
| 10 | Translatable refusal messages, reflow at 400 % zoom, accessibility tree | G4 | 2026-11-02 | **DONE**: merged as `bcb9806`; CI run 41426022585 passed all four checks; `4807 passed` | #38 |
| 11 | Registration on the site for the Reader role, and where development messages go | Owner request of 2026-11-03 | 2026-11-03 | **DONE**: merged as `be8fb08`; CI run 41669533592 passed all four checks; `4876 passed` | #39 |
| 12 | Contributed articles, published after review | Owner request of 2026-11-03 | 2026-11-03 | **DONE**: merged as `efd4c6b`; CI run 41672940236 passed all four checks; `4961 passed` | #40 |
| 13 | A page to add an indicator; tracker corrections after the merges of Days 11 and 12 | J1 (acceptance list, item B) | 2026-11-03 | **DONE**: merged as `6806c72`; CI run 41772648126 passed all four checks; `4966 passed` | #41 |
| 14 | Final delivery check: a rehearsal of the demonstration from an empty database, refreshed screenshots, and the defect it found | J1 | 2026-11-04 | **DONE**: merged as `ec02751`; CI run 41777689388 passed all four checks; `4972 passed` | #42 |
| 15 | Sprint close-out: the records of Day 14 and of the owner's check, statements made stale by Days 11 to 14, and the sprint's summary | J1, H1 | 2026-11-04 | **DONE**: merged as `bf9c441`; CI run 41795974119 passed all four checks; `4972 passed` | #43 |
| 16 | The C1 spike: job system and worker isolation (B4, B21), with its report | C1 | 2026-11-04 | **DONE**: merged as `26c0839`; CI run 41972775585 passed all four checks; `4972 passed`. The spike's code is on the branch `spike/c1-job-isolation` (`82f4de6`), never merged | #44 |
| 17 | ADR-0004 and ADR-0011 rewritten as accepted; B4 and B21 closed; the documents that described them as open brought up to date | C2 | 2026-11-05 | **DONE**: merged as `e3ba938`; CI run 41984739241 passed all four checks; `4972 passed` | #45 |
| 18 | The study period, the binding closure gate for B22, and the pilot's rights checks, recorded in the protocol | A2, B4 | 2026-11-05 | **DONE**: merged as `8466dd0`; CI run 41988443568 passed all four checks; `4972 passed` | #47 |
| 19 | Terminology lists for the pilot: languages, scripts, readers, and the re-check interval recorded; version 0 of five lists, with references, prepared for the private store | B1 | 2026-11-05 | **DONE**: merged as `855faca`; CI run 41991928669 passed all four checks; `4972 passed`. Version 0 of the lists pushed to `kldidar/caipo-research` after the owner created it | #48 |
| 20 | A weekly run of the dependency audit (Q-13); the Phase 1 exit recorded (Q-11) | G2, A5 | 2026-11-05 | **DONE**: merged as `331be04`; CI run 42036369267 passed all four checks; `4972 passed` | #49 |
| 21 | Account-administration pages: every account listed; on an account's page its role history, granting and revoking a role with a reason, disabling and enabling | D0 | 2026-11-05 | **DONE**: merged as `3a95b93`; CI run 42041869066 passed all four checks; `5065 passed` | #50 |
| 22 | Formal policy events and indicator values on a shared time axis (FR-42): on each indicator's page, the core AI policies' events of the same countries in a panel of their own above the values, with the non-causation notice and a table of every event | F1 | 2026-11-05 | **DONE**: merged as `d00774b`; CI run 42114738914 passed all four checks; `5086 passed` | #51 |
| 23 | Status in one place (H2), the diagnostic report frozen (H3), and a pull request template with the self-review (H4); CLAUDE.md "Current phase" reduced to its rules, as the owner approved | H2, H3, H4 | 2026-11-06 | **DONE**: merged as `bda7f80`; CI run 42522827588 passed all four checks; `5086 passed` | #52 |
| 24 | Deployment options compared (law on storing personal data, servers abroad and in Uzbekistan, email, domain, backups) and ADR-0008 revised into a concrete proposal, for the owner's decision Q-17 | I1 | 2026-11-11 | **DONE**: merged as `630c4ab`; CI run 43018301564 passed all four checks; `5086 passed`. The owner then chose to stay local (Q-17) | #53 |
| 25 | The audit record page (D6), the interface text guide (P-14), WCAG 2.2 AA confirmed (P-1); housekeeping (Q-14) | D6, E3, A3, A6 | 2026-11-11 | **DONE**: merged as `91c75f9`; CI run 43020266659 passed all four checks; `5117 passed` | #54 |
| 26 | Where a registry name or date comes from (ADR-0023, P-11) | C4, A3 | 2026-11-11 | **DONE**: merged as `03fcd50`; CI run 43021941715 passed all four checks; `5156 passed` | #55 |
| 27 | The tracker after the merges of Days 24 to 26 | — | 2026-11-11 | **DONE**: merged as `932980e`; CI run 43031428978 passed all four checks; `5156 passed` | #56 |
| 28 | Charts readable on a phone; an acceptance crawl of every page for accessibility and layout | E2, G4, J1 | 2026-11-11 | **DONE**: merged as `6802027`; CI run 43051667938 passed all four checks; `5156 passed` | #57 |
| 29 | The tracker after Day 28; the first check of the term lists recorded and the blind re-check sheets prepared (in `kldidar/caipo-research`) | B1 | 2026-11-13 | **DONE**: merged as `a67ca89`; CI run 43427778744 passed all four checks; `5156 passed` | #58 |
| 30 | The source form says what a source needs when it refuses one (found when the registry's sources were entered) | C4 | 2026-11-13 | **DONE**: merged as `04c8cb1`; CI run 43430570098 passed all four checks; `5159 passed` | #59 |
| 31 | The tracker after Days 29 and 30 | — | 2026-11-13 | **DONE**: merged as `744abaa`; CI run 43461141150 passed all four checks; `5159 passed` | #60 |
| 32 | A name's source and its dates are separate, described groups on the entry page (the day a source was read had been entered as a valid-from date) | C4, G4 | 2026-11-13 | **DONE**: merged as `7762ef8`; CI run 43478590483 passed all four checks; `5163 passed` | #61 |
| 33 | How CAIPO is built: who decides what, and that an AI coding agent writes the software, in the README for a reader from outside | H | 2026-11-13 | **DONE**: merged as `6313cbc`; CI run 43482931611 passed all four checks; `5163 passed` | #62 |
| 34 | ADR-0024 proposed (a public demonstration instance on free hosting, Render and Neon) and ADR-0025 proposed (an evidence-bound assistant and a help assistant in the demonstrator); the application plan to 2027-01-14; the tracker after Days 31 to 33 | I1, D4 | 2026-11-14 | **DONE**: merged as `0e75354`; CI run 43705907086 passed all four checks; `5163 passed` | #63 |
| 35 | ADR-0006, ADR-0024, and ADR-0025 accepted, with CLAUDE.md; the free-provider spike, which chooses Groq `openai/gpt-oss-120b` ([report](reports/spike-day35-free-providers.md)) | D4, I1 | 2026-11-15 | **DONE**: merged as `d8c8bf5`; CI run 43877518982 passed all four checks | #64 |
| 36 | Demonstration documents get their synthetic text as Segments, append-only and hashed, with a trigger that refuses them on reference documents (ADR-0025 point 4) | D4 | 2026-11-15 | **DONE**: merged as `1cd970f`; CI run 43916130243 passed all four checks; `5187 passed` | #65 |
| 37 | Retrieval: chunks of demonstration Segments and help sections, full-text and trigram search fused by rank; the help corpus of seven pages (ADR-0025 point 5) | D4, H | 2026-11-16 | **DONE**: merged as `fdd711c`; CI run 43924774894 passed all four checks; `5215 passed` | #66 |
| 38 | The assistants' foundation: the append-only interaction record, the provider interface with Groq and a fake, the input guard, `ASSISTANT_ASK`, and daily quotas; the tracker after Days 35 to 37 | D4 | 2026-11-16 | **DONE**: merged as `1357e42`; CI run 44169336988 passed all four checks; `5267 passed` | #67 |
| 39 | The deterministic checks of the assistants' answers, the records of an answer, Passages, the versioned prompts, and the provisional list of causal wording | D4 | 2026-11-18 | **DONE**: merged as `f4c32fd`; CI run 44177512758 passed all four checks; `5362 passed` | #68 |
| 40 | The pipeline of an answer: analysis, evidence with handles (lexical search, and a structured query of reference observations), evidence verification and abstention, synthesis, the checks of Day 39, the support check, Passages and citations | D4 | 2026-11-18 | **DONE**: merged as `17dc847`; CI run 44698169611 passed all four checks; `5391 passed` | #69 |
| 41 | The research assistant's page, with the evidence panel for each statement; the cap of three model calls an answer (ADR-0025 point 7) | D4, E4 | 2026-11-20 | **DONE**: merged as `647f174`; CI run 44764803726 passed all four checks; `5407 passed` | #70 |
| 42 | The help panel at the bottom right of every workspace page, sent with HTMX (vendored, `htmx.org` 2.0.11); the help pages, public; the help assistant's answers with links to help sections, and its fixed reply | D4, E4 | 2026-11-20 | **DONE**: merged as `2bbf6cd`; CI run 44799217029 passed all four checks; `5423 passed` | #71 |
| 43 | The evaluation of both assistants (ADR-0025 point 10): a gold set of 33 cases in English and in Russian, an adversarial corpus of four hostile documents, the command `evaluate_assistants`, and the report per language | D4, G | 2026-11-22 | **DONE**: merged as `54be41d`; CI run 45063048911 passed all four checks; `5455 passed` | #72 |
| 44 | A public page about CAIPO (`/about/`): the study, what is real and what is synthetic, the assistants and their evaluation, and how CAIPO is built; links to it from the home page and a new footer on every page. The design pass: every page reachable by link, as an anonymous visitor, a Reader, and a Researcher, at 1280 and 390 px in both themes, checked with axe-core 4.10.2; the three faults it found are fixed (the help button's contrast in dark mode, a page without a heading, link spacing) | E1, E4 | 2026-11-23 | **DONE**: merged as `2fd66ce`, with Day 45; CI run 45166053542 passed all four checks; `5465 passed` | #73 |
| 45 | A public page of guarantees (`/guarantees/`): 19 guarantees in three groups, each with the tests that prove it, linked to their source; a test checks that every test named exists | H | 2026-11-23 | **DONE**: merged as `2fd66ce`, with Day 44; CI run 45166053542 passed all four checks; `5465 passed` | #73 |
| 46 | The public demonstration instance (ADR-0024), built and checked locally: the container image (gunicorn, whitenoise; non-root; no migration at start), the instance settings, the client address from Render's proxy, registration and password reset closed, the shared account's refusals, the notice to visitors and the retention of questions (B19), `seed_demo --researcher-password`, and the owner's runbook [INSTANCE.md](INSTANCE.md) | I1 | 2026-11-23 | **DONE**: merged as `de018bb`; CI run 45171354931 passed all four checks; `5501 passed` | #74, built beside #73 at the owner's request for larger steps, and brought up to date with `main` after #73's merge |
| 47 | The deployment, with the owner: Render web service `caipo` and a Neon database in Frankfurt; `migrate` and `seed_demo` from the owner's machine; the external checks (health, HTTPS redirect, HSTS, security headers, the notice, closed registration and reset, the shared account shown) pass. **The forged-header measurement fails** with one proxy: a forged entry is never read, but the address counted is one of several proxies'. So the number of proxies comes from Render's settings (`CAIPO_TRUSTED_PROXY_COUNT`, 1 when unset), to be measured again; and the shared account is throttled by source only, since its published password let anyone lock it for every visitor. The link is not given out until the measurement passes | I1 | 2026-11-23 | **DONE**: #75 merged as `a1791b7` and #76 as `e0e60c0` (CI run 45573782365, all four checks passed, `5517 passed`). **The forged-header measurement passes** (2026-11-25, 08:25 UTC): 22 failed sign-ins, each with a different forged `X-Forwarded-For`, were refused as wrong 20 times and as too many on the 21st and 22nd; a forged `CF-Connecting-IP` was refused by Cloudflare (403) | #75, #76 |
| 48 | Feature freeze, from use of the live instance: every page linked from `/`, `/about/`, `/guarantees/`, `/help/`, and `/login/` opened anonymously (12) and as the shared Reader (66): none failed, the slowest 1.6 s after waking (25 s). **The research assistant failed on the live instance** ("could not answer just now", in 1.2 s), while the same image called Groq successfully from Claude Code's machine with the development key. The cause was not recorded anywhere: the provider's HTTP status or network error is now logged (`assistant.provider_failed`), and a network error names its cause | J1 | 2026-11-25 | **DONE**: merged as `e0e60c0`, with Days 47 and 49. On the instance the new log line named the cause: Groq answers `HTTP 401` to the instance's key (2026-11-25 08:14 UTC), while the development key works. The owner replaces `GROQ_API_KEY` in Render (§11) | #76 |
| 49 | The facts checked: every factual sentence of `/about/` against the repository (eight World Bank indicators for Turkmenistan and Uzbekistan, 2010 to 2024, in `caipo/demo/data/worldbank`; 33 cases per language on 22 November 2026, and no invented reference, link, causal wording, value for a gap, or followed injection, in the evaluation report; more than 5,000 tests, 5,515 on `a1791b7`); the README brought up to date (26 ADRs, two proposals; the assistants, the page of guarantees, the instance) | J1 | 2026-11-25 | **DONE**: merged as `e0e60c0`, with Days 47 and 48 | #76 |
| 50 | The support check judges support only (`support-check-2`): a statement need not name its source, which the server shows beside it, and one that presents a source's assertion as established is still not supported. Evaluated again in English and Russian ([report](reports/evaluation-day50-support-check-2.md)): English answerable research cases answered 8 of 8 (6 on Day 43), outcomes as expected 32 of 33 (30); Russian 30 of 33 (30), the help assistant 4 of 4; no true statement removed by the support check; every scripted unsupported statement and attack removed; no guarantee broken. The scoring of a recorded gap counted the "100" of "per 100 people": corrected, with a test. Also verified: the instance's assistant answers after the owner replaced its key (2026-11-25; Uzbekistan's mobile subscriptions of 2024, as in the snapshot) | D4, G | 2026-11-26 | **DONE**: merged as `c2f5927`; CI run 45781838844, all four checks passed, `5521 passed` | #78 |
| 51 | The synthesis prompts, version 2 (`synthesis-research-2`, `synthesis-help-2`): a recorded gap is worded "records no value for", no handle is written in a statement's text, dates are written in the question's language, and the form of a help quotation is shown. Evaluated again ([report](reports/evaluation-day51-synthesis-2.md)): English 33 of 33 cases as expected, every answerable case answered, none failed; Russian 30 of 33 as before, the flaws of form of Day 43 gone. A trial of `query-analysis-2` (alternative words joined by "or") was not kept: Russian retrieval needs a change to the search itself | D4, G | 2026-11-26 | **DONE**: merged as `a907547`; CI run 45863896350, all four checks passed, `5521 passed` | #79 |
| 52 | Russian retrieval in the search itself: a translated question finds a text holding any of its words, each its own plain query (`translated_any_word`, pipeline `demo-2`); `query-analysis-2` gives the key words in English in full, with their common alternatives. English unchanged: 33 of 33 as expected. Russian research cases ([report](reports/evaluation-day52-russian-retrieval.md)): 18 of 18 as expected (15 on Day 51), answerable 8 of 8 (5), expected evidence 14 of 14 (12); R08-ru and R09-ru find their articles. All 33 Russian cases, from two runs combined: 32 as expected (30). **Help answerable 3 of 4 (4):** H01-ru was answered in 2 of 4 runs, cause not known. No guarantee broken; 34% more tokens; an unanswerable question now retrieves texts that do not answer it, and still abstains. #80 was merged before the evaluation was complete; `b51489b`, CI run 46025615411, all four checks passed, `5527 passed` | D4, G | 2026-11-26 | **DONE**: completed by #81, merged as `f8809ed`; CI run 46201448819, all four checks passed, `5527 passed` | #80, #81 |
| 53 | Whether Day 52's change affects the Russian help assistant: `demo-1` and `demo-2` compared, by a [protocol](reports/evaluation-day53-protocol.md) committed before the first run ([report](reports/evaluation-day53-help-retrieval.md)). **Incomplete, so its rule is not applied:** 25 of 26 counted runs. H01-ru, whose part is complete, succeeded in 9 of 10 runs on `demo-1` and 2 of 10 on `demo-2`. H07-ru failed with `HTTP 400` in 6 of its 8 runs on `demo-2` and in none of 3 on `demo-1`; in five diagnostic calls made afterwards, the cause was a refusal under `query-analysis-2` that the provider rejected as not JSON. No guarantee broken. Departures, stated in the report: results seen at 22 runs, the series closed early, and a sensitivity check and a diagnosis added afterwards. No code changed | D4, G | 2026-11-29 | **DONE**: merged as `98768ba`; CI run 46263607936, all four checks passed, `5527 passed` | #82 |
| 56 | The redesign the owner asked for on 2026-11-29. The masthead stays on one line on a wide screen, with the records, the administration pages, and the account's pages in menus. The type, colours, cards, buttons, public home, sign-in, and account pages are new. An illustrated character at the bottom right opens the help assistant for an account that may ask it, and for anyone else is a link to the help pages. No permission, page, or colour of the data classes or charts changes. Days 54 and 55 are recorded on their own branches. Day 56 runs beside them because Day 55 waits for the provider's daily token limit and the two change different files of `caipo/` | E1, E4, G4 | 2026-11-29 | **DONE**: merged as `2d7d103`; CI run 46294726194, all four checks passed, `5534 passed` | #84 |
| 57 | [ADR-0027](adr/0027-sign-in-with-google-for-readers.md) proposed, at the owner's request: registration and sign-in with Google, for Readers, in development only. Only documents change; nothing is built while it is Proposed. It runs beside Day 55, which waits for the provider's daily token limit, because it changes no code | C4, D0 | 2026-11-30 | BLOCKED: the owner's acceptance of ADR-0027 (§10) | The pull request that changes this file |

### Planned Days

**Renumbering on 2026-10-30.** The Days planned in #28 as Days 2 to 11 left the numbered queue and are kept, unnumbered, as the post-sprint queue below. **Renumbering on 2026-11-02.** Former Days 4 and 5 are one Day (4); later Days move up by one (§0).

| Day | Sprint day | Objective | Packages | Ready when |
|---|---|---|---|---|

**The application plan of 2026-11-15** (the owner's decision, §9). It replaces the post-sprint queue below until 2027-01-14. Days are numbered provisionally; the pace is about two Days a day. On 2026-11-18 the pipeline was split in two, its deterministic checks first (Day 39), and the later Days renumbered by one. Its aim is a demonstrator that a reader from outside can open and test, with its flagship verified. Nothing here closes a blocker or changes a gate.

| Day | Week | Objective | Packages | Ready when |
|---|---|---|---|---|
| 35 | 1 | Spike: at least two free-tier providers compared on schema-valid output, English and Russian answers, limits, and data terms; the choice recorded (ADR-0025 point 10) | D4 | Done (§5, Days started) |
| 36 | 1 | Demonstration texts as Segments (demonstrator form, a database check against reference documents). The help corpus moved to Day 37, whose app owns it | D4 | Done (§5, Days started) |
| 37 | 2 | `retrieval`: chunks from Segments and help sections, full-text and trigram search, tests; the help corpus | D4, H | Done (§5, Days started) |
| 38 | 2 | `assistant`: the append-only interaction records, the provider interface and the fake provider, the input guard and the quotas | D4 | Started 2026-11-16 (§5, Days started) |
| 39 | 2 | The deterministic checks of §6.2 (handles, labels, quotes, numbers, markup, causal wording), uncertainty flags, the records of an answer, Passages, and the versioned prompts | D4 | Done (§5, Days started) |
| 40 | 2–3 | The pipeline: analysis, evidence assembly with handles, evidence verification and abstention, synthesis, the checks of Day 39, the support check, Passages and citations recorded | D4 | Done (§5, Days started) |
| 41 | 3 | The research assistant's page, with the evidence panel for each statement | D4, E4 | Done (§5, Days started) |
| 42 | 3 | The help panel at the bottom right of every workspace page | D4, E4 | Done (§5, Days started) |
| 43 | 4 | Evaluation: gold sets in English and Russian for both assistants, refusals, abstentions, prompt-injection and verifier attacks; the report per language, in the repository | D4, G | Done (§5, Days started) |
| 44 | 5 | Design pass on every page; a public page that tells what CAIPO is | E1, E4 | Done (§5, Days started) |
| 45 | 5 | A page of guarantees: each with the test or database rule that enforces it | H | Done (§5, Days started) |
| 46 | 6 | The instance (ADR-0024): container image, instance settings, the shared account's refusals, the notice to visitors | I1 | Done (§5, Days started) |
| 47 | 6 | Deployment on Render and Neon with the owner; the forged-header measurement before anyone is given the link | I1 | Done (§5, Days started) |
| 48 | 7 | Feature freeze: fixes found by use of the live instance | J1 | Done (§5, Days started) |
| 49 | 7 | The facts on the site and in the README checked against the repository; the owner's project description is checked when the owner gives it | J1 | Done (§5, Days started) |
| 50 | after | The support check judges support only, evaluated again in both languages (Day 43, next step 1) | D4, G | Done (§5, Days started) |
| 51 | after | The synthesis prompts, version 2, evaluated again (Day 43, next step 2) | D4, G | Done (§5, Days started) |
| 52 | after | Russian retrieval: a translated question finds a text holding most of its words (Day 43, next step 3) | D4, G | Done (§5, Days started) |
| 53 | after | Whether Day 52's change affects the Russian help assistant (Day 52, next step 1) | D4, G | Done (§5, Days started) |
| 54 | after | A fix for the Russian help assistant as pipeline `demo-3`, evaluated before it is adopted, and an answer the provider rejects as not JSON treated as malformed output (Day 53, next steps 1 and 2) | D4, G | Day 53 |
| 56 | after | The redesign: one-line navigation, a new look for every page, and the assistant as a character (the owner's request, §9) | E1, E4, G4 | Done (§5, Days started) |
| 57 | after | ADR-0027 proposed: registration and sign-in with Google, for Readers (the owner's request, §9) | C4, D0 | Started 2026-11-30 (§5, Days started) |
| 58 | after | Registration and sign-in with Google, built as ADR-0027 decides | C4, D0 | ADR-0027 accepted |

Cut first if time runs short: Russian (the assistants answer in English only), then Day 45. The deployment is not cut.


**Post-sprint queue (unnumbered).** Recording the research governance decisions (A2, when Q-2 to Q-5, Q-7, Q-8 are answered); the job-system and isolation spike (C1, Q-9); the Blueprint revision (H5); the ADR-0004 and ADR-0011 decisions (C2); the Phase 1 exit and account-administration pages (A5, D0, Q-11); status consolidation and the self-review practice (H2 to H4, Q-12); CI reliability (G2, G3, Q-13); the ADR for registry name sources (C4); then the research-grade phases behind their gates.

## 6. Checklists

### Day 4: sources and policies, backend and pages

- [x] `sources` and `policies` in their layers, with the data class on every record, database checks, delete-refusing triggers, and append-only policy events
- [x] Services that require `RESEARCH_CONTRIBUTE`, validate, write, and audit in one transaction; selectors that require `WORKSPACE_READ`; formal status derived, never stored
- [x] Pages: policies with the core corpus and the contextual registry on separate tabs, filters, coverage by country; policy page with derived status, events, provisions, provenance, and forms; sources and their documents; creation forms
- [x] Development-only `seed_demo`: demonstration data of two synthetic countries, and verified reference metadata for Uzbekistan and Turkmenistan
- [x] Tests: services, permissions, data-class rules, database rules, pages, seed command
- [x] Visual check at desktop and phone width
- [ ] Full suite; complete diff review; pull request; exact-head CI

Acceptance: no demonstration record can belong to a real country or a reference record to a synthetic one; no text of a reference document can be stored; no policy status is stored; every change is audited; all checks pass on the exact head.

Days 5 to 8 get full checklists when they start; their deliverables are in §4.1.

## 7. Active and pending pull requests

| Pull request | Day | Head | Status |
|---|---|---|---|
| The pull request that changes this file | 57 | Reported in the pull request | Awaiting CI and the owner's decision on ADR-0027 (§10) |

## 8. Blockers and dependencies

Authoritative status: [PROJECT_SPECIFICATION.md](PROJECT_SPECIFICATION.md) §10 for blockers, [RESEARCH_PROTOCOL.md](RESEARCH_PROTOCOL.md) §3.5 to §3.7 for O-1 to O-11 and F-1 to F-16, and §4 of this file for I1 to I6 of the [diagnostic report](reports/caipo-full-diagnostic-2026-10-20.md), which is frozen as of 2026-11-06 (packages I2, C4, D6, A6). This table only points to them, and says what each blocks.

| Open items | Blocks publication of research results | Blocks ingestion of source material | Blocks production deployment | Blocks the demonstrator |
|---|---|---|---|---|
| ~~B4, B21 (job system, isolation)~~ | Closed on 2026-11-05 (ADR-0004, ADR-0011 accepted). Phase 2 still demonstrates the isolation requirements again against its deployed configuration | — | — | — |
| B7 (rights policy) | Yes | Yes | Yes | No: legal texts are metadata only; reference values come only from openly licensed providers |
| B8, B22, O-1 to O-11, F-1 to F-16 | Yes | Yes | — | No: classifications are labelled provisional |
| B9 (seed list), B10 (OCR) | Yes | Yes | — | No: reference records are a labelled sample, not a seed list |
| B11, B12, B23 | Yes | — | — | No: indicator choice and layer assignment are labelled provisional |
| B13, B20 | Yes | — | — | No: no research claims are built. Sensitive security, defence, surveillance, and law-enforcement material is excluded from the demonstrator |
| B14, B15, B16, B19, B24 | Yes (assistant) | — | — | No: no assistant is built |
| B17, ADR-0008, I1 to I6 | — | — | Yes | No: the demonstrator runs locally |

## 9. Decisions settled since the audit

| Date | Decision | By | Recorded in |
|---|---|---|---|
| 2026-10-30 | Q-1: the project owner is also the responsible researcher, and the sole operator. There is no separate research or technical team | Owner (mandate) | This file; [RESEARCH_PROTOCOL.md](RESEARCH_PROTOCOL.md) §3 and §12; [LIMITATIONS.md](LIMITATIONS.md) §2.9 |
| 2026-10-30 | Q-6: there is one reader and no second reader. Where the protocol allows one reader, the blind re-check is used, its interval recorded before the first reading, and the limitation stated. No record says an independent second review occurred | Owner (mandate) | Same |
| 2026-10-30 | P-13 (part of Q-10): build the design foundation now, as a distinctive, premium interface | Owner (mandate) | This file; S2 |
| 2026-10-30 | The demonstrator track and the delivery sprint, deadline 2026-11-06 23:59 Asia/Tashkent | Owner (mandate) | [ADR-0020](adr/0020-demonstrator-track.md); §0 |
| 2026-11-02 | **Provisional**, for the demonstrator only: `seed_demo` grants its two accounts their roles through a seeding account that cannot sign in, and writes countries and languages directly, because no verified Administrator exists in a fresh development database. Development only (`DEBUG`) | Claude Code, under the owner's delegation | `caipo/demo`; [DEVELOPMENT.md](DEVELOPMENT.md) |
| 2026-11-02 | ~~**Provisional**: the reasons the demonstrator's services give for a refusal are not yet marked for translation~~ **Closed in Day 10**: every refusal reason of the demonstrator's services and views passes through gettext with named placeholders, the names of fields too; a test reads the code and fails on an untranslated reason or an f-string in one | Claude Code | `caipo/web/tests/test_translatable_refusals.py` |
| 2026-11-02 | Accessibility evidence for the provisional P-1 target (WCAG 2.2 AA): axe-core 4.10.2, run locally from a scratch environment and not added to the project, found **no violation** of the WCAG 2.0, 2.1, and 2.2 A and AA rules or of its best-practice rules on 17 pages in light and in dark mode; text colour pairs were computed at 4.9:1 or more, chart lines at 3.2:1 or more (graphical objects). Keyboard focus is visible; charts have a text alternative in a table. Not checked: screen-reader use by a person, zoom to 400 % on every page | Claude Code | This file |
| 2026-11-02 | Q-13, first part: raise the CI test job's time limit, by as much as is needed and for a stated reason. Set to 25 minutes by the rule "twice the longest successful run, rounded up to five minutes" (738 s), to be recomputed when a run takes more than 1,000 s; written in `.github/workflows/ci.yml` | Owner (approval); Claude Code (the rule and the value) | This file; the workflow |
| 2026-11-02 | Further accessibility evidence (Day 10): at a 320 CSS px viewport, the equivalent of 400 % zoom (WCAG 1.4.10), all 21 pages tried and the open menu reflow without horizontal scrolling, tables and charts excepted, and axe-core finds no violation on any of them. One defect found and fixed: long values in definition lists overflowed their panel by 25 px. The accessibility tree of 13 pages has one banner, one main, one contentinfo, named navigation, one `h1`, no skipped heading level, and no unnamed link, button, image, or field. Chart points no longer take keyboard focus (they were up to about 120 tab stops on a page inside an image); their values are in the table beside each chart. Scrollable table containers take focus so they can be scrolled from the keyboard. Not done: a person using a screen reader | Claude Code | This file |
| 2026-11-03 | Registration on the site: anyone can create an account, which reads the workspace once its email address is verified; to add something, such as an article, a registered person sends it for review, and the owner reads it and decides whether it is published. The owner chose contributed articles written by the person, over proposed sources | Owner | [ADR-0021](adr/0021-registration-for-the-reader-role.md) (registration); Day 12 (articles) |
| 2026-11-03 | Change of CLAUDE.md, "Security requirements": self-registration gives only the Reader role after the email address is verified (ADR-0021); every other role is given by an Administrator. ADR-0021 is added to its list of Accepted ADRs | Owner (approval of that change) | CLAUDE.md |
| 2026-11-03 | Q-15: a contributed article is published under CC BY 4.0; its author keeps the copyright | Owner | [ADR-0022](adr/0022-contributed-articles.md); [RIGHTS_AND_LICENSING.md](RIGHTS_AND_LICENSING.md) §3 |
| 2026-11-03 | Change of CLAUDE.md, "Current phase": contributed articles (ADR-0022) are a second exception to the Phase 1 gate, beside ADR-0020; ADR-0022 is added to the list of Accepted ADRs | Owner (approval of that change) | CLAUDE.md |
| 2026-11-03 | **Provisional**, within ADR-0022: who may send (Reader, Researcher, Reviewer) and who may review (Reviewer and Administrator, with a second factor); five articles a day from one account; the length of each part; a withdrawal after publication; reviewers' own pages, because an Administrator does not read the workspace | Claude Code, under the owner's delegation | ADR-0022; `caipo/accounts/authorization.py` |
| 2026-11-03 | **Provisional**, within ADR-0021: the limits (ten registrations an hour from one source; three verification messages an hour to one waiting account), the three account event types, the Reader grant without an actor, and the note about `data/outbox/` on the registration and password reset pages in development | Claude Code, under the owner's delegation | ADR-0021; `caipo/config/settings/base.py` |
| 2026-11-03 | Accessibility evidence for Days 11 and 12: axe-core 4.10.2 (scratch environment, not added to the project) finds no violation on the registration, sign-in, and home pages at 1280 and 390 CSS px in light and dark mode, nor on the six article pages, including the review pages of a verified Administrator. One defect found and fixed: the navigation of a signed-in account ran past the right edge at 1280 px once "Articles" was added, and an Administrator's already did at 1366 px. Its items now wrap onto a second line, and the tag line under the name gives way beside a navigation below 1500 px; no role's page scrolls sideways at 1181, 1280, 1366, or 1440 px | Claude Code | This file; `caipo/web/static/web/caipo.css` |
| 2026-11-04 | Rehearsal of the demonstration (Day 14), on a database created empty: `check`, `migrate`, and `seed_demo` in 6 seconds; `create_first_administrator` driven at a pseudo-terminal with a code computed from the key it showed; then each step of the walk-through in [DEMO.md](DEMO.md), in a browser: the public home page, the Reader's overview, RP-358 with its derived status, the contextual registry, the demonstration strategy, layers B and C, *Reproduced exactly*, the CSV export, the bounded negative finding, the refusal of a demonstration policy for Turkmenistan and its creation for DEMO Northland, a new analysis run, a registration through the message in `data/outbox/`, an article published by the Administrator, and four pages at phone width in dark mode (no sideways scrolling, no axe-core violation). **One defect found and fixed:** the CSV export of an analysis wrote a negative number as text with a leading apostrophe (`'-6.352022`), against SECURITY.md's rule that numeric cells are not altered; numbers are now written as numbers, and text that begins like a formula is still neutralised. Screenshots in `docs/images/` were taken again, with two new ones (articles, registration) | Claude Code | This file; [DEMO.md](DEMO.md); `caipo/web/exports.py` |
| 2026-11-04 | The check by a person using a screen reader, described to the owner as a walk with Windows Narrator, keyboard only, over the home, sign-in, indicator, article-form, and navigation pages. The owner reported: "Все работает отлично" ("everything works well"). Which pages were walked, and with which screen reader, is not recorded. It is the owner's own check, not an independent audit | Owner | This file; §12, item C |
| 2026-11-05 | Q-11: the Phase 1 exit criterion is met, with D0 (the account-administration pages) as the one residual item, built next | Owner | [PROJECT_SPECIFICATION.md](PROJECT_SPECIFICATION.md) §7 |
| 2026-11-05 | Q-13, the rest: a weekly scheduled run of the existing dependency audit, in a workflow file of its own; a change of the CI configuration approved for that purpose | Owner (approval of that change) | `.github/workflows/dependency-audit.yml` |
| 2026-11-05 | **Provisional**, D0's design: one page per account, from the list of all accounts, with one route for each change (grant, revoke, disable, enable); a reason of at most 1,000 characters; disabling only with a ticked confirmation; no change offered on the Administrator's own account, although the service lets an Administrator disable their own while another remains, because that is not undone from the page | Claude Code, under the owner's delegation | `caipo/web/accounts.py`; [SECURITY.md](../SECURITY.md) |
| 2026-11-05 | **Provisional**, F1's design (FR-42): the events go on each indicator's page, above its values, in a panel and an image of their own on the same scale of years; one mark per country and year, at the year as an annual value is, with the exact dates in the mark's label and in a table of every event; events outside the years charted are listed and counted, not drawn; only policies of the core AI policy corpus and of the indicator's class of data; nothing is computed from events and values together | Claude Code, under the owner's delegation | `caipo/web/charts.py`; `caipo/web/templates/web/indicator.html` |
| 2026-11-05 | Q-12: all three. Status is kept in one place, this file (H2); the diagnostic report of 2026-10-20 is frozen (H3); a pull request template carries the self-review (H4), a change of the repository's configuration approved for that purpose | Owner | Day 23 |
| 2026-11-05 | Deployment: prepare a comparison of hosting options (abroad or in Uzbekistan), price, email service, domain, and the legal requirements on where personal data are stored, ending in a proposal for ADR-0008. Nothing is deployed until the owner accepts it | Owner | I1; the next Day |
| 2026-11-06 | Change of CLAUDE.md, "Current phase": reduced to its rules (the gate, the two exceptions, which ADRs are Proposed, what is not built, the delegation); progress is kept only in this file. The four points of 2026-10-20 that it held are kept in §2 | Owner (approval of that change) | `CLAUDE.md` |
| 2026-11-06 | The delegation of ordinary technical and design decisions continues after the delivery sprint, without an end date, on the same terms | Owner | `CLAUDE.md`, "Current phase" |
| 2026-11-06 | The demonstrator track of ADR-0020 stays open after the sprint, within the same limits, until the Phase 2 gate is READY | Owner | `CLAUDE.md`, "Current phase"; [adr/README.md](adr/README.md) |
| 2026-11-11 | Q-17: CAIPO stays local for now. ADR-0008 stays Proposed with its concrete proposal, and B17 stays open. The domain is the owner's later choice | Owner | I1 (DEFERRED) |
| 2026-11-11 | The owner reports the first check of the Turkmen, Russian, and English terminology lists done. Its results are not yet in `kldidar/caipo-research`; the re-check sheets are prepared from them once they are | Owner | B1 |
| 2026-11-11 | The working pace: Days are larger, and more is done per session, with the same standard of work | Owner | This file |
| 2026-11-11 | Q-10, the rest: P-1, WCAG 2.2 level AA, confirmed (NFR-14); P-14, an interface text guide, to be written; P-11, the sources of registry names and dates, by an ADR | Owner | [INTERFACE_TEXT.md](INTERFACE_TEXT.md); [ADR-0023](adr/0023-registry-citations.md) |
| 2026-11-11 | D6: a page that reads the audit record, with its own permission, as ADR-0018 foresaw | Owner | #54 |
| 2026-11-11 | ADR-0023 accepted before its implementation | Owner | [ADR-0023](adr/0023-registry-citations.md) |
| 2026-11-11 | Q-14: remove merged worktrees and branches, local and on GitHub, the older backups after the latest is restore-tested, and the scratch databases | Owner | A6 |
| 2026-11-11 | Two changes of CLAUDE.md: the audit record reader removed from "not built", and ADR-0023 counted among the Accepted ADRs | Owner (approval of each change) | `CLAUDE.md` |
| 2026-11-05 | Languages and readers for the pilot (O-5): five languages and scripts, Turkmen in Latin script only; the owner reads Turkmen, Russian, and English; no reader of Uzbek, so Uzbek instruments are assessed on their Russian versions with the translation recorded, while the owner looks for a reader of Uzbek; the re-check interval without a second reader is 7 days | Owner | [RESEARCH_PROTOCOL.md](RESEARCH_PROTOCOL.md) §3.7 (O-5); [LIMITATIONS.md](LIMITATIONS.md) §2.5 |
| 2026-11-05 | Q-3 and Q-5: the study period is set first, on grounds independent of AI policy dates, as a working basis: one common window from 2010 to 2024, both included, with a fixed end cutoff. The record states that the demonstrator had displayed indicator values for those years before the choice | Owner | [RESEARCH_PROTOCOL.md](RESEARCH_PROTOCOL.md) §3.3 |
| 2026-11-05 | Q-2: the six conditions of protocol §3.5 are the binding closure gate for B22; O-4 waits for B20; with one reader the re-check after an interval is used, with its limitation; B8 closes before B22 or in the same change. F-9 resolved | Owner | [RESEARCH_PROTOCOL.md](RESEARCH_PROTOCOL.md) §3.5; [PROJECT_SPECIFICATION.md](PROJECT_SPECIFICATION.md) §10 |
| 2026-11-05 | Q-8: the owner makes and records the pilot's rights checks; an uncertain case is not kept; the competent rights reviewer for B7 is named or commissioned later, and until B7 no text of a legal document is shown publicly | Owner | [RESEARCH_PROTOCOL.md](RESEARCH_PROTOCOL.md) §3.8 |
| 2026-11-05 | Q-16: accept the C1 spike's recommendation. ADR-0004 and ADR-0011 are accepted as rewritten: no job library in the isolated workers, whose delivery the trusted side owns in PostgreSQL; `django-tasks` with `django-tasks-db` for trusted work; restricted broker users, internal networks, and an egress proxy for isolation. B4 and B21 close | Owner | [ADR-0004](adr/0004-asynchronous-jobs.md); [ADR-0011](adr/0011-worker-isolation-mechanism.md); [PROJECT_SPECIFICATION.md](PROJECT_SPECIFICATION.md) §10 |
| 2026-11-05 | Change of CLAUDE.md: ADR-0004 and ADR-0011 move to the Accepted list, and architecture rule 13 says the job system is decided in ADR-0004, installed only when Phase 2 builds it, with no Celery or other job system | Owner (approval of that change) | CLAUDE.md |
| 2026-11-04 | Q-9: start the C1 spike now | Owner | Day 16; [the spike report](reports/spike-c1-job-system-and-isolation.md) |
| 2026-11-04 | Q-7: the research working records are kept in a private, version-controlled repository, metadata only, with nothing published until B7 | Owner | A4 |
| 2026-11-04 | Q-4: ask an institution about the ethics review (B20) now; B20 stays a Phase 4 blocker until it answers | Owner | B12 |
| 2026-10-30 | P-1 (part of Q-10), **provisional**: WCAG 2.2 level AA as the accessibility target of the demonstrator's pages, checked in S2 and S7 | Claude Code, under the owner's delegation to choose a reasonable default and record it as provisional | This file. The owner may replace it |
| 2026-11-14 | Q-17 revisited: a public link to the demonstrator, at no cost. Proposed as ADR-0024 (Render and Neon free plans, demonstration and reference data only, registration closed, a shared Reader account that cannot change itself); its acceptance is the owner's. ADR-0008 stays Proposed for the research platform | Owner (the request); Claude Code (the proposal) | [ADR-0024](adr/0024-public-demonstration-instance.md); I1 |
| 2026-11-13 | Clear the valid-from date of 2026-11-13 that the owner's own attempt had set on the English rendering of the Ministry of Digital Technologies in the development database. Done the same day through the entry page, as the owner's Administrator, after a backup; audit event 107 records it, and the name keeps its source | Owner | §11 |
| 2026-11-15 | The application plan (§5): the demonstrator gains an evidence-bound assistant and a help panel at the bottom right of each page (ADR-0025, Proposed), on a free tier; nothing is spent on the project; it is deployed only for free (ADR-0024) and only when its flagship is verified; the plan replaces the Day queue to 2027-01-14 | Owner | §5; [ADR-0025](adr/0025-demonstrator-assistants.md) |
| 2026-11-15 | No letter or request is sent to anyone outside the project: the ethics enquiry (Q-4, 2026-11-04) is withdrawn, and no external rights reviewer is sought now (Q-8). The owner may show the finished project to a professor later. B20 and B7 stay open: they block research publication and the admission of real document text, not the demonstrator | Owner | B12, B9 (§4.2) |
| 2026-11-15 | ADR-0006, ADR-0024, and ADR-0025 accepted ("принимаю ADR-0025, ADR-0006 и ADR-0024"). Their former open points became conditions of the work: ADR-0024's checks before the link is given out, ADR-0025's approval of the notice wording, and ADR-0006's choices left to ADR-0025 for the demonstrator and to a later ADR for the research platform | Owner | The three ADRs; the [ADR index](adr/README.md) |
| 2026-11-15 | Change of CLAUDE.md: four exceptions to the Phase 1 rule, with ADR-0024 and ADR-0025 added; ADR-0003 and 0008 the only Proposed ADRs; CI rule 12 names the instance's host as what rebuilds it, not CI | Owner (approval of that change, "Разрешаю") | CLAUDE.md |
| 2026-11-15 | **Provisional**, under the owner's delegation: the assistants use Groq `openai/gpt-oss-120b`, with `gemini-3.5-flash-lite` as the fallback, chosen by the spike of ADR-0025 point 10. The owner was asked to switch on Zero Data Retention in the Groq console, and reported the same day that the steps asked were done ("я все сделал") | Claude Code | [Spike report](reports/spike-day35-free-providers.md) |
| 2026-11-18 | **Provisional**, under the owner's delegation, until the owner's prohibited-wording list (B11) exists: the assistants remove any statement using a word of cause from `caipo/assistant/prompts/causal_wording.txt`, 37 terms in English and Russian, denied or not | Claude Code | The file; AI_ARCHITECTURE.md §6.2 |
| 2026-11-16 | **Provisional**, under the owner's delegation: `ASSISTANT_ASK` is held by Reader, Researcher, and Reviewer, as the specification's Reader may "ask the assistant within quota", and not by Administrator, which holds no workspace permission; the daily quotas are 20 questions an account and 200 for the instance | Claude Code | `caipo/assistant/assistant.toml`; SECURITY.md |
| 2026-11-20 | A conflict between ADR-0025 point 7 (at most three model calls an answer) and AI_ARCHITECTURE.md §6.2 (malformed output is retried once): the merged pipeline of Day 40 could make a fourth call for a Russian question. The owner chose the cap of three: the retry is made only if the support check still has its call, so a Russian question's malformed synthesis fails without a retry. Fixed in Day 41 | Owner ("Cap at three") | [AI_ARCHITECTURE.md](AI_ARCHITECTURE.md) §3; `caipo/assistant/assistant.toml`; [SECURITY.md](../SECURITY.md) |
| 2026-11-20 | **Provisional**, under the owner's delegation: the help pages (`/help/`, `/help/<page>/`) are public, because ADR-0025 point 3 shows the help corpus on the site, the pages are the repository's own text and hold no record, and no permission is held by every role. Asking the help assistant is not public. Reversible by declaring the two views with a permission | Claude Code | `caipo/web/help_pages.py`; `caipo/web/tests/test_access.py`; [SECURITY.md](../SECURITY.md) |
| 2026-11-22 | **Provisional**, under the owner's delegation: the gold set of the evaluation (`gold-1`) and its adversarial corpus were written by Claude Code from the demonstration data, not by the researcher whom AI_ARCHITECTURE.md §9.2 names. The owner reviews them in Day 43's pull request and may replace them; a new version is a new file and a new run | Claude Code | [The evaluation report](reports/evaluation-day43-assistants.md), "Limits" |
| 2026-11-22 | **Provisional**, under the owner's delegation: after the evaluation, `evaluated_languages` stays empty, so every statement keeps `language_not_evaluated`, until the owner labels the sample (§10). The research assistant's notice now says it was evaluated on a small test set only, and that no person has yet checked its answers | Claude Code | `caipo/assistant/assistant.toml`; `web/assistant.html` |
| 2026-11-23 | B19 for the public instance (ADR-0024): the questions put to the assistants are kept for as long as the instance exists, and the instance is taken down by 2027-06-30 at the latest. The notice next to each assistant's input says so. On the instance only the shared demonstration Reader can ask, so no question is linked to a person. B19 stays open for the research platform | Owner | This file; Day 46 builds the notice |
| 2026-11-25 | ADR-0026 accepted ("Принимаю"): the public instance takes the client address from Cloudflare's `CF-Connecting-IP`, and the peer address if it is missing or not one IP address; `X-Forwarded-For` is read nowhere. It supersedes ADR-0024 point 7, after the measurement of Day 47 failed with one and two entries counted from the right | Owner | [ADR-0026](adr/0026-client-address-from-the-edge.md); [INSTANCE.md](INSTANCE.md) |
| 2026-11-25 | Three Days in one step, at the owner's request: Day 47's client address, Day 48 from use of the live instance, and as Day 49 the facts on the site and in the README checked ("Проверка фактов") | Owner | §5 |
| 2026-11-26 | **Provisional**, under the owner's delegation: the support check judges support only (`support-check-2`), as the evaluation of Day 43 recommended; attribution stays with the server and the synthesis prompt (AI_ARCHITECTURE.md §6, §7.3). Evaluated again before the change is merged | Claude Code | [Report](reports/evaluation-day50-support-check-2.md) |
| 2026-11-26 | **Provisional**, under the owner's delegation: the synthesis prompts, version 2 (Day 51), and Russian retrieval to be changed in the search rather than in the query-analysis prompt, after a trial of the prompt failed | Claude Code | [Report](reports/evaluation-day51-synthesis-2.md) |
| 2026-11-27 | **Provisional**, under the owner's delegation: a question not in English is searched for any word of its translation, and `query-analysis-2` replaces `query-analysis-1`; the full-text search of an English question still needs every word. Corrected on 2026-11-29: the entry said "nothing else moved", but the Russian help assistant had not been evaluated. It then answered 3 of its 4 answerable cases (4 on Day 51), and whether the change caused that is not known. Still in place, with 34% more tokens over the Russian cases, until the help cases are repeated on both pipelines | Claude Code | [Report](reports/evaluation-day52-russian-retrieval.md) |
| 2026-11-29 | **Provisional**, under the owner's delegation: Day 53's comparison is closed at 25 of its 26 counted runs, because repeating the last one until it succeeds would have selected the runs in which the model did not refuse. Its rule is not applied and nothing is switched back on its results. Proposed as Day 54: the help assistant with its `demo-1` settings, as `demo-3`, evaluated before it is adopted | Claude Code | [Report](reports/evaluation-day53-help-retrieval.md) |
| 2026-11-29 | The redesign of the whole interface, and the assistant shown as a character, at the owner's request. The choices within it are **provisional**, under the owner's delegation: which sections stay in view and which open from menus; a drawn robot instead of a photograph of a person, so that nobody takes the assistant for a human; a link to the help pages for accounts that may not ask the assistant; the serif only for the words of a source; and no motion of its own, beyond one short entrance on the public home page and the star that turns while an answer is made. Sign-in with Google and Apple, asked for at the same time, waits for the owner (§10) | Owner (the request); Claude Code (the choices) | [ARCHITECTURE.md](ARCHITECTURE.md) §5.3 |
| 2026-11-30 | Sign-in with outside services, asked for again: **Google only**, because Apple's needs its paid programme (99 USD a year) and the budget is zero; and **on the owner's computer first**, off on the public instance, so that ADR-0024 does not change. The owner chose both from the options shown. This is not the acceptance of ADR-0027, which is still Proposed | Owner | [ADR-0027](adr/0027-sign-in-with-google-for-readers.md) |

## 10. Decisions awaiting the owner

None blocks the next Day since 2026-11-15. The decisions that remain open are research and rights decisions, set by the specification (§10 there, the blockers) and the research protocol (O-1 to O-11), not by this file.

- **The human labels of the evaluation (2026-11-22; does not block Day 44).** *Why it matters:* the evaluation of Day 43 measured every deterministic metric, but citation correctness, faithfulness, and the support check's agreement with a person need a human label (AI_ARCHITECTURE.md §9.3 point 4). Until then no language counts as evaluated. *Recommended:* the owner labels the 34 statements listed in the report (29 shown, 5 removed by the support check) as supported or not, and correctly attributed or not, before the instance's link is given out (Day 47); about half an hour. *Alternatives:* show the assistants with the deterministic results only, the notice saying no person has checked their answers; or label later. *Consequences:* with the labels, the report gains the human-labelled metrics and English and Russian may be listed as evaluated. Without them, every statement stays flagged `language_not_evaluated`.

- **Whether to accept ADR-0027 (2026-11-30; blocks Day 58).** *Why it matters:* sign-in with Google changes parts of ADR-0007, 0012, 0013, 0016 and 0021, and adds outbound calls and a dependency. No code for it is written before the owner accepts it. The owner has already chosen Google only, and development first (§9). *Recommended:* accept it as written: Readers only; a person is recognised by Google's identifier, never by address; no existing account is linked or changed; only Gmail and Google Workspace addresses; off on the public instance. *Alternatives:* ask for changes before accepting it; or keep sign-in by email address and password only. *Consequences:* if it is accepted, Day 58 builds it, and the owner creates a Google client and puts its two values in their own `.env`. The owner's Administrator account still signs in with its password and second factor. An account made with Google cannot be recovered if its Google account is lost. If it is not accepted, nothing changes.

## 11. Next executable Day

- **Day 57** (ADR-0027 proposed) is the pull request that changes this file, and waits for the owner's decision (§10). Days 1 to 53 and 56 are DONE; the last merge is `2d7d103` (#84). Day 54 (`demo-3`) is the draft #83. Day 55 (`demo-4`, branch `feat/help-quotations-day55`) is under evaluation, with 13 of its 42 runs made, one of them with a case to ask again. It waits for the provider's daily token limit, and its protocol ends on 2026-12-06. Its branch is not brought up to date with `main` before its runs are complete, because a change of its code would start the evaluation again. If ADR-0027 is accepted, **Day 58** builds it. The owner's labels of the sample are still recommended (§10), and a provider account of the evaluation's own (Day 52's report, step 3).
- **B19 for the instance is decided (2026-11-23, §9):** the questions are kept as long as the instance exists, and it is taken down by 2027-06-30 at the latest. Day 46 adds that to the notice next to each assistant's input.
- **If ADR-0024 is accepted:** the instance is built in the Days that follow (container image, instance settings, the shared account's refusals, the notice to visitors), then the owner opens the Render and Neon accounts, enters the secrets, and runs `migrate` and the seed against the new database. The forged-header measurement of its open point 2 comes before anyone is given the link.
- **The owner's development database** is at `6802027` with `registry 0003` and `accounts 0015` applied (checked on 2026-11-13). On 2026-11-13, at the owner's request, Claude Code recorded a source for each of its seven institution names through the registry's source form, one audited change each: the five real ones from the official sites listed in the frozen diagnostic report, §15.2, and the two `DEMO` ones from the demonstration catalogue. All seven now name a citation (checked read-only the same day). Earlier that day, in the owner's own attempt through the dates form, one name (the English rendering of the Ministry of Digital Technologies) was given a valid-from date of 2026-11-13, the day the page was read; the audit record holds it as an ordinary change. The owner asked for it to be cleared, and it was, on 2026-11-13 (§9). Entering them showed that the source form's refusal did not say what was missing; Day 30 fixed that.
- **Research path, alongside the application plan (§5):** the owner's re-check of the term lists from 2026-11-18, after which Claude Code compares the two checks and the lists become version 1; then the pilot (B2). Meanwhile: the Uzbek reader, and a screen-reader pass (G4).
- **Next:** the Phase 2 gate stays NOT READY. Its remaining blockers are research and rights decisions (B7 to B10, B22, and the protocol items), not engineering. The research path now runs through the pilot: the corpus languages and verified terminology lists (B1), then the pilot itself (B2) and the OPEN points it informs (B3). Those are the owner's research work, which Claude Code can prepare. The other open owner decisions are Q-10, in part, and Q-14 (§10). Also queued: whether the bound of twelve apps still holds now that `demo` and `articles` exist ([ARCHITECTURE.md](ARCHITECTURE.md) §2.1).
- **Correction of 2026-11-03.** #40 was built on #39 and opened against `main`. After #39 was squash-merged, the squash merge of #40 kept two rows of this file that Day 11 had added and Day 12 had deleted (the planned Day 12 and the open Q-15). Every other file on `main` is identical to what Day 12's checks ran on (`git diff c3fd485 efd4c6b`). Day 13 deletes the two rows again. A pull request built on another is compared with its own head after both merges.
- **After the merges of Days 11 to 14:** the owner ran `migrate` on the development database; accounts 0013 and 0014 and articles 0001 are applied (checked read-only on 2026-11-04).
- **Nothing remains before 2026-11-06.** The clean-setup rehearsal is done (Day 14), and the owner reported on the screen-reader check (§9).
- **Correction of 2026-11-02, kept for the record.** The stacked pull requests #32 to #35 were merged into their stack branches, not `main`, because GitHub retargets a stacked pull request only when its base branch is deleted. #36 brought their four commits to `main` unchanged. No pull request is stacked from now on unless it is retargeted to `main` by hand before it is merged.
- **Before the demonstration:** the owner reads [DEMO.md](DEMO.md) and runs `seed_demo` on an empty development database.
- **The owner's acceptance list (§12)** is met. An import of values through a page stays out of the demonstrator by ADR-0020 point 3.

## 12. The owner's acceptance list for the demonstrator

The list of the owner's mandate of 2026-10-30, §11, checked on 2026-11-02 against `2f42d68`, and again on 2026-11-04 against `ec02751`. **Met** means it can be shown working, with the evidence named; **partial** says what is missing.

| Item | State | Evidence or what is missing |
|---|---|---|
| A. Clean installation instructions | Met | [README.md](../README.md), "Getting started"; [DEVELOPMENT.md](DEVELOPMENT.md) |
| A. Reproducible local environment | Met | `uv.lock`; Python and service versions pinned; Docker Compose services |
| A. Database setup and migrations | Met | Every migration applied, reversed, and applied again on scratch databases (Days 4 to 6) |
| A. Seeded demonstration environment | Met | `seed_demo` on an empty database in under 3 seconds (Day 8) |
| A. Working authentication | Met | Phase 1, with TOTP for Reviewers and Administrators; demonstration accounts for Researcher and Reader; registration on the site for the Reader role (Day 11) |
| A. Complete primary user journeys | Met | `caipo/web/tests/test_journeys.py`, through the sign-in form on the seeded environment |
| A. Functional backend and frontend | Met | 69 routes, each with a declared access; 4,966 tests passing in CI on `6806c72`; the whole walk-through rehearsed in a browser from an empty database (Day 14) |
| A. Error, empty, and loading states | Met for error and empty states | Error pages; empty states that say an empty list is not evidence of absence. Pages are rendered on the server, so there is no asynchronous loading to show |
| B. Source and provenance management | Met | Sources and documents with publisher, address, access date, terms, permitted use, tier; releases with SHA-256 |
| B. Policy instrument and provision records | Met | Policies, formal events, AI-related provisions with locators |
| B. Core/contextual separation | Met | Separate tabs, a database check on the assignment, a separate export column |
| B. Indicator management with three layers | Met, within ADR-0020 | Indicators in layers A, B, C with values, coverage, and charts. A Researcher adds an indicator, with its layer and the reason for it, on a page (Day 13). Values come only from a provider's release file imported through the services with its hash, because ADR-0020 point 3 builds no upload of datasets |
| B. Country comparison | Met | `/indicators/`, one data class at a time, with coverage per layer and country |
| B. Transparent missingness | Met | Gaps shown as gaps in charts and tables, "n of N years", layer C reported as having no indicator |
| B. Reproducible analytical runs | Met | Fingerprints of inputs and result; the reproducibility check |
| B. Source-linked results | Met | Every input value of a run with its release hash and source |
| B. Export | Met | Analysis CSV and JSON, policy register CSV, with provenance notes; formula injection neutralised |
| C. Unit and integration tests | Met | 4,787 tests |
| C. Critical end-to-end journeys tested | Met, through the Django test client | Not driven through a real browser in CI; the pages were checked in a headless browser by hand |
| C. Four required CI checks passing | Met | Run 41409027896 on `2f42d68` |
| C. Accessibility and responsive layout | Met | On 2026-11-11 (Day 28), a crawl of 162 pages as four kinds of visitor, at three widths and in both themes, found no axe-core violation and no horizontal scroll. Earlier, axe-core: no WCAG 2.2 A/AA violation on 17 pages in both themes and on 21 pages at 320 CSS px, nor on the pages added by Days 11 to 13; reflow at 400 % zoom checked on every page; accessibility tree checked on 13 pages; the owner's own check with a screen reader on 2026-11-04 (§9), whose details are not recorded. Not an independent accessibility audit |
| C. Security review | Met, as a targeted review of the sprint's code on 2026-11-02 | No unescaped output, no raw SQL, no outbound network call, no CSRF exemption in the new code; every route declares its access; stored addresses limited to `http(s)` by the service and a database check; CSV formula injection neutralised; snapshot files hash-checked and validated; `seed_demo` refuses to run without `DEBUG`. Not a penetration test |
| C. No known critical defects | Met | None known |
| D. Professional interface | Met | The design system; screenshots in the README |
| D. README with screenshots | Met | [README.md](../README.md) |
| D. Architecture explanation | Met | The README diagram; [ARCHITECTURE.md](ARCHITECTURE.md) |
| D. Data and source limitations documented | Met | [LIMITATIONS.md](LIMITATIONS.md) §4.5; [DEMO.md](DEMO.md) |
| D. Demonstration accounts or safe local setup | Met | `seed_demo`, development only |
| D. A 5 to 10 minute demonstration script | Met | [DEMO.md](DEMO.md) |
| D. What is implemented, simulated, and future | Met | [DEMO.md](DEMO.md), "What is real, what is simulated, what is future" |
