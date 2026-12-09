const { test, expect } = require('@playwright/test');

test('mobile placeholder media areas match project-card geometry', async ({ page }, testInfo) => {
  await page.goto('/');
  await page.getByRole('group', { name: 'Filter portfolio projects' })
    .getByRole('button', { name: 'Graphic Design' }).click();

  const categoryCards = page.locator('#projects .design-category-card');
  await expect(categoryCards).toHaveCount(3);

  for (const card of await categoryCards.all()) {
    await expect(card).toBeVisible();
    const bounds = await card.boundingBox();
    expect(bounds).not.toBeNull();
    expect(bounds.x).toBeGreaterThanOrEqual(0);
    expect(bounds.x + bounds.width).toBeLessThanOrEqual(390);
  }

  const horizontalScroll = await page.evaluate(() => {
    window.scrollTo({ left: 1000, top: window.scrollY, behavior: 'instant' });
    return window.scrollX;
  });
  expect(horizontalScroll).toBe(0);

  const placeholders = page.locator('.design-gallery-placeholder');
  await expect(placeholders).toHaveCount(2);
  for (const placeholder of await placeholders.all()) {
    await expect(placeholder).toHaveCSS('min-height', '200px');
    await expect(placeholder).toBeVisible();
  }

  await page.screenshot({
    path: testInfo.outputPath('mobile-placeholder-preview.png'),
    fullPage: true,
  });
});
