# Capability Map: Portfolio Card Polish and Mobile End-to-End Checks

| Module id | Responsibility | Depends on |
|---|---|---|
| portfolio-card-polish | Refine Posters and Ads placeholders, use language logos in eSoma cards, and normalize em-dash punctuation in visible site copy. | None |
| mobile-e2e-ci | Add mobile browser acceptance tests and run them through GitHub Actions. | portfolio-card-polish for final card markup and expected mobile assertions |

Build order: write failing regression and browser assertions first, implement `portfolio-card-polish`, then complete `mobile-e2e-ci` and its workflow. The workflow will run on pull requests targeting `main` and pushes to `main`. Existing GitHub Pages publishing and branch-protection settings remain unchanged.
