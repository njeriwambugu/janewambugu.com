const { test, expect } = require('@playwright/test');

async function openGraphicDesignGallery(page) {
  await page.goto('/');
  await page.getByRole('group', { name: 'Filter portfolio projects' })
    .getByRole('button', { name: 'Graphic Design' }).click();
}

function businessCardTrack(page) {
  return page.locator('#projects [data-design-category="business-cards"] .design-carousel-track');
}

test('eSoma and Full Stack cards expose the requested language logos', async ({ page }) => {
  await page.goto('/');
  const cards = page.locator('#projects article.project-card').filter({ has: page.locator('.project-video-slot') });
  await expect(cards).toHaveCount(4);

  const sharedLogos = {
    HTML5: 'images/logos/HTML5.svg',
    CSS3: 'images/logos/CSS3.svg',
    JavaScript: 'images/logos/Node.js.svg',
  };
  for (let index = 0; index < 3; index += 1) {
    const card = cards.nth(index);
    for (const [name, source] of Object.entries(sharedLogos)) {
      const logo = card.locator(`.project-tags img[alt="${name}"]`);
      await expect(logo).toHaveAttribute('src', source);
      await expect.poll(() => logo.evaluate((image) => image.complete && image.naturalWidth > 0)).toBe(true);
    }
  }

  const fullStackCard = cards.nth(3);
  for (const [name, source] of Object.entries({ ...sharedLogos, PHP: 'images/logos/PHP.svg' })) {
    const logo = fullStackCard.locator(`.project-tags img[alt="${name}"]`);
    await expect(logo).toHaveAttribute('src', source);
    await expect.poll(() => logo.evaluate((image) => image.complete && image.naturalWidth > 0)).toBe(true);
  }
});

test('rendered copy on the home and skills pages uses hyphens instead of em dashes', async ({ page }) => {
  for (const route of ['/', '/skills-showcase.html']) {
    await page.goto(route);
    await expect(page.locator('body')).not.toContainText(String.fromCharCode(0x2014));
  }
});

test('business-card carousel controls work with clicks and Enter', async ({ page }) => {
  await openGraphicDesignGallery(page);
  const track = businessCardTrack(page);
  const next = page.getByRole('button', { name: 'Next Business Cards designs' });
  const previous = page.getByRole('button', { name: 'Previous Business Cards designs' });

  await next.click();
  await expect.poll(() => track.evaluate((element) => element.scrollLeft)).toBeGreaterThan(0);

  await previous.focus();
  await page.keyboard.press('Enter');
  await expect.poll(() => track.evaluate((element) => element.scrollLeft)).toBeLessThan(5);
});

test('business-card carousel advances with a mobile touch swipe', async ({ page, context }) => {
  await openGraphicDesignGallery(page);
  const track = businessCardTrack(page);
  await track.scrollIntoViewIfNeeded();
  const bounds = await track.boundingBox();
  expect(bounds).not.toBeNull();

  const startX = bounds.x + bounds.width * 0.82;
  const endX = bounds.x + bounds.width * 0.2;
  const y = bounds.y + bounds.height / 2;
  const client = await context.newCDPSession(page);
  await client.send('Input.dispatchTouchEvent', {
    type: 'touchStart',
    touchPoints: [{ x: startX, y }],
  });
  await client.send('Input.dispatchTouchEvent', {
    type: 'touchMove',
    touchPoints: [{ x: endX, y }],
  });
  await client.send('Input.dispatchTouchEvent', { type: 'touchEnd', touchPoints: [] });
  await expect.poll(() => track.evaluate((element) => element.scrollLeft)).toBeGreaterThan(0);
  await client.detach();
});

test('business-card carousel remains navigable with reduced motion enabled', async ({ page }) => {
  await page.emulateMedia({ reducedMotion: 'reduce' });
  await openGraphicDesignGallery(page);
  const track = businessCardTrack(page);

  await page.getByRole('button', { name: 'Next Business Cards designs' }).click();
  await expect.poll(() => track.evaluate((element) => element.scrollLeft)).toBeGreaterThan(0);
});

test('all business-card carousel images load and have useful alternative text', async ({ page }) => {
  await openGraphicDesignGallery(page);
  const images = businessCardTrack(page).locator('img');
  await expect(images).toHaveCount(3);

  for (const image of await images.all()) {
    await image.scrollIntoViewIfNeeded();
    await expect(image).toHaveAttribute('alt', /\S+/);
    await expect.poll(() => image.evaluate((element) => element.complete && element.naturalWidth > 0)).toBe(true);
  }
});

test('Buy Me Soda uses a photorealistic can and opens a concise roll-in dialog', async ({ page }) => {
  await page.goto('/');
  const trigger = page.getByRole('button', { name: 'Buy me soda' });
  await expect(trigger.locator('img')).toHaveAttribute('src', 'images/soda-can-product.webp');
  await trigger.click();

  const dialog = page.getByRole('dialog', { name: 'Buy me soda' });
  await expect(dialog).toBeVisible();
  await expect(dialog.locator('.soda-dialog-can')).toBeVisible();
  await expect(dialog.locator('.soda-dialog-copy, .soda-dialog-note, .soda-dialog-done')).toHaveCount(0);
  await expect(dialog.getByText('Choose an amount, then send it via M-Pesa.')).toHaveCount(0);

  await dialog.getByRole('button', { name: 'Close amount selector' }).click();
  await expect(dialog).not.toBeVisible();
  await expect(trigger).toBeFocused();
});

test('Buy Me Soda removes rolling and reveal animation when reduced motion is requested', async ({ page }) => {
  await page.emulateMedia({ reducedMotion: 'reduce' });
  await page.goto('/');
  await page.getByRole('button', { name: 'Buy me soda' }).click();

  const animationNames = await page.evaluate(() => [
    getComputedStyle(document.querySelector('#soda-support-open .soda-can-art')).animationName,
    getComputedStyle(document.querySelector('.soda-dialog-card')).animationName,
    getComputedStyle(document.querySelector('.soda-dialog-can')).animationName,
  ]);
  expect(animationNames).toEqual(['none', 'none', 'none']);
});

test('eSoma cards use concise titles and matching heights on mobile and desktop', async ({ page }) => {
  await page.goto('/');
  const cards = page.locator('#projects article.project-card').filter({ has: page.locator('.project-video-slot') });
  await expect(cards).toHaveCount(4);

  const titles = ['eSoma Teacher', 'eSoma School Admin', 'eSoma Parent', 'System Admin Panel'];
  for (let index = 0; index < await cards.count(); index += 1) {
    const card = cards.nth(index);
    await expect(card.locator('.project-title')).toHaveText(titles[index]);
    const unwantedCopy = new RegExp(['Frontend', 'Teacher experience', String.fromCharCode(0x2014)].join('|'));
    await expect(card.locator('.project-desc')).not.toContainText(unwantedCopy);
  }

  for (const viewport of [{ width: 390, height: 844 }, { width: 1440, height: 900 }]) {
    await page.setViewportSize(viewport);
    const dimensions = await cards.evaluateAll((items) => items.map((item) => {
      const bounds = item.getBoundingClientRect();
      return { width: Math.round(bounds.width), height: Math.round(bounds.height), x: Math.round(bounds.x) };
    }));
    expect(new Set(dimensions.map((item) => item.height)).size).toBe(1);
    expect(dimensions.every((item) => item.x >= 0 && item.width <= viewport.width)).toBe(true);
    expect(await page.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth)).toBe(true);
  }
});

test('graphic design project cards omit the pink category kicker', async ({ page }) => {
  await openGraphicDesignGallery(page);
  const cards = page.locator('#projects .design-category-card');
  await expect(cards).toHaveCount(3);
  await expect(cards.locator('.design-gallery-kicker')).toHaveCount(0);
});

test('project card titles and descriptions contain no em dashes', async ({ page }) => {
  await page.goto('/');
  const projectCards = page.locator('#projects .project-card');
  for (const card of await projectCards.all()) {
    await expect(card.locator('.project-title')).not.toContainText(String.fromCharCode(0x2014));
    await expect(card.locator('.project-desc')).not.toContainText(String.fromCharCode(0x2014));
  }
});
