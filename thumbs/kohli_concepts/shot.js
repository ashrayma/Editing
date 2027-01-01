const { chromium } = require('playwright');
(async () => {   // node shot.js page.html out.jpg scale selector
  const [,, html, out, scale, sel] = process.argv;
  const b = await chromium.launch(); const pg = await b.newPage({ viewport: { width: 1280, height: 3000 }, deviceScaleFactor: +(scale || 1) });
  await pg.goto('file://' + html); await pg.waitForTimeout(700);
  await pg.locator(sel).screenshot({ path: out, quality: 95, type: 'jpeg' }); await b.close();
})();
