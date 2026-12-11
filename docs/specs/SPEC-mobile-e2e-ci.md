# Spec: Mobile End-to-End Checks and CI

## Objective

Add repeatable mobile-browser end-to-end checks for the portfolio and run them automatically for pull requests targeting `main` and pushes to `main`. Keep GitHub Pages on its current branch-publishing configuration. Do not modify branch-protection settings.

## Tech Stack

Node.js with a pinned `@playwright/test` development dependency, Chromium mobile emulation, GitHub Actions, and the existing Python `unittest` suite. Serve the static site locally during browser tests.

## Commands

- Install: `npm ci`
- Install the local browser for manual runs: `npx playwright install chromium`
- End-to-end tests: `npm run test:e2e`
- Python suite: `python3 -m unittest discover -s tests -p 'test_*.py' -v`
- JavaScript syntax: `node --check script.js`

## Project Structure

- `e2e/`: Playwright mobile browser tests.
- `playwright.config.js`: Chromium device emulation and local static-server configuration.
- `package.json` and `package-lock.json`: pinned test dependency and commands.
- `.github/workflows/portfolio-ci.yml`: PR and main-branch checks.
- Existing site files remain at the repository root.

## Code Style

Keep the device profile explicit and test observable browser behavior:

```javascript
test.use({
  viewport: { width: 390, height: 844 },
  isMobile: true,
  hasTouch: true,
});
```

Use role-based locators for buttons and accessible names where available. Do not replace the real page with mocked markup.

## Testing Strategy

Run against the real static site in Chromium at 390 by 844 CSS pixels with touch enabled. Cover:

- The Graphic Design filter and visibility of the Business Cards, Posters, and Ads cards.
- No horizontal overflow at the document level at the mobile viewport.
- Carousel touch swiping and expected slide movement.
- Accessible carousel controls, including button activation and keyboard activation.
- Successful loading of each carousel image and the placeholder layout bounds.
- Reduced-motion behavior without broken carousel navigation.

GitHub Actions runs the Python suite, JavaScript syntax check, and Playwright mobile suite on pull requests to `main` and pushes to `main`. The checks provide PR feedback; enforcing them as a merge or deployment gate requires a separate branch-protection or publishing-configuration change and is outside this scope.

## Boundaries

- Always: test the real page, use a mobile viewport with touch, pin dependencies in the lockfile, and run the browser suite in CI.
- Ask first: migrate GitHub Pages to Actions publishing, alter branch protection, or deploy changes directly to production.
- Never: use mocked page markup for acceptance assertions, add secrets to the workflow, or change production publishing settings silently.

## Success Criteria

- The mobile E2E suite passes locally against the portfolio's static server.
- GitHub Actions runs the test suite on pull requests to `main` and pushes to `main`.
- The workflow does not change the existing GitHub Pages source or publish a deployment.
- Existing Python tests and JavaScript syntax checks continue to pass.

## Open Questions

None. The baseline mobile viewport is 390 by 844 CSS pixels, matching the existing portfolio check. Playwright and Chromium are the chosen browser test stack.
