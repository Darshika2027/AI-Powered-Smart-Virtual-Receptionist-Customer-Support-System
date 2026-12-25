const { test, expect } = require('@playwright/test');

test.describe('VoxDesk Live Calls Frontend', () => {

  test('TC001 - Live Calls page loads successfully', async ({ page }) => {
    await page.goto('/live-calls');
    await expect(page.getByRole('heading', { name: 'Live Calls' })).toBeVisible();
  });

  test('TC002 - VoxDesk sidebar navigation is visible', async ({ page }) => {
    await page.goto('/live-calls');

    for (const name of [
      'Dashboard',
      'Live Calls',
      'Call Records',
      'Employees',
      'Products & Services',
      'FAQs',
      'AI Settings',
      'Reports',
      'Business Details',
      'Users & Roles',
      'Settings'
    ]) {
      await expect(
        page.locator('.side-nav a').filter({ hasText: name }).first()
      ).toBeVisible();
    }
  });

  test('TC003 - Caller information is displayed', async ({ page }) => {
    await page.goto('/live-calls');

    await expect(page.getByText('+94 77 123 4567')).toBeVisible();
    await expect(page.getByText('Colombo, Sri Lanka')).toBeVisible();
    await expect(page.getByText('00:02:36')).toBeVisible();
  });

  test('TC004 - AI Transcript is displayed', async ({ page }) => {
    await page.goto('/live-calls');

    await expect(
      page.locator('.message-heading').filter({ hasText: /^AI/ }).first()
    ).toBeVisible();
    await expect(page.getByText(
      'Hello! Thank you for calling our store. How can I help you today?'
    )).toBeVisible();

    await expect(page.getByText(
      'Do you have the latest smartphone in stock, and what is the price?'
    )).toBeVisible();
  });

  test('TC005 - Call Details tab works', async ({ page }) => {
    await page.goto('/live-calls');

    await page.getByRole('button', { name: 'Call Details' }).click();

    await expect(page.getByText('Caller Number')).toBeVisible();
    await expect(page.getByText('Call Type')).toBeVisible();
    await expect(page.getByText('Handled By')).toBeVisible();
  });

  test('TC006 - Mute button toggles correctly', async ({ page }) => {
    await page.goto('/live-calls');

    await page.getByRole('button', { name: /Mute/ }).click();

    await expect(page.getByRole('button', { name: /Unmute/ })).toBeVisible();
  });

  test('TC007 - Hold button toggles correctly', async ({ page }) => {
    await page.goto('/live-calls');

    await page.getByRole('button', { name: /Hold/ }).click();

    await expect(page.getByText('On Hold')).toBeVisible();
    await expect(page.getByRole('button', { name: /Resume/ })).toBeVisible();
  });

  test('TC008 - Employee transfer dropdown works', async ({ page }) => {
    await page.goto('/live-calls');

    await page.getByRole('button', { name: /Transfer to Employee/ }).click();

    await expect(page.getByRole('button', { name: 'Kasun Perera' })).toBeVisible();

    await page.getByRole('button', { name: 'Kasun Perera' }).click();

    await expect(page.getByText('Selected employee: Kasun Perera')).toBeVisible();
  });

  test('TC009 - Add Note interface works', async ({ page }) => {
    await page.goto('/live-calls');

    await page.getByRole('button', { name: /Add Note/ }).click();

    const note = page.getByPlaceholder('Enter call note...');
    await expect(note).toBeVisible();

    await note.fill('Customer requested product information.');

    await page.getByRole('button', { name: 'Save Note' }).click();

    await expect(note).not.toBeVisible();
  });

  test('TC010 - End Call button changes call status', async ({ page }) => {
    await page.goto('/live-calls');

    await page.getByRole('button', { name: /End Call/ }).click();

    await expect(page.getByText('Call Ended')).toBeVisible();
  });

  test('TC011 - Desktop responsive layout', async ({ page }) => {
    await page.setViewportSize({ width: 1440, height: 900 });
    await page.goto('/live-calls');

    await expect(page.getByRole('heading', { name: 'Live Calls' })).toBeVisible();

    const overflow = await page.evaluate(() =>
      document.documentElement.scrollWidth > window.innerWidth
    );

    expect(overflow).toBe(false);
  });

  test('TC012 - Tablet responsive layout', async ({ page }) => {
    await page.setViewportSize({ width: 768, height: 1024 });
    await page.goto('/live-calls');

    await expect(page.getByRole('heading', { name: 'Live Calls' })).toBeVisible();

    const overflow = await page.evaluate(() =>
      document.documentElement.scrollWidth > window.innerWidth
    );

    expect(overflow).toBe(false);
  });

  test('TC013 - Mobile responsive layout', async ({ page }) => {
    await page.setViewportSize({ width: 375, height: 812 });
    await page.goto('/live-calls');

    await expect(page.getByRole('heading', { name: 'Live Calls' })).toBeVisible();

    const overflow = await page.evaluate(() =>
      document.documentElement.scrollWidth > window.innerWidth
    );

    expect(overflow).toBe(false);
  });

  test('TC014 - No uncaught JavaScript errors', async ({ page }) => {
    const errors = [];

    page.on('pageerror', error => errors.push(error.message));

    await page.goto('/live-calls');
    await page.waitForTimeout(1500);

    expect(errors).toEqual([]);
  });

});

