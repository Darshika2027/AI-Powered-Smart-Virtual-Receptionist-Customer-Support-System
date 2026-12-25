const { defineConfig } = require('@playwright/test');

module.exports = defineConfig({
  testDir: './qa-tests',
  fullyParallel: false,
  timeout: 30000,
  reporter: [['list']],
  use: {
    baseURL: 'http://localhost:4300',
    browserName: 'chromium',
    headless: true,
    viewport: { width: 1440, height: 900 }
  }
});
