# Spec: Portfolio Card Polish

## Objective

Improve the Posters and Ads placeholder areas so they align with the existing project-card media presentation. Keep the current project-card styling, fonts, colors, and assets. Replace the eSoma frontend text tags with HTML, CSS, and JavaScript logos. Replace the System Admin Panel tags with HTML, CSS, JavaScript, and PHP logos. Replace the em-dash character with a hyphen in user-visible website copy.

## Tech Stack

Static HTML, CSS, and JavaScript. Existing Python `unittest` suite. Existing logo assets in `images/logos/`, including HTML5, CSS3, Node.js, and PHP SVGs. No new design tokens or frontend framework.

## Commands

- Unit tests: `python3 -m unittest discover -s tests -p 'test_*.py' -v`
- JavaScript syntax: `node --check script.js`
- Patch hygiene: `git diff --check`

## Project Structure

- `index.html`: project-card and placeholder markup.
- `styles.css`: shared project-card, media-slot, and placeholder styles.
- `script.js`: visible rotating tagline copy.
- `skills-showcase.html`: separate user-visible page copy.
- `tests/test_portfolio_content.py`: regression coverage.
- `images/logos/`: existing language-logo SVG assets.

## Code Style

Keep the semantic card structure and existing classes. Use the established image-chip markup pattern:

```html
<span class="project-tag" title="HTML5"><img src="images/logos/HTML5.svg" alt="HTML5"></span>
```

Use existing CSS colors, fonts, spacing, borders, and card tokens. Do not introduce new font families or color values.

## Testing Strategy

Extend the current Python `unittest` suite with behavior-focused regression checks that confirm:

- eSoma frontend cards expose HTML5, CSS3, and JavaScript logo names and image sources.
- The System Admin Panel exposes HTML5, CSS3, JavaScript, and PHP logo names and image sources.
- Posters and Ads retain project-card semantics and use media areas sized and styled consistently with the existing 200 px project media slot.
- User-visible HTML and JavaScript copy contains no em-dash character.

## Boundaries

- Always: preserve existing project-card classes, fonts, palette, logo treatment, and category structure; use existing logo assets; use hyphens in place of em dashes in visible copy.
- Ask first: change the site-wide design system, add or replace actual poster/ad artwork, alter project category behavior, or change Pages publishing settings.
- Never: fabricate project artwork, introduce new brand colors or fonts, or remove existing project cards and carousel behavior.

## Success Criteria

- Poster and Ad placeholder regions align with the established project media treatment and remain clearly identified as placeholders.
- Each eSoma frontend card uses HTML5, CSS3, and JavaScript logos instead of its former text tags.
- The System Admin Panel uses HTML5, CSS3, JavaScript, and PHP logos instead of its former text tags.
- User-visible website copy contains no em-dash character.
- The complete Python unit-test suite and JavaScript syntax check pass.

## Open Questions

None. The JavaScript logo will use the existing `images/logos/Node.js.svg` asset with the accessible name `JavaScript`, matching the current portfolio convention.
