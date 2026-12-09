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
