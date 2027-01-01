const { chromium } = require('playwright');
(async () => {
  const [,, html, out, scale] = process.argv;
  const b = await chromium.launch(); const pg = await b.newPage({ viewport: { width: 1280, height: 720 }, deviceScaleFactor: +(scale || 1) });
  await pg.goto('file://' + html); await pg.waitForTimeout(600);
  await pg.locator('#t').screenshot({ path: out }); await b.close();
})();
