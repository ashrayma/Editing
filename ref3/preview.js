// node preview.js t1 t2 ... -> out/prev/<t>.png (emulates HyperFrames clip windows + timeline seek)
const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 0.4 });
  await p.goto('file://' + __dirname + '/reel/index.html'); await p.waitForTimeout(800);
  require('fs').mkdirSync(__dirname + '/out/prev', { recursive: true });
  for (const t of process.argv.slice(2).map(Number)) {
    await p.evaluate((t) => {
      document.querySelectorAll('.clip').forEach(e => { const s = +e.dataset.start, d = +e.dataset.duration;
        e.style.visibility = (t >= s && t < s + d) ? 'visible' : 'hidden'; });
      window.__timelines.root.seek(t, false);
    }, t);
    await p.waitForTimeout(60);
    await p.screenshot({ path: `${__dirname}/out/prev/${t.toFixed(2)}.png` });
  }
  await b.close();
})();
