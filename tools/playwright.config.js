// Section-link (anchors.js) tests: npm test  (from tools/). Chromium + WebKit at 375 and 390 px.
const { defineConfig, devices } = require("@playwright/test");
const sizes = [375, 390];
const engines = { chromium: devices["Desktop Chrome"], webkit: devices["Desktop Safari"] };
module.exports = defineConfig({
  testDir: "tests",
  fullyParallel: true,
  reporter: "list",
  projects: Object.entries(engines).flatMap(([name, d]) => sizes.map((w) => ({
    name: `${name}-${w}`,
    use: { ...d, viewport: { width: w, height: 760 }, hasTouch: true, isMobile: false },
  }))),
});
