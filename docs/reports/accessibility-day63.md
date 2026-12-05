# Accessibility crawl of the current design (Day 63)

Date: 2026-12-04 and 2026-12-05. Run by Claude Code on a scratch database (`caipo_eval_day63`, from `seed_demo`), served by `runserver` on the code of this pull request. Not an independent accessibility audit, and no assistive technology was used.

## What was checked

- **Pages:** every page reachable by link from the home page and from the sign-in, registration, password-reset, privacy, terms, about, guarantees, and help pages, as four kinds of visitor: anonymous (17 pages), a Reader (79), a Researcher (91), and an Administrator (35). 105 distinct pages.
- **Widths and themes:** 1440, 768, 390, and 320 CSS px, each in the light and the dark theme. 1,776 page checks in all.
- **Rules:** axe-core 4.10.3 (the npm package, its hash checked against the registry), with the tags `wcag2a`, `wcag2aa`, `wcag21a`, `wcag21aa`, `wcag22aa`, and `best-practice`. Day 56 ran the WCAG rules without the best-practice rules (#84).
- **Also:** sideways scroll at each width, and duplicate `id` values on every page for every visitor.

## What the first crawl found, and the fixes

| Finding | Rule | Where | Fix | Test that failed first |
|---|---|---|---|---|
| The link to the help pages was outside every landmark | `region` (best practice), 368 page checks | Every page shown to a visitor who may not ask the assistant | Put in an `aside` named "Help" | `test_help_pages.py::test_the_link_to_the_help_pages_is_inside_a_landmark` |
| A name on a plain block, which assistive technology ignores | `aria-prohibited-attr` | The three layers on the public home page | Given `role="group"` | `test_shell_and_home.py::test_the_three_layers_on_the_home_page_are_a_named_group` |
| Four forms whose fields shared ids, so three labels named another form's field | `duplicate-id-aria`, and the duplicate-id scan | A policy's page, for a Researcher | Each form has ids of its own; the names posted are unchanged | `test_policy_pages.py::test_each_field_of_the_policy_page_has_an_id_of_its_own` |
| Small white text over a photograph, at 4.00:1 where the photograph is brightest (768 CSS px, measured from the rendered pixels) | WCAG 1.4.3, found while examining "needs review" | The photograph's credit on the sign-in page | A darker backing and opaque text: 4.5:1 even over white, 7.28:1 at worst over the photograph as rendered | `test_sign_in_entry.py::test_the_photographs_credit_is_legible_over_any_part_of_the_photograph` |

## The second crawl, on the fixed code

No violation, no duplicate `id`, and no sideways scroll on any of the 1,776 page checks.

## The "needs review" results

axe-core leaves a contrast check to a person when it cannot determine the background. All 592 such results of the second crawl are `color-contrast`. Their colours were read from the rendered pages in both themes, and the ratios computed with the WCAG formula.

| What | What axe-core reported | Lowest ratio |
|---|---|---|
| Chart text (SVG), axis numbers included | Inside an image node, or too short to judge | 6.01:1 (light), 7.13:1 (dark) |
| Text boxes (`textarea`) on seven pages, one style for all | Partly covered by another element; no element was found over them | 18.34:1 (light), 16.70:1 (dark) |
| Missing values in an analysis table | A striped background | 5.34:1 over the stripe (light), 6.53:1 (dark) |
| The label above the public home page's title | Background not determined | 6.47:1 (light), 12.66:1 (dark) |
| The photograph's credit | Over a photograph | 7.28:1 after the fix (above) |

None is below 4.5:1.

## What this does not cover

- Pages reached only by submitting a form, and states shown only after an action (for example a form shown again with errors), except those the tests render.
- Use with a screen reader, a keyboard alone, or magnification. The owner's own screen-reader check of 2026-11-04 predates the redesign.
- What axe-core cannot test: whether text alternatives and labels are meaningful, reading order, and focus order.

## A screen-reader pass for the owner

What the crawl cannot do needs a person. The owner's check of 2026-11-04 used Windows Narrator with the keyboard only, before the redesign of Day 56 and the sign-in page of Day 59, and which pages it covered was not recorded. A second pass, about 15 minutes, on a development server after `seed_demo`:

1. Start Narrator (Ctrl + Windows + Enter) and use only the keyboard: Tab, Shift + Tab, Enter, Space, and Narrator + arrow keys to read.
2. **Sign-in page** (`/login/`): the main buttons are announced as "Continue with Google" (shown when Google sign-in is configured) and "Continue with email"; Enter on the second opens the email form, and its fields are announced with their labels.
3. **Home page, signed in as the Reader** (`demo.reader@caipo.test`): the one-line navigation is announced as navigation, each link with its name; the skip link moves to the main content.
4. **The research assistant** (`/assistant/`): the question box is announced with its label; after an answer, each statement and its evidence can be reached and read.
5. **A policy's page, signed in as the Researcher** (`demo.researcher@caipo.test`): each form's fields are announced with their own labels (the defect fixed here).
6. **The help panel** (bottom right): it opens with Enter, its question box is announced, and Escape or its close button returns to the page.
7. Switch Windows to dark mode, which the site follows, and repeat step 3.

For the record, the report back names the pages walked, the steps that worked, and any that did not, in the owner's words.
