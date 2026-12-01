import { defineConfig } from '@playwright/test'

export default defineConfig({
  testDir: './e2e',
  fullyParallel: false,
  workers: 1,
  timeout: 110_000,
  reporter: [['list'], ['json', {outputFile:'../outputs/evidence/playwright-results.json'}]],
  use: {
    baseURL: process.env.COOKTIME_FRONTEND_URL || 'http://127.0.0.1:5173',
    channel: process.env.COOKTIME_BROWSER_CHANNEL || 'msedge',
    trace: 'retain-on-failure',
    screenshot: 'only-on-failure',
  },
})
