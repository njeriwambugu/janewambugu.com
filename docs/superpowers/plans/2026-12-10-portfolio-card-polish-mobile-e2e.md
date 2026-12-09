# Portfolio Card Polish and Mobile E2E Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Align Posters and Ads placeholders with the existing project cards, use language logos for the eSoma cards, replace em dashes in visible copy, and add mobile browser tests that run in GitHub Actions.

**Architecture:** Keep the site static and preserve existing HTML/CSS/JavaScript conventions. Add Playwright with a local Python static server, then test the real page in Chromium mobile emulation. Add a GitHub Actions quality workflow without changing Pages publishing or branch-protection settings.

**Tech Stack:** HTML, CSS, JavaScript, Python `unittest`, Node.js 22, pinned `@playwright/test`, Chromium, GitHub Actions.

**Spec:** `docs/specs/SPEC-portfolio-card-polish.md` and `docs/specs/SPEC-mobile-e2e-ci.md`.

## Global Constraints

- Preserve the existing `Segoe UI`, `Tahoma`, `Geneva`, `Verdana`, sans-serif font stack.
- Reuse the current warm brown background, cream and beige text, gold and pink accents, card shadows, and 15 px project-card radius. Add no color or font tokens.
- Keep existing project-card semantics and the three Graphic Design categories.
- Use `images/logos/HTML5.svg`, `images/logos/CSS3.svg`, `images/logos/Node.js.svg` with accessible name `JavaScript`, and `images/logos/PHP.svg`.
- Replace the U+2014 em-dash character with a hyphen in visible website copy.
- Run Playwright at a 390 x 844 CSS-pixel viewport with touch enabled.
- Run CI on pull requests targeting `main` and pushes to `main`. Do not change Pages publishing, branch protection, push, merge, or deploy as part of implementation.

## Review Focus

1. At 390 x 844, every visible design card stays within the viewport and the page has no horizontal overflow. Cover with the mobile gallery test.
2. Touch swipes advance the native business-card carousel without interfering with its controls. Cover with the touch gesture test.
3. Keyboard activation and reduced-motion mode still allow carousel navigation. Cover with the keyboard and reduced-motion tests.
4. Logo and gallery images load and expose useful alternative names. Cover with the logo and image-load tests.
5. User-visible copy on the home and skills pages contains no U+2014 character. Cover with a Python regression test.

---

## Design Read and decisions

The artifact is an existing portfolio gallery for prospective clients and collaborators. This is an Extension, not a redesign. The viewing target is a phone at 390 x 844. The existing visual language is warm, dark, and card-based. The three design categories remain a compact, single-column mobile gallery.

The dials are visual variance 1, motion intensity 1, information density 3, asset dependence 5, and brand fidelity 10. These values keep the grid and motion stable, retain existing artwork and logo assets, and prevent palette or type drift. Placeholder content will use the current project media treatment: a 200 px media area, existing surface color, centered label and instruction, and no fabricated artwork.

## Files and responsibilities

- `.gitignore`: exclude Node modules, Playwright cache, test output, and HTML reports.
- `index.html`: eSoma and System Admin Panel tags, project titles, and design-category placeholder markup.
- `styles.css`: the existing `.design-gallery-placeholder` rule and its mobile behavior.
- `script.js` and `skills-showcase.html`: visible tagline copy that currently contains an em dash.
- `tests/test_portfolio_content.py`: unit-level content and asset regression tests.
- `package.json` and `package-lock.json`: exact Playwright test dependency and command.
- `playwright.config.js`: 390 x 844 Chromium mobile profile, local static server, and HTML report output.
- `e2e/design-gallery.spec.js`: real mobile filter, layout, logo, image, carousel, keyboard, and reduced-motion checks.
- `.github/workflows/portfolio-ci.yml`: PR and main-branch checks.

## Task 1: Add failing placeholder regression and mobile browser tests

**Files:** Create `.gitignore`, `package.json`, `package-lock.json`, `playwright.config.js`, and `e2e/design-gallery.spec.js`. Modify `tests/test_portfolio_content.py`.

**Interfaces:** Use existing selectors: `[data-project-filter]`, `[data-project-category="design"]`, `[data-design-category]`, `.design-gallery-placeholder`, `.design-carousel-track`, `.design-carousel-slide`, and `[data-carousel-step]`. The local server is `python3 -m http.server 4173 --bind 127.0.0.1`.

- [ ] **Step 1: Create the Playwright package and test runner.** Install an exact `@playwright/test` version with `npm install --save-dev --save-exact @playwright/test@$(npm view @playwright/test version)`. Add `"test:e2e": "playwright test"`. Configure the static-site web server and Chromium device emulation with a 390 x 844 viewport, `isMobile: true`, and `hasTouch: true`. Set `outputDir` to `test-results` and configure the HTML reporter to write to `playwright-report` without opening a browser.
- [ ] **Step 2: Ignore generated files.** Add `node_modules/`, `playwright/.cache/`, `test-results/`, and `playwright-report/` to `.gitignore`.
- [ ] **Step 3: Write the failing placeholder unit test.** Add `test_poster_and_ad_placeholders_match_project_media_slot_geometry`. Assert both category placeholders have a 200 px minimum media height, remain inside their existing project cards, and retain their accessible heading association.
- [ ] **Step 4: Write the mobile placeholder and filter tests.** Add a Playwright test that selects the Graphic Design filter, sees exactly three category cards, checks their bounds and document width, then checks that both placeholder media areas compute to 200 px. Save a mobile screenshot to the test output directory for the visual checkpoint in Task 2.
- [ ] **Step 5: Run the new tests and verify RED.** Run `python3 -m unittest discover -s tests -p 'test_*.py' -v` and `npm run test:e2e -- --grep "mobile placeholder"`. Expected: the placeholder geometry assertions fail against the current 190 px minimum; the failure is not a runner or selector error.

## Task 2: Refine the Posters and Ads placeholder v0

**Files:** Modify `index.html` and `styles.css`. Use the tests from Task 1.

**Interfaces:** Preserve the existing `data-design-category` values, project-card classes, heading IDs, `role="note"`, and `aria-labelledby` relationships.

- [ ] **Step 1: Update placeholder markup and styling.** Keep the explicit placeholder title and instruction. Use the project media slot's 200 px height, existing dark surface, centered layout, and current card border. Remove the visually separate dashed inner box so the placeholder reads as part of the card media area. Add no new fonts or colors.
- [ ] **Step 2: Run the focused regression and mobile test.** Run `python3 -m unittest discover -s tests -p 'test_*.py' -v` and `npm run test:e2e -- --grep "mobile placeholder"`. Expected: placeholder geometry passes, all three filtered category cards remain visible, and neither card nor page overflows the 390 px viewport.
- [ ] **Step 3: Inspect the mobile v0.** Inspect the saved 390 x 844 screenshot for matching card width, legible placeholder text, and the existing warm dark palette. Share the screenshot and pause for user approval before continuing to the remaining implementation.
- [ ] **Step 4: After v0 approval, commit the passing placeholder slice.** Include the approved specs and plan with the related unit and browser tests. Review `git diff --cached` and run `git diff --check` before committing.

## Task 3: Add language logos, normalize copy, and finish mobile E2E coverage

**Files:** Modify `index.html`, `script.js`, `skills-showcase.html`, and `tests/test_portfolio_content.py`. Extend `e2e/design-gallery.spec.js` as needed.

**Interfaces:** Keep `.project-tag` as the logo chip. Give each logo image an informative `alt` and `title`. Keep existing project titles and card descriptions except for replacing the em-dash character with a hyphen.

- [ ] **Step 1: Write failing unit tests before changing the cards.** Add `test_esoma_frontends_use_html_css_javascript_logo_assets`, `test_system_admin_panel_uses_html_css_javascript_and_php_logo_assets`, and `test_user_visible_copy_has_no_em_dash_character`. Update literal expected project titles to use a hyphen.
- [ ] **Step 2: Write the remaining Playwright tests.** Cover touch swiping with Chromium CDP touch events, next and previous controls, Enter-key activation, reduced-motion navigation, logo accessible names, successful logo and carousel image loads, and no mobile document overflow. Assert rendered behavior rather than source strings.
- [ ] **Step 3: Run the focused unit and browser tests and verify RED.** Run the full Python suite and `npm run test:e2e`. Expected: failures identify the old eSoma titles and text tags, missing language logos, or em-dash copy. Carousel interactions and existing assets must not fail because of test setup.
- [ ] **Step 4: Implement the minimum HTML and copy changes.** Replace all three eSoma frontend text-tag groups with HTML5, CSS3, and JavaScript logo chips. Replace the System Admin Panel text-tag group with HTML5, CSS3, JavaScript, and PHP logo chips. Use the existing Node.js SVG as the JavaScript logo. Replace every U+2014 occurrence in `index.html`, `script.js`, and `skills-showcase.html` with a spaced hyphen.
- [ ] **Step 5: Run the complete local suite.** Run `python3 -m unittest discover -s tests -p 'test_*.py' -v`, `node --check script.js`, and `npm run test:e2e`. Expected: all current and new tests pass with no failed image requests or unexpected console errors.
- [ ] **Step 6: Commit the passing card and E2E slice.** Review `git diff --cached`, run `git diff --check`, then commit with `feat: add language logos and mobile gallery tests`.

## Task 4: Add and validate the GitHub Actions workflow

**Files:** Create `.github/workflows/portfolio-ci.yml`.

**Interfaces:** Use the existing Python suite, `node --check script.js`, and `npm run test:e2e`. The workflow needs only read access to repository contents and must not publish the site.

- [ ] **Step 1: Add the workflow.** Trigger on `pull_request` targeting `main` and `push` to `main`. Use checkout, Python 3.12, Node.js 22 with npm caching, `npm ci`, Playwright Chromium installation with system dependencies, the Python suite, JavaScript syntax check, and the mobile E2E suite. Upload `playwright-report/` and `test-results/` only when a test fails.
- [ ] **Step 2: Validate workflow syntax and diff hygiene.** Run `ruby -e 'require "yaml"; YAML.load_file(".github/workflows/portfolio-ci.yml")'` and `git diff --check`. Confirm the workflow contains no secrets and no Pages deploy action.
- [ ] **Step 3: Run the same CI commands locally.** Run `python3 -m unittest discover -s tests -p 'test_*.py' -v`, `node --check script.js`, `npm ci`, `npx playwright install --with-deps chromium`, and `npm run test:e2e`. Expected: all pass.
- [ ] **Step 4: Commit the workflow.** Review the staged diff, run `git diff --check`, and commit with `ci: run mobile Playwright checks for portfolio`.

## Plan self-review

The two approved specs map to Tasks 2 and 3 for portfolio changes and Task 4 for CI. Task 1 establishes the real browser runner and a known red placeholder test before production code changes. Task 2 provides the required early visual checkpoint. Task 3 keeps the accessible logo names, all four technology assets, carousel touch behavior, keyboard behavior, reduced motion, and punctuation rule covered. Task 4 verifies only quality checks and does not alter GitHub Pages settings. The complete Python, JavaScript, and Playwright suites run before delivery. No production deployment, push, merge, or branch-protection change is included.
